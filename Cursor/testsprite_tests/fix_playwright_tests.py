#!/usr/bin/env python3
"""
Script to fix Playwright frontend tests to be proper pytest async tests.
Removes module-level asyncio.run() calls and converts to pytest async test functions.
"""
import re
from pathlib import Path

def fix_playwright_test(file_path: Path):
    """Fix a single Playwright test file"""
    content = file_path.read_text(encoding='utf-8')
    
    # Check if it has asyncio.run(run_test()) at module level
    if 'asyncio.run(run_test())' not in content:
        return False  # Already fixed or not a Playwright test
    
    # Get the test name from filename
    test_name = file_path.stem.replace('TC', 'test_TC').replace('_', '_').lower()
    
    # Replace async def run_test(): with pytest async test function
    # Pattern: async def run_test(): -> @pytest.mark.asyncio\nasync def test_...():
    content = re.sub(
        r'async def run_test\(\):',
        f'@pytest.mark.asyncio\nasync def {test_name}():',
        content
    )
    
    # Remove the asyncio.run(run_test()) call at the end
    content = re.sub(
        r'\s*asyncio\.run\(run_test\(\)\)\s*',
        '',
        content
    )
    
    # Add pytest import if not present
    if 'import pytest' not in content:
        # Add after other imports
        import_pattern = r'(import asyncio)'
        if re.search(import_pattern, content):
            content = re.sub(
                import_pattern,
                r'\1\nimport pytest',
                content,
                count=1
            )
        else:
            # Add at the top if no asyncio import
            content = 'import pytest\n' + content
    
    file_path.write_text(content, encoding='utf-8')
    return True

def main():
    """Fix all Playwright test files"""
    test_dir = Path(__file__).parent
    
    # Find all Playwright test files (PascalCase after TC###)
    playwright_tests = []
    for test_file in test_dir.glob('TC*.py'):
        name = test_file.stem
        parts = name.split('_', 1)
        if len(parts) > 1 and parts[1][0].isupper():
            playwright_tests.append(test_file)
    
    print(f"Found {len(playwright_tests)} Playwright test files")
    
    fixed_count = 0
    for test_file in playwright_tests:
        try:
            if fix_playwright_test(test_file):
                print(f"✅ Fixed: {test_file.name}")
                fixed_count += 1
            else:
                print(f"⏭️  Skipped (already fixed or not a Playwright test): {test_file.name}")
        except Exception as e:
            print(f"❌ Error fixing {test_file.name}: {e}")
    
    print(f"\n✅ Fixed {fixed_count} Playwright test files")
    print("\nNote: These tests require:")
    print("  - Frontend running on http://localhost:3000")
    print("  - Playwright installed: pip install playwright")
    print("  - Browsers installed: playwright install")
    print("  - Run with: pytest TC001_Vendor_*.py -v --asyncio-mode=auto")

if __name__ == '__main__':
    main()

