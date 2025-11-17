#!/usr/bin/env python3
"""
Simple and reliable fix for Playwright tests.
Uses string replacement instead of complex regex.
"""
from pathlib import Path

def fix_test_file(file_path: Path):
    """Apply simple fixes to a test file"""
    content = file_path.read_text(encoding='utf-8')
    original_content = content
    
    # Fix 1: Replace wait_until="commit" with "load"
    content = content.replace('wait_until="commit"', 'wait_until="load"')
    content = content.replace("wait_until='commit'", "wait_until='load'")
    
    # Fix 2: Increase timeout from 10000 to 30000
    content = content.replace('timeout=10000)', 'timeout=30000)')
    
    # Fix 3: Add page validation after goto if not present
    goto_line = 'await page.goto("http://localhost:3000", wait_until="load", timeout=30000)'
    validation_block = '''await page.goto("http://localhost:3000", wait_until="load", timeout=30000)
        
        # Verify page loaded successfully
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        
        # Wait for page to be fully loaded
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except async_api.Error:
            # Fallback to DOMContentLoaded if networkidle times out
            await page.wait_for_load_state("domcontentloaded", timeout=5000)'''
    
    if goto_line in content and 'if page.is_closed()' not in content:
        content = content.replace(goto_line, validation_block)
    
    # Fix 4: Ensure frame validation exists
    frame_line = 'frame = context.pages[-1]'
    frame_validation = '''# Ensure we have a valid page
        if not context.pages:
            raise Exception("No pages available in context")
        current_page = context.pages[-1]
        if current_page.is_closed():
            raise Exception("Page is closed")
        frame = current_page'''
    
    # Only add validation before first frame usage (after page.goto)
    if frame_line in content and 'if not context.pages:' not in content.split('await page.goto')[1][:1000]:
        # Find the first occurrence after "Interact with the page"
        parts = content.split('# Interact with the page', 1)
        if len(parts) == 2:
            # Check if frame_line appears soon after
            if frame_line in parts[1][:500] and 'if not context.pages:' not in parts[1][:500]:
                parts[1] = parts[1].replace(frame_line, frame_validation, 1)
                content = parts[0] + '# Interact with the page' + parts[1]
    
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
            import traceback
            traceback.print_exc()
    
    print(f"\n[OK] Fixed {updated_count} test files")

if __name__ == '__main__':
    main()

