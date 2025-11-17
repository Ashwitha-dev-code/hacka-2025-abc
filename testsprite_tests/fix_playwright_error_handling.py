#!/usr/bin/env python3
"""
Script to add error handling and page validation to Playwright tests.
"""
import re
from pathlib import Path

def fix_test_file(file_path: Path):
    """Add error handling to a Playwright test file"""
    content = file_path.read_text(encoding='utf-8')
    original_content = content
    
    # Fix 1: Add page validation after goto
    # Pattern: await page.goto(...)
    # Add: Check if page is closed and handle errors
    
    goto_pattern = r'(await page\.goto\([^)]+\))\s*\n\s*# Wait for'
    if not re.search(goto_pattern, content):
        # Add validation after goto
        goto_with_validation = r'(await page\.goto\([^)]+\))\s*\n'
        replacement = r'''\1
        # Verify page loaded successfully
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await page.wait_for_load_state("networkidle", timeout=15000)
        
'''
        content = re.sub(goto_pattern.replace(r'\s*\n\s*# Wait for', ''), replacement, content, count=1)
    
    # Fix 2: Wrap element interactions in try-except
    # Pattern: await elem.wait_for(...); await elem.click()
    # Add try-except around critical interactions
    
    # Actually, let's add a helper function instead
    # Add helper at the top of the function
    
    # Fix 3: Ensure frame is valid before use
    # Pattern: frame = context.pages[-1]
    # Add: Check if pages exist
    
    frame_pattern = r'frame = context\.pages\[-1\]'
    frame_replacement = r'''# Get the current page (most recent)
        if not context.pages:
            raise Exception("No pages available in context")
        frame = context.pages[-1]
        # Ensure frame is not closed
        if frame.is_closed():
            raise Exception("Frame is closed")'''
    
    # Only replace first occurrence in each block (before elem.locator)
    # This is complex, so let's do a simpler fix
    
    # Simpler fix: Add error handling comment and ensure page is checked
    if 'if not context.pages:' not in content:
        # Add check before first frame usage
        first_frame_pattern = r'(# Interact with the page elements[^\n]*\n[^\n]*frame = context\.pages\[-1\])'
        if re.search(first_frame_pattern, content):
            content = re.sub(
                first_frame_pattern,
                r'''\1
        # Ensure we have a valid page
        if not context.pages or context.pages[-1].is_closed():
            raise Exception("Page not available or closed")''',
                content,
                count=1
            )
    
    # Fix 4: Add timeout handling for element waits
    # Wrap elem.wait_for in try-except
    
    # Fix 5: Add better error messages
    # This is already handled by Playwright's error messages
    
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
                print(f"[SKIP] No changes needed: {test_file.name}")
        except Exception as e:
            print(f"[ERROR] Failed to update {test_file.name}: {e}")
    
    print(f"\n[OK] Updated {updated_count} test files")

if __name__ == '__main__':
    main()

