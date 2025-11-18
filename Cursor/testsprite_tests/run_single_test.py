#!/usr/bin/env python3
"""
Run a single test with better error reporting and debugging
Usage: python run_single_test.py TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py
"""
import sys
import subprocess
import requests
from pathlib import Path

def check_frontend():
    """Check if frontend is running"""
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print("✅ Frontend is running on http://localhost:3000")
            return True
    except Exception as e:
        print(f"❌ Frontend is not running: {e}")
        print("\nPlease start the frontend:")
        print("  cd Cursor/frontend")
        print("  npm run dev")
        return False

def check_backend():
    """Check if backend is running (optional)"""
    try:
        response = requests.get('http://localhost:8001/api/health', timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running on http://localhost:8001")
            return True
    except Exception:
        print("⚠️  Backend is not running (may not be required for UI tests)")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_single_test.py <test_file>")
        print("Example: python run_single_test.py TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py")
        sys.exit(1)
    
    test_file = sys.argv[1]
    
    if not Path(test_file).exists():
        print(f"❌ Test file not found: {test_file}")
        sys.exit(1)
    
    print("=" * 60)
    print("Single Test Runner")
    print("=" * 60)
    print()
    
    # Check prerequisites
    if not check_frontend():
        sys.exit(1)
    
    check_backend()
    print()
    
    # Create screenshots directory
    screenshots_dir = Path("test-results/screenshots")
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    
    # Run the test
    print(f"🧪 Running test: {test_file}")
    print()
    
    result = subprocess.run(
        ["pytest", "-v", "-s", test_file, "--tb=short"],
        cwd=Path(__file__).parent
    )
    
    print()
    if result.returncode == 0:
        print("=" * 60)
        print("✅ Test passed!")
        print("=" * 60)
    else:
        print("=" * 60)
        print("❌ Test failed!")
        print("=" * 60)
        print("\nCheck screenshots in: test-results/screenshots/")
        print("Check video recordings in: test-results/videos/")
    
    sys.exit(result.returncode)

if __name__ == "__main__":
    main()

