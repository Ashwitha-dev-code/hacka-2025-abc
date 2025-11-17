#!/usr/bin/env python3
"""
Add error handling for element not found errors in Playwright tests.
Wraps element interactions in try-except to provide better error messages.
"""
import re
from pathlib import Path

def fix_test_file(file_path: Path):
    """Add error handling to element interactions"""
    content = file_path.read_text(encoding='utf-8')
    original_content = content
    
    # Add a helper function at the start of the test function
    # This is complex, so let's add comments instead
    
    # Add comment about XPath selector reliability
    if '# Note: XPath selectors' not in content:
        # Find the first elem.locator line and add comment before it
        first_elem_pattern = r'(# Click [^\n]*\n[^\n]*elem = frame\.locator\()'
        if re.search(first_elem_pattern, content):
            content = re.sub(
                first_elem_pattern,
                r'''# Note: If element is not found, the XPath selector may need adjustment
        # Check browser console or use browser devtools to verify element exists
\1''',
                content,
                count=1
            )
    
    # Add try-except around critical assertions
    # Pattern: await expect(...).to_be_visible()
    expect_pattern = r'(await expect\([^)]+\)\.to_be_visible\([^)]+\))'
    if re.search(expect_pattern, content) and 'try:' not in content.split('await expect')[0][-200:]:
        # Add try-except around expect statements
        expect_with_error = r'''try:
            \1
        except AssertionError as e:
            # Element not found - may indicate UI change or test needs update
            raise AssertionError(f"Element not found or not visible: {e}")'''
        # Only replace the last expect (usually the assertion)
        parts = content.rsplit('await expect', 1)
        if len(parts) == 2:
            # Find the expect statement
            expect_match = re.search(r'await expect\([^)]+\)\.to_be_visible\([^)]+\)', parts[1])
            if expect_match:
                old_expect = expect_match.group(0)
                new_expect = expect_with_error.replace(r'\1', old_expect)
                content = parts[0] + 'await expect' + parts[1].replace(old_expect, new_expect, 1)
    
    if content != original_content:
        file_path.write_text(content, encoding='utf-8')
        return True
    
    return False

def main():
    """Add error handling to all Playwright test files"""
    test_dir = Path(__file__).parent
    
    playwright_tests = []
    for test_file in test_dir.glob('TC*.py'):
        name = test_file.stem
        parts = name.split('_', 1)
        if len(parts) > 1 and parts[1][0].isupper():
            playwright_tests.append(test_file)
    
    print(f"Found {len(playwright_tests)} Playwright test files")
    
    updated_count = 0
    for test_file in playwright_tests:
        try:
            if fix_test_file(test_file):
                print(f"[OK] Updated: {test_file.name}")
                updated_count += 1
            else:
                print(f"[SKIP] No changes: {test_file.name}")
        except Exception as e:
            print(f"[ERROR] Failed: {test_file.name}: {e}")
    
    print(f"\n[OK] Updated {updated_count} test files")

if __name__ == '__main__':
    main()

