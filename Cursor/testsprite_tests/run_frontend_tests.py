"""
Comprehensive frontend test runner
Runs all frontend Playwright tests and generates HTML report
"""
import subprocess
import sys
from pathlib import Path

def main():
    """Run all frontend tests with HTML report generation"""
    test_dir = Path(__file__).parent
    
    print("=" * 80)
    print("Frontend Test Suite - Comprehensive Execution")
    print("=" * 80)
    print()
    
    # Ensure test-results directory exists
    test_results_dir = test_dir / "test-results"
    test_results_dir.mkdir(exist_ok=True)
    (test_results_dir / "screenshots").mkdir(exist_ok=True)
    (test_results_dir / "videos").mkdir(exist_ok=True)
    
    # Build pytest command
    cmd = [
        sys.executable, "-m", "pytest",
        "-v",  # Verbose
        "--tb=short",  # Short traceback
        "--html=test-results/report.html",
        "--self-contained-html",  # Single file HTML report
        "--capture=no",  # Show print statements
        # Remove -x to run all tests (comment out if you want to stop on first failure)
        # "-x",
    ]
    
    # Run all frontend test files (TC002-TC023, excluding backend API tests)
    # Exclude backend API tests and FIXED versions
    test_patterns = []
    for i in range(1, 24):
        test_patterns.append(f"TC{i:03d}_*.py")
    
    # Remove backend API test patterns
    exclude_patterns = [
        "*health_check*", "*readiness*", "*send_otp*", "*verify_otp*",
        "*set_password*", "*login_with_password*", "*create_vendor_request*",
        "*get_vendors*", "*submit_*", "*get_vendor_details*", "*get_procurement_dashboard*",
        "*list_followups*", "*get_health_agents*", "*get_metrics*", "*refresh_token*",
        "*logout*", "*chatbot_chat*"
    ]
    
    # Add test files that match patterns
    import glob
    for pattern in test_patterns:
        for test_file in glob.glob(str(test_dir / pattern)):
            test_file_path = Path(test_file)
            # Skip if matches exclude patterns or is FIXED version
            if 'FIXED' not in test_file_path.name and not any(exclude in test_file_path.name for exclude in exclude_patterns):
                cmd.append(str(test_file_path.relative_to(test_dir)))
    
    print(f"Running command: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(cmd, cwd=str(test_dir), check=False)
        
        print()
        print("=" * 80)
        if result.returncode == 0:
            print("✅ All tests passed!")
        else:
            print(f"⚠️  Some tests failed (exit code: {result.returncode})")
        print("=" * 80)
        print()
        print(f"📊 HTML Report: {test_results_dir / 'report.html'}")
        print(f"📹 Videos: {test_results_dir / 'videos'}")
        print(f"📸 Screenshots: {test_results_dir / 'screenshots'}")
        print()
        
        return result.returncode
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"\n\n❌ Error running tests: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
