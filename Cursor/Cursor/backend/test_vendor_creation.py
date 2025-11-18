"""
Test script to diagnose vendor creation issues
Run this with: python test_vendor_creation.py
Make sure you're in the backend directory and using the virtual environment
"""
import asyncio
import sys
import traceback
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app.agents import get_orchestrator, initialize_agno_runtime
    from app.models.vendor_request import VendorRequest
except ImportError as e:
    print(f"[ERROR] Import Error: {str(e)}")
    print("\nMake sure you:")
    print("1. Are in the backend directory")
    print("2. Have activated the virtual environment (.venv)")
    print("3. Have installed dependencies: uv pip install -r requirements.txt")
    sys.exit(1)

async def test_vendor_creation():
    """Test vendor creation flow"""
    try:
        print("=" * 60)
        print("Testing Vendor Creation")
        print("=" * 60)
        
        # Initialize AGNO runtime first
        print("\n0. Initializing AGNO runtime...")
        try:
            await initialize_agno_runtime()
            print("   [OK] AGNO runtime initialized")
        except Exception as e:
            print(f"   [ERROR] Failed to initialize AGNO runtime: {str(e)}")
            raise
        
        # Test data - using real email for testing
        vendor_data = {
            "vendor_name": "Test Vendor",
            "vendor_email": "rgunde@evoketechnologies.com",  # Use real email for testing
            "contact_person": "Test Person",
            "contact_number": "+1234567890",
            "vendor_category": "Office Supplies",
            "remarks": "Test remarks from test script"
        }
        
        print("\n1. Getting orchestrator agent...")
        try:
            orchestrator = get_orchestrator()
            if orchestrator is None:
                raise RuntimeError("Orchestrator is None - AGNO runtime may not be initialized")
            print("   [OK] Orchestrator retrieved")
        except Exception as e:
            print(f"   [ERROR] Failed to get orchestrator: {str(e)}")
            raise
        
        print("\n2. Creating vendor request...")
        print(f"   Vendor Name: {vendor_data['vendor_name']}")
        print(f"   Vendor Email: {vendor_data['vendor_email']}")
        
        result = await orchestrator.handle_vendor_request(
            vendor_data=vendor_data,
            created_by="test_user"
        )
        
        print("\n   [OK] Vendor created successfully!")
        print(f"\n   Result Summary:")
        print(f"   - Vendor ID: {result.get('vendor_id', 'N/A')}")
        print(f"   - Status: {result.get('status', 'N/A')}")
        print(f"   - Email Sent: {result.get('onboarding_link_sent', False)}")
        
        if result.get('onboarding_link'):
            print(f"   - Onboarding Link: {result.get('onboarding_link')}")
        
        if result.get('email_error'):
            print(f"   - Email Error: {result.get('email_error')}")
            print(f"   [WARNING] Vendor created but email failed. Link available above.")
        
        print(f"\n   Full Result: {result}")
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        print("\nFull traceback:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Python executable:", sys.executable)
    print("Working directory:", os.getcwd())
    print()
    
    success = asyncio.run(test_vendor_creation())
    sys.exit(0 if success else 1)

