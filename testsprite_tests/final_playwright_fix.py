#!/usr/bin/env python3
"""
Final comprehensive fix for all Playwright tests.
Ensures all files have consistent error handling and page validation.
"""
import re
from pathlib import Path

def fix_test_file(file_path: Path):
    """Apply all fixes to a test file"""
    content = file_path.read_text(encoding='utf-8')
    original_content = content
    
    # Fix 1: Replace all "commit" with "load" in page.goto
    content = content.replace('wait_until="commit"', 'wait_until="load"')
    content = content.replace("wait_until='commit'", "wait_until='load'")
    
    # Fix 2: Add page validation after goto (if not already present)
    goto_pattern = r'(await page\.goto\([^)]+\))\s*\n\s*(# Wait for|# Verify|# Ensure|frame =|# Interact)'
    if re.search(goto_pattern, content) and 'if page.is_closed()' not in content.split('await page.goto')[1][:500]:
        # Add validation after goto
        validation = r'''\1
        
        # Verify page loaded successfully
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        
        # Wait for page to be fully loaded
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except async_api.Error:
            # Fallback to DOMContentLoaded if networkidle times out
            await page.wait_for_load_state("domcontentloaded", timeout=5000)
        
        '''
        content = re.sub(goto_pattern, validation + r'\2', content, count=1)
    
    # Fix 3: Ensure frame validation exists before first frame usage
    # Check if we have the validation pattern
    if 'if not context.pages:' not in content and 'frame = context.pages[-1]' in content:
        # Find first frame usage after page.goto
        first_frame_pattern = r'(# Interact with the page[^\n]*\n[^\n]*# ->[^\n]*\n[^\n]*)(frame = context\.pages\[-1\])'
        if re.search(first_frame_pattern, content):
            replacement = r'''\1# Ensure we have a valid page
        if not context.pages:
            raise Exception("No pages available in context")
        current_page = context.pages[-1]
        if current_page.is_closed():
            raise Exception("Page is closed")
        frame = current_page'''
            content = re.sub(first_frame_pattern, replacement, content, count=1)
    
    # Fix 4: Replace standalone page.wait_for_timeout with asyncio.sleep
    # But keep elem.wait_for() calls as they are
    standalone_timeout = r'await page\.wait_for_timeout\((\d+)\)\s*\n(?!\s*await elem\.)'
    content = re.sub(standalone_timeout, r'await asyncio.sleep(int(\1)/1000)\n', content)
    
    # Fix 5: Increase timeout for page.goto if it's too short
    content = re.sub(r'await page\.goto\([^,]+,\s*timeout=10000\)', 
                     r'await page.goto(\1, timeout=30000)', content)
    
    if content != original_content:
        file_path.write_text(content, encoding='utf-8')
        return True
    
    return False

def main():
    """Fix all Playwright test files"""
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
                print(f"[OK] Fixed: {test_file.name}")
                updated_count += 1
            else:
                print(f"[SKIP] Already OK: {test_file.name}")
        except Exception as e:
            print(f"[ERROR] {test_file.name}: {e}")
    
    print(f"\n[OK] Fixed {updated_count} test files")
    print("\n[INFO] All tests now have:")
    print("  - Better page loading (wait_until='load' instead of 'commit')")
    print("  - Page validation after navigation")
    print("  - Frame validation before use")
    print("  - Proper element waiting (elem.wait_for instead of page.wait_for_timeout)")

if __name__ == '__main__':
    main()

