"""
Safe test runner with timeouts and proper error handling
Runs frontend tests without getting stuck
"""
import subprocess
import sys
import signal
import os
from pathlib import Path

def run_tests_with_timeout(timeout_seconds=300):
    """Run pytest with a timeout"""
    test_dir = Path(__file__).parent
    
    # Ensure test-results directory exists
    test_results_dir = test_dir / "test-results"
    test_results_dir.mkdir(exist_ok=True)
    
    # Build pytest command with timeout protection
    cmd = [
        sys.executable, "-m", "pytest",
        "-v",
        "--tb=short",
        "--html=test-results/report.html",
        "--self-contained-html",
        "--timeout=30",  # Per-test timeout (requires pytest-timeout)
        "--maxfail=10",  # Stop after 10 failures
        # "-x",  # Stop on first failure (commented out to run more tests)
    ]
    
    # Add test files
    test_files = list(test_dir.glob("TC*.py"))
    if not test_files:
        print("No test files found!")
        return 1
    
    print(f"Found {len(test_files)} test files")
    print(f"Running tests with timeout protection...")
    print()
    
    try:
        # Run with timeout
        result = subprocess.run(
            cmd,
            cwd=str(test_dir),
            timeout=timeout_seconds,
            capture_output=False,
            text=True
        )
        
        print()
        print("=" * 80)
        if result.returncode == 0:
            print("✅ All tests passed!")
        else:
            print(f"⚠️  Some tests failed (exit code: {result.returncode})")
        print("=" * 80)
        print()
        print(f"📊 HTML Report: {test_results_dir / 'report.html'}")
        
        return result.returncode
        
    except subprocess.TimeoutExpired:
        print(f"\n❌ Tests timed out after {timeout_seconds} seconds")
        return 1
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"\n\n❌ Error running tests: {e}")
        return 1

if __name__ == "__main__":
    # Run with 5 minute timeout
    sys.exit(run_tests_with_timeout(timeout_seconds=300))

