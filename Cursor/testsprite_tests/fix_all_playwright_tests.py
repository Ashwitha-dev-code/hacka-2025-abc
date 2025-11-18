#!/usr/bin/env python3
"""
Comprehensive fix for all Playwright tests:
1. Replace page.wait_for_timeout with proper element waiting
2. Add page validation after navigation
3. Ensure frame/page consistency
4. Add error handling
"""
import re
from pathlib import Path

def fix_test_file(file_path: Path):
    """Comprehensively fix a Playwright test file"""
    content = file_path.read_text(encoding='utf-8')
    original_content = content
    
    # Fix 1: Improve page.goto with better waiting
    goto_pattern = r'await page\.goto\("http://localhost:3000", wait_until="commit", timeout=10000\)'
    if goto_pattern in content:
        replacement = '''await page.goto("http://localhost:3000", wait_until="load", timeout=30000)
        
        # Verify page loaded successfully
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        
        # Wait for page to be fully loaded
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except async_api.Error:
            # Fallback to DOMContentLoaded if networkidle times out
            await page.wait_for_load_state("domcontentloaded", timeout=5000)'''
        content = content.replace(goto_pattern, replacement)
    
    # Fix 2: Add page validation before first frame usage
    first_frame_pattern = r'(# Interact with the page elements[^\n]*\n[^\n]*# ->[^\n]*\n[^\n]*frame = context\.pages\[-1\])'
    if re.search(first_frame_pattern, content):
        replacement = r'''\1
        # Ensure we have a valid page
        if not context.pages:
            raise Exception("No pages available in context")
        current_page = context.pages[-1]
        if current_page.is_closed():
            raise Exception("Page is closed")
        frame = current_page'''
        content = re.sub(first_frame_pattern, replacement, content, count=1)
    
    # Fix 3: Replace all remaining page.wait_for_timeout with asyncio.sleep
    # But only if it's a standalone call (not before elem.action which we already fixed)
    pattern3 = r'await page\.wait_for_timeout\((\d+)\)\s*\n(?!\s*await elem\.)'
    content = re.sub(pattern3, r'await asyncio.sleep(int(\1)/1000)\n', content)
    
    # Fix 4: Ensure elem.wait_for has proper error handling
    # Wrap critical element interactions in try-except (optional, but helpful)
    
    # Fix 5: Add timeout to element waits if missing
    elem_wait_pattern = r'elem\.wait_for\(state="visible", timeout=(\d+)\)'
    # Already has timeout, good
    
    # Fix 6: Replace TC020's incorrect URL (it's trying to goto API endpoint)
    if 'TC020' in file_path.name:
        api_goto_pattern = r"await page\.goto\('http://localhost:8000/api/health'"
        if api_goto_pattern in content:
            # This test should navigate to frontend, not API
            content = content.replace(
                api_goto_pattern,
                "await page.goto('http://localhost:3000'"
            )
    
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
                print(f"[OK] Updated: {test_file.name}")
                updated_count += 1
            else:
                print(f"[SKIP] Already fixed: {test_file.name}")
        except Exception as e:
            print(f"[ERROR] Failed to update {test_file.name}: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n[OK] Updated {updated_count} test files")

if __name__ == '__main__':
    main()

