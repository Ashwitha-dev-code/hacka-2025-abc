"""
Cosmos DB Inspector Script
Connects to Azure Cosmos DB and inspects database structure, containers, and documents
"""

import asyncio
import json
import sys
import os
from azure.cosmos.aio import CosmosClient
from azure.cosmos import exceptions
from typing import Dict, Any, List
from datetime import datetime

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Cosmos DB Configuration (from env.md)
COSMOS_ENDPOINT = "https://techtribe-cosmosdb.documents.azure.com:443/"
COSMOS_KEY = "EYOnYKqgZQoRADhMw47gJktoFQcca3g4VgxWnvF7husiirjEANdthoOENeCZCPf8qhIbHZRu4h4ZACDb7HtYKw=="
COSMOS_DATABASE = "procurement"

# Container names
CONTAINERS = [
    "Vendordetails",
    "OTPs",
    "Followups",
    "ValidationResults",
    "BankingDetails",
    "Businessdetails",
    "ComplianceCertifications",
    "ContactDetails"
]


def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_subsection(title: str):
    """Print a formatted subsection header"""
    print("\n" + "-" * 80)
    print(f"  {title}")
    print("-" * 80)


def format_json(obj: Any, indent: int = 2) -> str:
    """Format JSON with proper indentation"""
    return json.dumps(obj, indent=indent, default=str, ensure_ascii=False)


def analyze_document_structure(documents: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Analyze document structure to find all fields"""
    if not documents:
        return {}
    
    all_fields = {}
    
    def extract_fields(obj: Any, prefix: str = ""):
        """Recursively extract all fields from a document"""
        if isinstance(obj, dict):
            for key, value in obj.items():
                full_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, (dict, list)):
                    all_fields[full_key] = {
                        "type": type(value).__name__,
                        "sample": str(value)[:100] if not isinstance(value, dict) else "{...}",
                        "nested": True
                    }
                    extract_fields(value, full_key)
                else:
                    all_fields[full_key] = {
                        "type": type(value).__name__,
                        "sample": str(value)[:100] if value is not None else None,
                        "nested": False
                    }
        elif isinstance(obj, list) and obj:
            # Analyze first item in list
            extract_fields(obj[0], prefix)
    
    for doc in documents[:5]:  # Analyze first 5 documents
        extract_fields(doc)
    
    return all_fields


async def inspect_database():
    """Main function to inspect Cosmos DB"""
    client = None
    try:
        print_section("COSMOS DB DATABASE INSPECTION")
        print(f"\nConnecting to: {COSMOS_ENDPOINT}")
        print(f"Database: {COSMOS_DATABASE}")
        print(f"Timestamp: {datetime.now().isoformat()}")
        
        # Initialize client
        client = CosmosClient(COSMOS_ENDPOINT, COSMOS_KEY)
        database = client.get_database_client(COSMOS_DATABASE)
        
        # Check if database exists
        try:
            db_props = await database.read()
            print_subsection("DATABASE PROPERTIES")
            print(f"Database ID: {db_props.get('id')}")
            print(f"Resource ID: {db_props.get('_rid', 'N/A')}")
        except exceptions.CosmosResourceNotFoundError:
            print(f"\n[ERROR] Database '{COSMOS_DATABASE}' not found!")
            return
        
        # List all containers
        print_subsection("AVAILABLE CONTAINERS")
        containers_list = []
        async for container_properties in database.list_containers():
            containers_list.append(container_properties)
            print(f"  [OK] {container_properties['id']}")
        
        if not containers_list:
            print("  [WARN] No containers found in database")
            return
        
        # Inspect each container
        for container_name in CONTAINERS:
            try:
                container = database.get_container_client(container_name)
                
                # Check if container exists
                try:
                    container_props = await container.read()
                except exceptions.CosmosResourceNotFoundError:
                    print_subsection(f"CONTAINER: {container_name}")
                    print(f"  [WARN] Container does not exist")
                    continue
                
                print_section(f"CONTAINER: {container_name}")
                
                # Container properties
                print("\n[PROPERTIES] Container Properties:")
                print(f"  Container ID: {container_props.get('id')}")
                print(f"  Resource ID: {container_props.get('_rid', 'N/A')}")
                print(f"  Partition Key: {container_props.get('partitionKey', {}).get('paths', ['N/A'])}")
                
                # Count documents
                count_query = "SELECT VALUE COUNT(1) FROM c"
                count_items = []
                async for item in container.query_items(query=count_query):
                    count_items.append(item)
                doc_count = count_items[0] if count_items else 0
                
                print(f"\n[COUNT] Document Count: {doc_count}")
                
                if doc_count == 0:
                    print("  [WARN] Container is empty - no documents to analyze")
                    continue
                
                # Get sample documents (up to 3)
                sample_query = "SELECT TOP 3 * FROM c"
                sample_docs = []
                async for item in container.query_items(query=sample_query):
                    sample_docs.append(item)
                
                if sample_docs:
                    print(f"\n[SAMPLE] Sample Documents ({len(sample_docs)}):")
                    
                    # Analyze document structure
                    structure = analyze_document_structure(sample_docs)
                    
                    print("\n[STRUCTURE] Document Structure (All Fields):")
                    print("  Field Name | Type | Sample Value")
                    print("  " + "-" * 70)
                    
                    # Sort fields for better readability
                    sorted_fields = sorted(structure.items(), key=lambda x: (x[0].count('.'), x[0]))
                    
                    for field_name, field_info in sorted_fields:
                        field_type = field_info['type']
                        sample = field_info.get('sample', 'N/A')
                        nested_indicator = " (nested)" if field_info.get('nested') else ""
                        
                        # Truncate long samples
                        if sample and len(sample) > 50:
                            sample = sample[:47] + "..."
                        
                        print(f"  {field_name:<40} | {field_type:<15} | {sample}{nested_indicator}")
                    
                    # Show full sample document
                    print(f"\n[DOCUMENT] Full Sample Document #1:")
                    print(format_json(sample_docs[0], indent=2))
                    
                    if len(sample_docs) > 1:
                        print(f"\n[DOCUMENT] Full Sample Document #2:")
                        print(format_json(sample_docs[1], indent=2))
                
                # Query patterns analysis
                print("\n[QUERIES] Query Patterns:")
                
                # Check for common query fields
                if sample_docs:
                    first_doc = sample_docs[0]
                    
                    # Check for status field
                    if 'status' in first_doc:
                        status_query = "SELECT DISTINCT VALUE c.status FROM c"
                        statuses = []
                        async for item in container.query_items(query=status_query):
                            statuses.append(item)
                        if statuses:
                            print(f"  Status Values: {', '.join(str(s) for s in statuses[:10])}")
                    
                    # Check for vendor_id field
                    if 'vendor_id' in first_doc:
                        vendor_count_query = "SELECT VALUE COUNT(1) FROM c"
                        vendor_counts = []
                        async for item in container.query_items(query=vendor_count_query):
                            vendor_counts.append(item)
                        print(f"  Documents with vendor_id: {vendor_counts[0] if vendor_counts else 0}")
                    
                    # Check for created_at field
                    if 'created_at' in first_doc:
                        date_range_query = """
                        SELECT 
                            MIN(c.created_at) as earliest,
                            MAX(c.created_at) as latest
                        FROM c
                        """
                        date_ranges = []
                        async for item in container.query_items(query=date_range_query):
                            date_ranges.append(item)
                        if date_ranges:
                            print(f"  Date Range: {date_ranges[0].get('earliest', 'N/A')} to {date_ranges[0].get('latest', 'N/A')}")
                
            except Exception as e:
                print_subsection(f"CONTAINER: {container_name}")
                print(f"  [ERROR] Error inspecting container: {str(e)}")
                continue
        
        print_section("INSPECTION COMPLETE")
        print(f"\n[SUCCESS] Database inspection finished at {datetime.now().isoformat()}")
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        if client:
            await client.close()


if __name__ == "__main__":
    asyncio.run(inspect_database())

