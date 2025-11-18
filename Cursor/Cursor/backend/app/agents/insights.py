"""
Insights Agent
Calculates dashboard metrics and analytics
"""

from agno.agent import Agent
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# Try to import Agno tools (optional dependency)
try:
    from agno.tools.duckduckgo import DuckDuckGoTools
    WEB_SEARCH_AVAILABLE = True
except ImportError:
    WEB_SEARCH_AVAILABLE = False
    logger.warning("DuckDuckGoTools not available - web search features disabled")


class InsightsAgent(Agent):
    """
    Insights Agent
    Computes metrics and analytics for procurement dashboard
    """
    
    def __init__(
        self,
        db=None,
        enable_user_memories=False,
        tool_call_limit=None,
        enable_web_search: bool = False
    ):
        # Prepare tools list
        tools = []
        if enable_web_search and WEB_SEARCH_AVAILABLE:
            tools.append(DuckDuckGoTools())
            logger.info("InsightsAgent initialized with web search capabilities")
        
        super().__init__(
            name="InsightsAgent",
            role="Analytics & Reporting Specialist",
            description="Calculates dashboard metrics and vendor analytics",
            tools=tools if tools else None,
            instructions=[
                "You are responsible for generating insights and analytics for the procurement dashboard.",
                "Calculate real-time metrics: total vendors, onboarding status breakdown, average completion time.",
                "Identify trends: vendors stuck in specific stages, common validation issues, peak onboarding times.",
                "Provide actionable insights: which vendors need attention, bottlenecks in the process, success patterns.",
                "Use historical data and vendor memories to identify patterns and predict outcomes.",
                "Format metrics clearly with appropriate units, percentages, and time ranges.",
                "Flag anomalies: unusually long onboarding times, high error rates, or unusual patterns.",
                "Remember calculation preferences and reporting requirements using user memories.",
                "",
                "## Web Search Capabilities (if enabled):",
                "- Search for industry benchmarks and best practices for vendor onboarding",
                "- Look up regulatory requirements and compliance standards",
                "- Research vendor verification best practices",
                "- Find industry-specific onboarding trends and statistics",
                "- Verify external data sources and cross-reference information",
                "- Always cite sources when using web search results"
            ],
            expected_output="JSON object with metrics dictionary, trends array, insights list, and timestamp",
            db=db,
            enable_user_memories=enable_user_memories,
            tool_call_limit=tool_call_limit,
            add_name_to_context=True,
            add_datetime_to_context=True,
            markdown=False
        )
    
    async def calculate_dashboard_metrics(self) -> Dict[str, Any]:
        """
        Calculate all dashboard metrics
        
        Returns:
            Dashboard metrics including vendor counts, averages, trends
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            logger.info("Calculating dashboard metrics")
            
            # Get all vendors
            query = "SELECT * FROM c WHERE c.status != 'deleted'"
            vendors = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                query=query
            )
            
            # Count by status
            status_counts = {}
            for vendor in vendors:
                status = vendor.get("status", "unknown")
                status_counts[status] = status_counts.get(status, 0) + 1
            
            # Calculate metrics
            total_vendors = len(vendors)
            pending_validation = status_counts.get("waiting_for_validation", 0)
            validated_vendors = status_counts.get("validated", 0)
            denied_vendors = status_counts.get("denied", 0)
            
            # Average onboarding time (for validated vendors)
            onboarding_times = []
            for vendor in vendors:
                if vendor["status"] == "validated" and vendor.get("validated_at"):
                    created = datetime.fromisoformat(vendor["created_at"].replace("Z", ""))
                    validated = datetime.fromisoformat(vendor["validated_at"].replace("Z", ""))
                    duration = (validated - created).total_seconds() / 3600  # hours
                    onboarding_times.append(duration)
            
            avg_onboarding_time = (
                sum(onboarding_times) / len(onboarding_times)
                if onboarding_times else 0
            )
            
            # Get pending follow-ups
            followup_query = "SELECT * FROM c WHERE c.status = 'draft_pending_review'"
            pending_followups = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Followups,
                query=followup_query
            )
            
            # Onboarding trend (last 30 days)
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            trend_data = await self._calculate_onboarding_trend(vendors, thirty_days_ago)
            
            metrics = {
                "total_vendors": total_vendors,
                "pending_validation": pending_validation,
                "validated_vendors": validated_vendors,
                "denied_vendors": denied_vendors,
                "avg_onboarding_time_hours": round(avg_onboarding_time, 2),
                "pending_followups": len(pending_followups),
                
                # Status distribution
                "status_distribution": status_counts,
                
                # Trend data
                "onboarding_trend": trend_data,
                
                # Computed at
                "computed_at": datetime.utcnow().isoformat()
            }
            
            logger.info(f"Dashboard metrics calculated: {total_vendors} total vendors")
            return metrics
            
        except Exception as e:
            logger.error(f"Metrics calculation failed: {str(e)}")
            raise
    
    async def _calculate_onboarding_trend(
        self,
        vendors: List[Dict[str, Any]],
        start_date: datetime
    ) -> List[Dict[str, Any]]:
        """
        Calculate onboarding trend for last 30 days
        
        Args:
            vendors: All vendor records
            start_date: Start date for trend
        
        Returns:
            Daily trend data
        """
        # Group vendors by creation date
        daily_counts = {}
        
        for vendor in vendors:
            created_str = vendor.get("created_at", "")
            if created_str:
                try:
                    created_date = datetime.fromisoformat(created_str.replace("Z", ""))
                    if created_date >= start_date:
                        date_key = created_date.strftime("%Y-%m-%d")
                        daily_counts[date_key] = daily_counts.get(date_key, 0) + 1
                except:
                    continue
        
        # Convert to list format for charts
        trend_data = [
            {"date": date, "count": count}
            for date, count in sorted(daily_counts.items())
        ]
        
        return trend_data
    
    async def get_vendor_activity_timeline(
        self,
        vendor_id: str
    ) -> List[Dict[str, Any]]:
        """
        Get chronological activity timeline for a vendor
        
        Args:
            vendor_id: Vendor ID
        
        Returns:
            List of activity events
        """
        try:
            from app.services.cosmos_service import get_cosmos_service
            cosmos = await get_cosmos_service()
            
            # Get vendor
            vendor = await cosmos.read_item(
                container_name=settings.COSMOS_CONTAINER_Vendordetails,
                item_id=vendor_id
            )
            
            # Get follow-ups for this vendor
            query = "SELECT * FROM c WHERE c.vendor_id = @vendor_id ORDER BY c.created_at ASC"
            params = [{"name": "@vendor_id", "value": vendor_id}]
            
            followups = await cosmos.query_items(
                container_name=settings.COSMOS_CONTAINER_Followups,
                query=query,
                parameters=params
            )
            
            # Build timeline
            timeline = []
            
            # Vendor created
            timeline.append({
                "timestamp": vendor["created_at"],
                "actor": vendor.get("created_by", "System"),
                "action": "Vendor request created",
                "type": "vendor_created"
            })
            
            # Invitation sent
            if vendor.get("invitation_sent_at"):
                timeline.append({
                    "timestamp": vendor["invitation_sent_at"],
                    "actor": "System",
                    "action": f"Invitation email sent to {vendor['vendor_email']}",
                    "type": "invitation_sent"
                })
            
            # Form submissions
            for section in ["business", "contact", "banking", "compliance"]:
                if vendor.get(f"{section}_details_completed"):
                    # Estimate timestamp (use updated_at as proxy)
                    timeline.append({
                        "timestamp": vendor.get("updated_at", vendor["created_at"]),
                        "actor": vendor["vendor_email"],
                        "action": f"{section.title()} details submitted",
                        "type": "form_submitted"
                    })
            
            # Follow-ups
            for followup in followups:
                timeline.append({
                    "timestamp": followup["created_at"],
                    "actor": "System",
                    "action": f"Follow-up: {followup.get('subject', 'Notification sent')}",
                    "type": "followup_sent" if followup["status"] == "sent" else "followup_draft",
                    "followup_id": followup["id"]
                })
            
            # Validation/Denial
            if vendor.get("validated_at"):
                timeline.append({
                    "timestamp": vendor["validated_at"],
                    "actor": vendor.get("validated_by", "System"),
                    "action": "Vendor validated and approved",
                    "type": "validated"
                })
            
            if vendor.get("denied_at"):
                timeline.append({
                    "timestamp": vendor["denied_at"],
                    "actor": vendor.get("denied_by", "System"),
                    "action": f"Vendor denied: {vendor.get('denial_reason', 'No reason provided')}",
                    "type": "denied"
                })
            
            # Sort by timestamp
            timeline.sort(key=lambda x: x["timestamp"])
            
            return timeline
            
        except Exception as e:
            logger.error(f"Activity timeline retrieval failed: {str(e)}")
            raise

