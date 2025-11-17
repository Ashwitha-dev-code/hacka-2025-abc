"""
Script to fix all Playwright test files to use proper page references and robust selectors
This replaces brittle XPath selectors and fixes page reference issues
"""
import re
import os
from pathlib import Path

def fix_test_file(file_path: Path):
    """Fix a single test file"""
    print(f"Fixing {file_path.name}...")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Fix 1: Replace context.pages[-1] with proper page reference
    # Pattern: frame = context.pages[-1] -> # Use the page variable directly
    content = re.sub(
        r'frame = context\.pages\[-1\]\s*\n\s*# Ensure we have a valid page\s*\n\s*if not context\.pages:\s*\n\s*raise Exception\("No pages available in context"\)\s*\n\s*current_page = context\.pages\[-1\]\s*\n\s*if current_page\.is_closed\(\):\s*\n\s*raise Exception\("Page is closed"\)\s*\n\s*frame = current_page',
        '# Use the page variable directly',
        content
    )
    
    # Fix 2: Replace all frame = context.pages[-1] with # Use page directly
    content = re.sub(
        r'frame = context\.pages\[-1\]',
        '# Use page directly',
        content
    )
    
    # Fix 3: Replace elem = frame.locator with elem = page.locator
    content = re.sub(
        r'elem = frame\.locator\(',
        'elem = page.locator(',
        content
    )
    
    # Fix 4: Replace expect(frame.locator with expect(page.locator
    content = re.sub(
        r'expect\(frame\.locator\(',
        'expect(page.locator(',
        content
    )
    
    # Fix 5: Add proper page initialization if missing
    if 'page = await context.new_page()' not in content and 'async def test_' in content:
        # Find the context creation line
        context_match = re.search(r'context = await browser\.new_context\([^)]+\)', content)
        if context_match:
            insert_pos = context_match.end()
            # Check if page creation already exists after context
            if 'page = await context.new_page()' not in content[insert_pos:insert_pos+200]:
                page_init = '\n        \n        # Open a new page\n        page = await context.new_page()\n        \n        # Capture console errors\n        console_errors = []\n        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)\n        page.on("pageerror", lambda err: console_errors.append(str(err)))\n        '
                content = content[:insert_pos] + page_init + content[insert_pos:]
    
    # Fix 6: Replace XPath selectors with more robust selectors
    xpath_replacements = {
        r'xpath=html/body/main/section/div\[2\]/div/div\[3\]/a/button': 'button:has-text("Get Started"), a:has-text("Get Started")',
        r'xpath=html/body/main/section\[8\]/div/div/div/a/button': 'a:has-text("Try Chatbot"), button:has-text("Try Chatbot")',
        r'xpath=html/body/div/header/div/div\[2\]/a/button': 'a:has-text("Request New Vendor"), button:has-text("Request New Vendor")',
    }
    
    for xpath_pattern, replacement in xpath_replacements.items():
        # Replace in locator calls
        content = re.sub(
            rf"locator\('{re.escape(xpath_pattern)}'\)",
            f"locator('{replacement}').first",
            content
        )
    
    # Fix 7: Add proper imports if missing
    if 'from test_helpers import PageHelpers' not in content and 'async def test_' in content:
        # Find the imports section
        import_match = re.search(r'^import\s+', content, re.MULTILINE)
        if import_match:
            insert_pos = content.rfind('\n', 0, import_match.end())
            if insert_pos == -1:
                insert_pos = 0
            content = content[:insert_pos] + 'from test_helpers import PageHelpers\n' + content[insert_pos:]
    
    # Fix 8: Add proper page state checks before interactions
    # Add check after navigation
    if 'await page.goto(' in content and 'if page.is_closed():' not in content:
        content = re.sub(
            r'(await page\.goto\([^)]+\))\s*\n',
            r'\1\n        \n        # Verify page is not closed\n        if page.is_closed():\n            raise Exception("Page closed unexpectedly after navigation")\n        \n        # Wait for page to be fully ready\n        await PageHelpers.wait_for_page_ready(page)\n        ',
            content
        )
    
    # Fix 9: Replace brittle XPath with text-based selectors where possible
    # This is a more complex replacement that needs context awareness
    # We'll do simple pattern replacements for common cases
    
    # Only write if content changed
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  ✅ Fixed {file_path.name}")
        return True
    else:
        print(f"  ⏭️  No changes needed for {file_path.name}")
        return False

def main():
    """Fix all test files"""
    test_dir = Path(__file__).parent
    test_files = list(test_dir.glob('TC*.py'))
    
    # Exclude the FIXED version and backend API tests
    test_files = [f for f in test_files if 'FIXED' not in f.name and not f.name.startswith('TC00') or 'frontend' in f.name.lower() or 'playwright' in f.name.lower()]
    
    # Focus on frontend Playwright tests (TC002-TC023)
    frontend_tests = [f for f in test_files if any(f.name.startswith(f'TC{i:03d}') for i in range(2, 24))]
    
    print(f"Found {len(frontend_tests)} frontend test files to fix")
    
    fixed_count = 0
    for test_file in sorted(frontend_tests):
        try:
            if fix_test_file(test_file):
                fixed_count += 1
        except Exception as e:
            print(f"  ❌ Error fixing {test_file.name}: {e}")
    
    print(f"\n✅ Fixed {fixed_count} test files")

if __name__ == "__main__":
    main()

