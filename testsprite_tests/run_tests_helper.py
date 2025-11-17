#!/usr/bin/env python3
"""
Helper script to run UI tests with better error handling and diagnostics
"""
import sys
import subprocess
import requests
from pathlib import Path

def check_frontend_running():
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

def check_backend_running():
    """Check if backend is running"""
    try:
        response = requests.get('http://localhost:8000/api/health', timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running on http://localhost:8000")
            return True
    except Exception as e:
        print(f"⚠️  Backend check failed: {e}")
        print("  (Backend may not be required for all tests)")
        return False

def run_single_test(test_file: str):
    """Run a single test file"""
    test_path = Path(__file__).parent / test_file
    if not test_path.exists():
        print(f"❌ Test file not found: {test_file}")
        return False
    
    print(f"\n🧪 Running test: {test_file}\n")
    result = subprocess.run(
        ['pytest', '-v', '--tb=short', '--asyncio-mode=auto', str(test_path)],
        cwd=str(Path(__file__).parent)
    )
    return result.returncode == 0

def run_all_tests():
    """Run all tests"""
    print("\n🧪 Running all UI tests...\n")
    result = subprocess.run(
        ['python', 'run_frontend_tests.py'],
        cwd=str(Path(__file__).parent)
    )
    return result.returncode == 0

def main():
    print("=" * 60)
    print("UI Test Runner Helper")
    print("=" * 60)
    print()
    
    # Check prerequisites
    if not check_frontend_running():
        sys.exit(1)
    
    check_backend_running()
    print()
    
    # Parse arguments
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        success = run_single_test(test_file)
    else:
        success = run_all_tests()
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()

