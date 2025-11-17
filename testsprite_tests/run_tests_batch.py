"""
Batch test runner - runs tests in smaller batches to avoid timeouts
"""
import subprocess
import sys
from pathlib import Path

def run_tests_in_batches():
    """Run tests in batches"""
    test_dir = Path(__file__).parent
    test_results_dir = test_dir / "test-results"
    test_results_dir.mkdir(exist_ok=True)
    
    # Get all test files
    test_files = sorted(list(test_dir.glob("TC*.py")))
    
    print(f"Found {len(test_files)} test files")
    print("Running tests in batches...")
    print()
    
    # Run in batches of 5
    batch_size = 5
    total_passed = 0
    total_failed = 0
    
    for i in range(0, len(test_files), batch_size):
        batch = test_files[i:i+batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(test_files) + batch_size - 1) // batch_size
        
        print(f"Batch {batch_num}/{total_batches}: Running {len(batch)} tests...")
        
        cmd = [
            sys.executable, "-m", "pytest",
            "-v",
            "--tb=short",
            "--html=test-results/report_batch_{}.html".format(batch_num),
            "--self-contained-html",
        ] + [str(f) for f in batch]
        
        try:
            result = subprocess.run(
                cmd,
                cwd=str(test_dir),
                timeout=180,  # 3 minutes per batch
                capture_output=False
            )
            
            if result.returncode == 0:
                total_passed += len(batch)
                print(f"✅ Batch {batch_num} passed")
            else:
                total_failed += len(batch)
                print(f"⚠️  Batch {batch_num} had failures")
        except subprocess.TimeoutExpired:
            print(f"❌ Batch {batch_num} timed out")
            total_failed += len(batch)
        except KeyboardInterrupt:
            print("\n⚠️  Tests interrupted by user")
            break
    
    print()
    print("=" * 80)
    print(f"Summary: {total_passed} passed, {total_failed} failed")
    print(f"📊 HTML Reports: test-results/report_batch_*.html")
    print("=" * 80)
    
    return 0 if total_failed == 0 else 1

if __name__ == "__main__":
    sys.exit(run_tests_in_batches())

