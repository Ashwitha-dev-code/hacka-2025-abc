#!/usr/bin/env python3
"""
Simple test runner script to verify backend connectivity and run tests.
"""
import sys
import subprocess
import requests
from pathlib import Path

def check_backend():
    """Check if backend is running on port 8001"""
    try:
        response = requests.get('http://localhost:8001/api/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Backend is running on port 8001")
            print(f"   Status: {data.get('status', 'unknown')}")
            print(f"   Service: {data.get('service', 'unknown')}")
            print(f"   Version: {data.get('version', 'unknown')}")
            return True
        else:
            print(f"[ERROR] Backend returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to backend on port 8001")
        print("   Please ensure backend is running:")
        print("   cd Cursor/backend")
        print("   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001")
        return False
    except Exception as e:
        print(f"[ERROR] Error checking backend: {e}")
        return False

def check_dependencies():
    """Check if pytest and requests are installed, install if missing"""
    try:
        import pytest
        import requests
        print("[OK] Dependencies installed (pytest, requests)")
        return True
    except ImportError as e:
        print(f"[WARN] Missing dependency: {e}")
        print("   Installing pytest and requests...")
        try:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "pytest", "requests"],
                check=True,
                capture_output=True
            )
            print("[OK] Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as install_error:
            print(f"[ERROR] Failed to install dependencies: {install_error}")
            print("   Please install manually: pip install pytest requests")
            return False

def run_tests():
    """Run backend API test files only (exclude Playwright frontend tests)"""
    test_dir = Path(__file__).parent
    
    # Get all TC*.py files
    all_test_files = list(test_dir.glob('TC*.py'))
    
    # Filter out Playwright frontend tests (they have PascalCase names like TC001_Vendor_...)
    # Keep only backend API tests (snake_case names like TC001_health_check_...)
    backend_tests = []
    frontend_tests = []
    
    for test_file in all_test_files:
        # Check if it's a Playwright test (has underscore followed by capital letter pattern)
        # Backend tests: TC001_health_check_... (snake_case after TC###)
        # Frontend tests: TC001_Vendor_Request_... (PascalCase after TC###)
        name = test_file.stem  # filename without extension
        # If after TC###_ there's a capital letter, it's likely a frontend test
        parts = name.split('_', 1)
        if len(parts) > 1 and parts[1][0].isupper():
            frontend_tests.append(test_file)
        else:
            backend_tests.append(test_file)
    
    if not backend_tests:
        print("[ERROR] No backend API test files found")
        return False
    
    print(f"\n[INFO] Found {len(all_test_files)} test files total")
    print(f"   - {len(backend_tests)} backend API tests")
    print(f"   - {len(frontend_tests)} frontend Playwright tests (skipped)")
    print("\n[RUN] Running backend API tests...\n")
    
    try:
        result = subprocess.run(
            ['pytest'] + [str(f) for f in backend_tests] + ['-v', '--tb=short'],
            cwd=str(test_dir),
            check=False
        )
        return result.returncode == 0
    except FileNotFoundError:
        print("[ERROR] pytest not found. Install with: pip install pytest")
        return False
    except Exception as e:
        print(f"[ERROR] Error running tests: {e}")
        return False

def main():
    print("=" * 60)
    print("Test Runner - Intelligent Vendor Onboarding System")
    print("=" * 60)
    print()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print()
    
    # Check backend
    if not check_backend():
        sys.exit(1)
    
    print()
    
    # Run tests
    success = run_tests()
    
    print()
    print("=" * 60)
    if success:
        print("[OK] All tests completed successfully!")
    else:
        print("[FAIL] Some tests failed. Check output above for details.")
    print("=" * 60)
    
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()

