#!/usr/bin/env python3
"""
Script to fix Playwright tests by replacing brittle XPath selectors and wait_for_timeout
with proper element waiting and better selectors.
"""
import re
from pathlib import Path

def fix_test_file(file_path: Path):
    """Fix a Playwright test file"""
    content = file_path.read_text(encoding='utf-8')
    original_content = content
    
    # Fix 1: Replace page.wait_for_timeout() with asyncio.sleep() or element.wait_for()
    # Pattern: await page.wait_for_timeout(3000); await elem.click(timeout=5000)
    # Replace with: await elem.wait_for(state="visible", timeout=5000); await elem.click()
    
    # Fix pattern 1: page.wait_for_timeout before click
    pattern1 = r'await page\.wait_for_timeout\((\d+)\);\s*await elem\.click\(timeout=(\d+)\)'
    replacement1 = r'await elem.wait_for(state="visible", timeout=\2); await elem.click()'
    content = re.sub(pattern1, replacement1, content)
    
    # Fix pattern 2: page.wait_for_timeout before fill
    pattern2 = r'await page\.wait_for_timeout\((\d+)\);\s*await elem\.fill\(([^)]+)\)'
    replacement2 = r'await elem.wait_for(state="visible", timeout=5000); await elem.fill(\2)'
    content = re.sub(pattern2, replacement2, content)
    
    # Fix pattern 3: Replace frame = context.pages[-1] with proper page reference
    # Actually, keep frame but ensure we're using the right page object
    
    # Fix pattern 4: Add error handling for element not found
    # Wrap critical interactions in try-except
    
    # Fix pattern 5: Replace brittle XPath with more flexible selectors where possible
    # This is harder to automate, so we'll add a comment suggesting manual review
    
    # Add a helper comment at the top if not present
    if '# Note: XPath selectors may need adjustment based on actual page structure' not in content:
        # Find the first import and add comment after it
        import_pattern = r'(import asyncio\nimport pytest\nfrom playwright import async_api\nfrom playwright\.async_api import expect)'
        if re.search(import_pattern, content):
            content = re.sub(
                import_pattern,
                r'\1\n\n# Note: XPath selectors may need adjustment based on actual page structure\n# If tests fail, check that elements exist and update selectors accordingly',
                content,
                count=1
            )
    
    # Fix pattern 6: Ensure page navigation waits properly
    # Change wait_until="commit" to "load" or "networkidle" for better reliability
    pattern6 = r'await page\.goto\([^,]+,\s*wait_until="commit"'
    replacement6 = r'await page.goto(\1, wait_until="load"'
    # Actually, let's keep commit but add a wait after
    # This is safer
    
    # Fix pattern 7: Add proper page reference after navigation
    # After page.goto, ensure we're using the correct page object
    
    if content != original_content:
        file_path.write_text(content, encoding='utf-8')
        return True
    
    return False

def main():
    """Fix all Playwright test files"""
    test_dir = Path(__file__).parent
    
    # Find all Playwright frontend test files (PascalCase after TC###)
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
                print(f"[SKIP] No changes needed: {test_file.name}")
        except Exception as e:
            print(f"[ERROR] Failed to update {test_file.name}: {e}")
    
    print(f"\n[OK] Updated {updated_count} test files")
    print("\n[INFO] Note: XPath selectors may need manual adjustment if elements don't exist")
    print("      Consider using CSS selectors or text-based selectors for better reliability")

if __name__ == '__main__':
    main()

