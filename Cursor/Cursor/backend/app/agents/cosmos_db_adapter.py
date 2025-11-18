"""
Azure Cosmos DB SQL API Adapter for AGNO Agents
Custom implementation to use Cosmos DB NoSQL (SQL API) for agent storage
"""

from agno.db.base import AsyncBaseDb, SessionType
from agno.db.schemas import UserMemory
from agno.session import Session
from typing import Any, Dict, List, Optional, Tuple, Union
from datetime import date
import logging
import json
from uuid import uuid4

from app.core.config import settings
from app.services.cosmos_service import get_cosmos_service

logger = logging.getLogger(__name__)


class CosmosDbAdapter(AsyncBaseDb):
    """
    Cosmos DB SQL API adapter for AGNO agents
    Uses existing Cosmos DB NoSQL database for agent sessions and memories
    """
    
    def __init__(
        self,
        session_table: Optional[str] = None,
        memory_table: Optional[str] = None,
        metrics_table: Optional[str] = None,
        eval_table: Optional[str] = None,
        knowledge_table: Optional[str] = None,
        culture_table: Optional[str] = None,
    ):
        super().__init__(
            session_table=session_table or "agno_sessions",
            memory_table=memory_table or "agno_memories",
            metrics_table=metrics_table or "agno_metrics",
            eval_table=eval_table or "agno_eval_runs",
            knowledge_table=knowledge_table or "agno_knowledge",
            culture_table=culture_table or "agno_culture",
        )
        self._cosmos_service = None
    
    async def _get_cosmos(self):
        """Get Cosmos DB service instance"""
        if self._cosmos_service is None:
            self._cosmos_service = await get_cosmos_service()
        return self._cosmos_service
    
    async def table_exists(self, table_name: str) -> bool:
        """Check if container exists - Cosmos DB containers are created on-demand"""
        # In Cosmos DB, containers are created automatically on first write
        # We'll assume they exist or will be created
        return True
    
    # --- Sessions ---
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete a session by ID"""
        try:
            cosmos = await self._get_cosmos()
            await cosmos.delete_item(
                container_name=self.session_table_name,
                item_id=session_id,
                partition_key=session_id
            )
            return True
        except Exception as e:
            logger.error(f"Error deleting session {session_id}: {str(e)}")
            return False
    
    async def delete_sessions(self, session_ids: List[str]) -> None:
        """Delete multiple sessions"""
        for session_id in session_ids:
            await self.delete_session(session_id)
    
    async def get_session(
        self,
        session_id: str,
        session_type: SessionType,
        user_id: Optional[str] = None,
        deserialize: Optional[bool] = True,
    ) -> Optional[Union[Session, Dict[str, Any]]]:
        """Get a single session by ID"""
        try:
            cosmos = await self._get_cosmos()
            item = await cosmos.read_item(
                container_name=self.session_table_name,
                item_id=session_id,
                partition_key=session_id
            )
            
            if deserialize and isinstance(item, dict):
                # Convert dict to Session object if needed
                return item
            return item
        except Exception as e:
            logger.debug(f"Session {session_id} not found: {str(e)}")
            return None
    
    async def get_sessions(
        self,
        session_type: SessionType,
        user_id: Optional[str] = None,
        component_id: Optional[str] = None,
        session_name: Optional[str] = None,
        start_timestamp: Optional[int] = None,
        end_timestamp: Optional[int] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
        sort_by: Optional[str] = None,
        sort_order: Optional[str] = None,
        deserialize: Optional[bool] = True,
    ) -> Union[List[Session], Tuple[List[Dict[str, Any]], int]]:
        """Query sessions with filters"""
        try:
            cosmos = await self._get_cosmos()
            
            # Build SQL query
            query_parts = ["SELECT * FROM c WHERE 1=1"]
            parameters = []
            
            if session_type:
                query_parts.append("AND c.session_type = @session_type")
                parameters.append({"name": "@session_type", "value": session_type.value})
            
            if user_id:
                query_parts.append("AND c.user_id = @user_id")
                parameters.append({"name": "@user_id", "value": user_id})
            
            if component_id:
                query_parts.append("AND c.component_id = @component_id")
                parameters.append({"name": "@component_id", "value": component_id})
            
            if session_name:
                query_parts.append("AND c.session_name = @session_name")
                parameters.append({"name": "@session_name", "value": session_name})
            
            if start_timestamp:
                query_parts.append("AND c.created_at >= @start_timestamp")
                parameters.append({"name": "@start_timestamp", "value": start_timestamp})
            
            if end_timestamp:
                query_parts.append("AND c.created_at <= @end_timestamp")
                parameters.append({"name": "@end_timestamp", "value": end_timestamp})
            
            query = " ".join(query_parts)
            
            items = await cosmos.query_items(
                container_name=self.session_table_name,
                query=query,
                parameters=parameters,
                max_items=limit
            )
            
            total_count = len(items)
            return (items, total_count)
        except Exception as e:
            logger.error(f"Error querying sessions: {str(e)}")
            return ([], 0)
    
    async def rename_session(
        self,
        session_id: str,
        session_type: SessionType,
        session_name: str,
        deserialize: Optional[bool] = True,
    ) -> Optional[Union[Session, Dict[str, Any]]]:
        """Rename a session"""
        session_data = await self.get_session(session_id, session_type, deserialize=False)
        if not session_data:
            return None
        
        # Update session name
        if isinstance(session_data, dict):
            session_data["session_name"] = session_name
            # Convert back to Session object if needed
            try:
                session_obj = Session(**session_data) if deserialize else session_data
            except Exception:
                session_obj = session_data
        else:
            session_data.session_name = session_name
            session_obj = session_data
        
        return await self.upsert_session(session_obj)
    
    async def upsert_session(
        self, session: Session, deserialize: Optional[bool] = True
    ) -> Optional[Union[Session, Dict[str, Any]]]:
        """Create or update a session"""
        try:
            cosmos = await self._get_cosmos()
            
            # Convert Session to dict
            if isinstance(session, Session):
                # Use model_dump() for Pydantic v2, dict() for v1
                if hasattr(session, 'model_dump'):
                    session_dict = session.model_dump(mode='json', exclude_none=True)
                elif hasattr(session, 'dict'):
                    session_dict = session.dict(exclude_none=True)
                else:
                    session_dict = dict(session)
            elif isinstance(session, dict):
                session_dict = session.copy()
            else:
                # Try to convert to dict
                session_dict = dict(session) if hasattr(session, '__dict__') else {}
            
            # Ensure id exists (Cosmos DB uses id as partition key by default)
            if "id" not in session_dict:
                session_dict["id"] = session_dict.get("session_id", str(uuid4()))
            
            result = await cosmos.upsert_item(
                container_name=self.session_table_name,
                item=session_dict
            )
            
            return result if not deserialize else result
        except Exception as e:
            logger.error(f"Error upserting session: {str(e)}", exc_info=True)
            return None
    
    async def upsert_sessions(
        self,
        sessions: List[Session],
        deserialize: Optional[bool] = True,
        preserve_updated_at: bool = False,
    ) -> List[Union[Session, Dict[str, Any]]]:
        """Bulk upsert sessions"""
        results = []
        for session in sessions:
            result = await self.upsert_session(session, deserialize)
            if result:
                results.append(result)
        return results
    
    # --- Memory ---
    
    async def clear_memories(self) -> None:
        """Clear all memories - not implemented for safety"""
        logger.warning("clear_memories called but not implemented for safety")
    
    async def delete_user_memory(self, memory_id: str, user_id: Optional[str] = None) -> None:
        """Delete a user memory"""
        try:
            cosmos = await self._get_cosmos()
            await cosmos.delete_item(
                container_name=self.memory_table_name,
                item_id=memory_id,
                partition_key=user_id or memory_id
            )
        except Exception as e:
            logger.error(f"Error deleting memory {memory_id}: {str(e)}")
    
    async def delete_user_memories(self, memory_ids: List[str], user_id: Optional[str] = None) -> None:
        """Delete multiple memories"""
        for memory_id in memory_ids:
            await self.delete_user_memory(memory_id, user_id)
    
    async def get_all_memory_topics(self, user_id: Optional[str] = None) -> List[str]:
        """Get all unique memory topics for a user"""
        try:
            cosmos = await self._get_cosmos()
            query = "SELECT DISTINCT c.topic FROM c"
            if user_id:
                query += " WHERE c.user_id = @user_id"
                parameters = [{"name": "@user_id", "value": user_id}]
            else:
                parameters = []
            
            items = await cosmos.query_items(
                container_name=self.memory_table_name,
                query=query,
                parameters=parameters
            )
            
            topics = [item.get("topic") for item in items if item.get("topic")]
            return list(set(topics))
        except Exception as e:
            logger.error(f"Error getting memory topics: {str(e)}")
            return []
    
    async def get_user_memory(
        self,
        memory_id: str,
        deserialize: Optional[bool] = True,
        user_id: Optional[str] = None,
    ) -> Optional[Union[UserMemory, Dict[str, Any]]]:
        """Get a single memory by ID"""
        try:
            cosmos = await self._get_cosmos()
            item = await cosmos.read_item(
                container_name=self.memory_table_name,
                item_id=memory_id,
                partition_key=user_id or memory_id
            )
            return item
        except Exception as e:
            logger.debug(f"Memory {memory_id} not found: {str(e)}")
            return None
    
    async def get_user_memories(
        self,
        user_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        team_id: Optional[str] = None,
        topics: Optional[List[str]] = None,
        search_content: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
        sort_by: Optional[str] = None,
        sort_order: Optional[str] = None,
        deserialize: Optional[bool] = True,
    ) -> Union[List[UserMemory], Tuple[List[Dict[str, Any]], int]]:
        """Query user memories with filters"""
        try:
            cosmos = await self._get_cosmos()
            
            query_parts = ["SELECT * FROM c WHERE 1=1"]
            parameters = []
            
            if user_id:
                query_parts.append("AND c.user_id = @user_id")
                parameters.append({"name": "@user_id", "value": user_id})
            
            if agent_id:
                query_parts.append("AND c.agent_id = @agent_id")
                parameters.append({"name": "@agent_id", "value": agent_id})
            
            if team_id:
                query_parts.append("AND c.team_id = @team_id")
                parameters.append({"name": "@team_id", "value": team_id})
            
            if topics:
                query_parts.append("AND c.topic IN (@topics)")
                parameters.append({"name": "@topics", "value": topics})
            
            if search_content:
                query_parts.append("AND CONTAINS(c.content, @search_content)")
                parameters.append({"name": "@search_content", "value": search_content})
            
            query = " ".join(query_parts)
            
            items = await cosmos.query_items(
                container_name=self.memory_table_name,
                query=query,
                parameters=parameters,
                max_items=limit
            )
            
            total_count = len(items)
            return (items, total_count)
        except Exception as e:
            logger.error(f"Error querying memories: {str(e)}")
            return ([], 0)
    
    async def get_user_memory_stats(
        self,
        limit: Optional[int] = None,
        page: Optional[int] = None,
        user_id: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Get memory statistics"""
        try:
            cosmos = await self._get_cosmos()
            query = "SELECT COUNT(1) as count FROM c"
            if user_id:
                query += " WHERE c.user_id = @user_id"
                parameters = [{"name": "@user_id", "value": user_id}]
            else:
                parameters = []
            
            items = await cosmos.query_items(
                container_name=self.memory_table_name,
                query=query,
                parameters=parameters
            )
            
            return (items, len(items))
        except Exception as e:
            logger.error(f"Error getting memory stats: {str(e)}")
            return ([], 0)
    
    async def upsert_user_memory(
        self, memory: UserMemory, deserialize: Optional[bool] = True
    ) -> Optional[Union[UserMemory, Dict[str, Any]]]:
        """Create or update a user memory"""
        try:
            cosmos = await self._get_cosmos()
            
            # Convert UserMemory to dict
            if isinstance(memory, UserMemory):
                # Use model_dump() for Pydantic v2, dict() for v1
                if hasattr(memory, 'model_dump'):
                    memory_dict = memory.model_dump(mode='json', exclude_none=True)
                elif hasattr(memory, 'dict'):
                    memory_dict = memory.dict(exclude_none=True)
                else:
                    memory_dict = dict(memory)
            elif isinstance(memory, dict):
                memory_dict = memory.copy()
            else:
                # Try to convert to dict
                memory_dict = dict(memory) if hasattr(memory, '__dict__') else {}
            
            # Ensure id and partition key
            if "id" not in memory_dict:
                memory_dict["id"] = memory_dict.get("memory_id", str(uuid4()))
            
            # Use user_id as partition key for efficient queries
            user_id = memory_dict.get("user_id") or memory_dict["id"]
            partition_key = user_id
            
            result = await cosmos.upsert_item(
                container_name=self.memory_table_name,
                item=memory_dict
            )
            
            return result
        except Exception as e:
            logger.error(f"Error upserting memory: {str(e)}", exc_info=True)
            return None
    
    async def upsert_memories(
        self,
        memories: List[UserMemory],
        deserialize: Optional[bool] = True,
        preserve_updated_at: bool = False,
    ) -> List[Union[UserMemory, Dict[str, Any]]]:
        """Bulk upsert memories"""
        results = []
        for memory in memories:
            result = await self.upsert_user_memory(memory, deserialize)
            if result:
                results.append(result)
        return results
    
    # --- Metrics ---
    
    async def get_metrics(
        self,
        starting_date: Optional[date] = None,
        ending_date: Optional[date] = None,
    ) -> Tuple[List[Dict[str, Any]], Optional[int]]:
        """Get metrics"""
        try:
            cosmos = await self._get_cosmos()
            query = "SELECT * FROM c WHERE 1=1"
            parameters = []
            
            if starting_date:
                query += " AND c.date >= @start_date"
                parameters.append({"name": "@start_date", "value": starting_date.isoformat()})
            
            if ending_date:
                query += " AND c.date <= @end_date"
                parameters.append({"name": "@end_date", "value": ending_date.isoformat()})
            
            items = await cosmos.query_items(
                container_name=self.metrics_table_name,
                query=query,
                parameters=parameters
            )
            
            return (items, len(items))
        except Exception as e:
            logger.error(f"Error getting metrics: {str(e)}")
            return ([], None)
    
    async def calculate_metrics(self) -> Optional[Any]:
        """Calculate metrics - placeholder"""
        return None
    
    # --- Knowledge ---
    
    async def delete_knowledge_content(self, id: str):
        """Delete knowledge content"""
        try:
            cosmos = await self._get_cosmos()
            await cosmos.delete_item(
                container_name=self.knowledge_table_name,
                item_id=id,
                partition_key=id
            )
        except Exception as e:
            logger.error(f"Error deleting knowledge {id}: {str(e)}")
    
    async def get_knowledge_content(
        self,
        id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Get knowledge content"""
        try:
            cosmos = await self._get_cosmos()
            query = "SELECT * FROM c"
            parameters = []
            
            if id:
                query += " WHERE c.id = @id"
                parameters.append({"name": "@id", "value": id})
            
            items = await cosmos.query_items(
                container_name=self.knowledge_table_name,
                query=query,
                parameters=parameters,
                max_items=limit
            )
            
            return (items, len(items))
        except Exception as e:
            logger.error(f"Error getting knowledge: {str(e)}")
            return ([], 0)
    
    async def upsert_knowledge_content(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """Upsert knowledge content"""
        try:
            cosmos = await self._get_cosmos()
            if "id" not in knowledge:
                knowledge["id"] = str(uuid4())
            knowledge["partition_key"] = knowledge["id"]
            
            result = await cosmos.upsert_item(
                container_name=self.knowledge_table_name,
                item=knowledge
            )
            return result
        except Exception as e:
            logger.error(f"Error upserting knowledge: {str(e)}")
            return {}
    
    # --- Culture ---
    
    async def get_cultural_knowledge(
        self,
        user_id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> Optional[List[Dict[str, Any]]]:
        """Get cultural knowledge"""
        try:
            cosmos = await self._get_cosmos()
            query = "SELECT * FROM c"
            parameters = []
            
            if user_id:
                query += " WHERE c.user_id = @user_id"
                parameters.append({"name": "@user_id", "value": user_id})
            
            items = await cosmos.query_items(
                container_name=self.culture_table_name,
                query=query,
                parameters=parameters,
                max_items=limit
            )
            
            return items
        except Exception as e:
            logger.error(f"Error getting cultural knowledge: {str(e)}")
            return []
    
    async def upsert_cultural_knowledge(self, cultural_knowledge: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Upsert cultural knowledge"""
        try:
            cosmos = await self._get_cosmos()
            if "id" not in cultural_knowledge:
                cultural_knowledge["id"] = str(uuid4())
            cultural_knowledge["partition_key"] = cultural_knowledge.get("user_id") or cultural_knowledge["id"]
            
            result = await cosmos.upsert_item(
                container_name=self.culture_table_name,
                item=cultural_knowledge
            )
            return result
        except Exception as e:
            logger.error(f"Error upserting cultural knowledge: {str(e)}")
            return None
    
    # --- Evals ---
    
    async def delete_eval_run(self, id: str):
        """Delete eval run"""
        try:
            cosmos = await self._get_cosmos()
            await cosmos.delete_item(
                container_name=self.eval_table_name,
                item_id=id,
                partition_key=id
            )
        except Exception as e:
            logger.error(f"Error deleting eval run {id}: {str(e)}")
    
    async def get_eval_runs(
        self,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Get eval runs"""
        try:
            cosmos = await self._get_cosmos()
            items = await cosmos.query_items(
                container_name=self.eval_table_name,
                query="SELECT * FROM c",
                max_items=limit
            )
            return (items, len(items))
        except Exception as e:
            logger.error(f"Error getting eval runs: {str(e)}")
            return ([], 0)
    
    async def upsert_eval_run(self, eval_run: Dict[str, Any]) -> Dict[str, Any]:
        """Upsert eval run"""
        try:
            cosmos = await self._get_cosmos()
            if "id" not in eval_run:
                eval_run["id"] = str(uuid4())
            eval_run["partition_key"] = eval_run["id"]
            
            result = await cosmos.upsert_item(
                container_name=self.eval_table_name,
                item=eval_run
            )
            return result
        except Exception as e:
            logger.error(f"Error upserting eval run: {str(e)}")
            return {}
    
    async def create_eval_run(self, eval_run: Dict[str, Any]) -> Dict[str, Any]:
        """Create eval run (alias for upsert_eval_run)"""
        return await self.upsert_eval_run(eval_run)
    
    async def get_eval_run(self, id: str) -> Optional[Dict[str, Any]]:
        """Get a single eval run by ID"""
        try:
            cosmos = await self._get_cosmos()
            item = await cosmos.read_item(
                container_name=self.eval_table_name,
                item_id=id,
                partition_key=id
            )
            return item
        except Exception as e:
            logger.debug(f"Eval run {id} not found: {str(e)}")
            return None
    
    async def delete_eval_runs(self, ids: List[str]) -> None:
        """Delete multiple eval runs"""
        for eval_id in ids:
            await self.delete_eval_run(eval_id)
    
    async def rename_eval_run(self, id: str, new_name: str) -> Optional[Dict[str, Any]]:
        """Rename an eval run"""
        try:
            eval_run = await self.get_eval_run(id)
            if not eval_run:
                return None
            
            eval_run["name"] = new_name
            return await self.upsert_eval_run(eval_run)
        except Exception as e:
            logger.error(f"Error renaming eval run {id}: {str(e)}")
            return None
    
    async def clear_cultural_knowledge(self, user_id: Optional[str] = None) -> None:
        """Clear all cultural knowledge, optionally filtered by user_id"""
        try:
            cosmos = await self._get_cosmos()
            if user_id:
                # Delete all cultural knowledge for a specific user
                items = await cosmos.query_items(
                    container_name=self.culture_table_name,
                    query="SELECT c.id FROM c WHERE c.user_id = @user_id",
                    parameters=[{"name": "@user_id", "value": user_id}]
                )
                for item in items:
                    await cosmos.delete_item(
                        container_name=self.culture_table_name,
                        item_id=item["id"],
                        partition_key=item.get("user_id") or item["id"]
                    )
            else:
                # Delete all cultural knowledge
                items = await cosmos.query_items(
                    container_name=self.culture_table_name,
                    query="SELECT c.id, c.user_id FROM c"
                )
                for item in items:
                    await cosmos.delete_item(
                        container_name=self.culture_table_name,
                        item_id=item["id"],
                        partition_key=item.get("user_id") or item["id"]
                    )
        except Exception as e:
            logger.error(f"Error clearing cultural knowledge: {str(e)}")
    
    async def delete_cultural_knowledge(self, id: str) -> None:
        """Delete a specific cultural knowledge item"""
        try:
            cosmos = await self._get_cosmos()
            # First get the item to find partition key
            item = await cosmos.read_item(
                container_name=self.culture_table_name,
                item_id=id,
                partition_key=id
            )
            partition_key = item.get("user_id") or item.get("id") or id
            await cosmos.delete_item(
                container_name=self.culture_table_name,
                item_id=id,
                partition_key=partition_key
            )
        except Exception as e:
            logger.error(f"Error deleting cultural knowledge {id}: {str(e)}")
    
    async def get_all_cultural_knowledge(self) -> List[Dict[str, Any]]:
        """Get all cultural knowledge"""
        return await self.get_cultural_knowledge() or []
    
    async def get_knowledge_contents(
        self,
        user_id: Optional[str] = None,
        limit: Optional[int] = None,
        page: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """Get knowledge contents"""
        try:
            cosmos = await self._get_cosmos()
            query = "SELECT * FROM c"
            parameters = []
            
            if user_id:
                query += " WHERE c.user_id = @user_id"
                parameters.append({"name": "@user_id", "value": user_id})
            
            items = await cosmos.query_items(
                container_name=self.knowledge_table_name,
                query=query,
                parameters=parameters,
                max_items=limit
            )
            return items
        except Exception as e:
            logger.error(f"Error getting knowledge contents: {str(e)}")
            return []

