#!/usr/bin/env python3
"""
Script to fix Playwright tests by replacing page.wait_for_timeout with frame.wait_for_timeout
and ensuring consistent use of frame vs page objects.
"""
import re
from pathlib import Path

def fix_test_file(file_path: Path):
    """Fix a Playwright test file to use frame consistently"""
    content = file_path.read_text(encoding='utf-8')
    original_content = content
    
    # Fix 1: Replace page.wait_for_timeout with frame.wait_for_timeout
    # Pattern: await page.wait_for_timeout(3000); await elem.click(timeout=5000)
    # Where elem comes from frame.locator()
    # Replace with: await elem.wait_for(state="visible", timeout=8000); await elem.click()
    
    # More comprehensive fix: Replace all page.wait_for_timeout with element waiting
    # Pattern: await page.wait_for_timeout(X); await elem.action()
    pattern1 = r'await page\.wait_for_timeout\((\d+)\);\s*await elem\.(click|fill|type)\(([^)]*)\)'
    
    def replace_with_element_wait(match):
        timeout = match.group(1)
        action = match.group(2)
        params = match.group(3)
        # Use longer timeout for element wait (original timeout + action timeout)
        total_timeout = int(timeout) + 5000
        if action == 'click':
            return f'await elem.wait_for(state="visible", timeout={total_timeout}); await elem.click()'
        elif action == 'fill':
            return f'await elem.wait_for(state="visible", timeout={total_timeout}); await elem.fill({params})'
        else:
            return f'await elem.wait_for(state="visible", timeout={total_timeout}); await elem.{action}({params})'
    
    content = re.sub(pattern1, replace_with_element_wait, content)
    
    # Fix 2: Replace page.wait_for_timeout() standalone calls with frame.wait_for_timeout()
    # But only if frame is defined in scope
    pattern2 = r'await page\.wait_for_timeout\((\d+)\)'
    # Check if frame is used in the function
    if 'frame = context.pages[-1]' in content or 'frame.locator' in content:
        # Replace with frame.wait_for_timeout or asyncio.sleep
        content = re.sub(pattern2, r'await asyncio.sleep(int(\1)/1000)', content)
    
    # Fix 3: Ensure page.goto uses the correct page object
    # page.goto should work, but let's make sure we wait properly after
    pattern3 = r'(await page\.goto\([^)]+\))\s*\n\s*# Wait for'
    if not re.search(pattern3, content):
        # Add wait after goto if not present
        goto_pattern = r'(await page\.goto\([^,]+,\s*wait_until="[^"]+",\s*timeout=\d+\))\s*\n'
        replacement3 = r'\1\n        # Wait for page to fully load\n        await page.wait_for_load_state("networkidle", timeout=10000)\n'
        content = re.sub(goto_pattern, replacement3, content, count=1)
    
    # Fix 4: Add try-except around critical interactions
    # This is complex, so we'll add a comment instead
    
    if content != original_content:
        file_path.write_text(content, encoding='utf-8')
        return True
    
    return False

def main():
    """Fix all Playwright test files"""
    test_dir = Path(__file__).parent
    
    # Find all Playwright frontend test files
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
            import traceback
            traceback.print_exc()
    
    print(f"\n[OK] Updated {updated_count} test files")
    print("\n[INFO] Tests now use element.wait_for() instead of page.wait_for_timeout()")
    print("      This ensures elements are visible before interaction")

if __name__ == '__main__':
    main()

