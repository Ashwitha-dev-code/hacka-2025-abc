"""
Comprehensive test fixer that updates all Playwright test files to use proper patterns
This script fixes common issues:
1. Replaces context.pages[-1] with proper page references
2. Replaces brittle XPath selectors with robust selectors
3. Adds proper error handling and page state checks
4. Ensures all tests follow the TC001_FIXED pattern
"""
import re
import os
from pathlib import Path
from typing import List, Tuple

# Template for test file structure
TEST_TEMPLATE = '''"""
{test_description}
"""
import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers


@pytest.mark.asyncio
async def {test_function_name}():
    pw = None
    browser = None
    context = None
    
    try:
        # Start a Playwright session
        pw = await async_api.async_playwright().start()
        
        # Launch browser in headless mode
        browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--window-size=1280,720",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ],
        )
        
        # Create browser context with video recording
        from pathlib import Path
        video_dir = Path(__file__).parent / "test-results" / "videos"
        video_dir.mkdir(parents=True, exist_ok=True)
        
        context = await browser.new_context(
            viewport={{"width": 1280, "height": 720}},
            record_video_dir=str(video_dir),
            record_video_size={{"width": 1280, "height": 720}},
            ignore_https_errors=True,
        )
        context.set_default_timeout(20000)
        
        # Open a new page
        page = await context.new_page()
        
        # Capture console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        
        {test_body}
        
        print("✅ Test passed!")
        await asyncio.sleep(1)
    
    except Exception as e:
        # Take screenshot on failure
        try:
            if 'page' in locals() and not page.is_closed():
                await page.screenshot(path=f"test-results/screenshots/{test_name}_ERROR.png", full_page=True)
        except:
            pass
        raise e
    
    finally:
        if context:
            try:
                await context.close()
            except:
                pass
        if browser:
            try:
                await browser.close()
            except:
                pass
        if pw:
            try:
                await pw.stop()
            except:
                pass
'''

def fix_xpath_selector(xpath: str) -> str:
    """Convert XPath selector to more robust selector"""
    xpath_mappings = {
        'html/body/main/section/div[2]/div/div[3]/a/button': 'button:has-text("Get Started"), a:has-text("Get Started")',
        'html/body/main/section[8]/div/div/div/a/button': 'a:has-text("Try Chatbot"), button:has-text("Try Chatbot")',
        'html/body/div/header/div/div[2]/a/button': 'a:has-text("Request New Vendor"), button:has-text("Request New Vendor")',
        'html/body/div/div/div[2]/div[2]/form/div[4]/button': 'button[role="combobox"], [role="combobox"]',
        'html/body/div/div/div[2]/div[2]/form/div[2]/input': 'input[name="vendor_email"], #vendor_email, input[type="email"]',
        'html/body/div/div/div[2]/div[2]/form/div[6]/button[2]': 'button:has-text("Send Invitation")',
    }
    
    for xpath_pattern, replacement in xpath_mappings.items():
        if xpath_pattern in xpath:
            return replacement
    
    return None

def extract_test_logic(content: str) -> Tuple[str, str]:
    """Extract test function name and body from content"""
    # Find test function
    test_match = re.search(r'async def (test_\w+)\([^)]*\):', content)
    if not test_match:
        return None, None
    
    test_function_name = test_match.group(1)
    
    # Extract test body (between try and finally)
    try_match = re.search(r'try:\s*\n(.*?)(?=\n\s+finally:)', content, re.DOTALL)
    if try_match:
        test_body = try_match.group(1)
    else:
        # Fallback: extract everything after function definition
        func_end = test_match.end()
        test_body = content[func_end:].strip()
    
    return test_function_name, test_body

def fix_test_file(file_path: Path) -> bool:
    """Fix a single test file"""
    print(f"Fixing {file_path.name}...")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Skip if already fixed (has PageHelpers import)
    if 'from test_helpers import PageHelpers' in content and 'context.pages[-1]' not in content:
        print(f"  ⏭️  Already fixed: {file_path.name}")
        return False
    
    # Fix 1: Replace all context.pages[-1] with page
    content = re.sub(
        r'frame = context\.pages\[-1\]\s*\n\s*# Ensure we have a valid page\s*\n\s*if not context\.pages:\s*\n\s*raise Exception\("No pages available in context"\)\s*\n\s*current_page = context\.pages\[-1\]\s*\n\s*if current_page\.is_closed\(\):\s*\n\s*raise Exception\("Page is closed"\)\s*\n\s*frame = current_page',
        '# Use page directly',
        content
    )
    
    content = re.sub(r'frame = context\.pages\[-1\]', '# Use page directly', content)
    
    # Fix 2: Replace frame.locator with page.locator
    content = re.sub(r'elem = frame\.locator\(', 'elem = page.locator(', content)
    content = re.sub(r'expect\(frame\.locator\(', 'expect(page.locator(', content)
    
    # Fix 3: Add PageHelpers import if missing
    if 'from test_helpers import PageHelpers' not in content:
        # Add after other imports
        import_pattern = r'(from playwright\.async_api import expect)'
        if re.search(import_pattern, content):
            content = re.sub(import_pattern, r'\1\nfrom test_helpers import PageHelpers', content)
        else:
            # Add at the top after imports
            content = re.sub(r'(import pytest\n)', r'\1from test_helpers import PageHelpers\n', content)
    
    # Fix 4: Add proper page initialization if missing
    if 'page = await context.new_page()' not in content:
        context_match = re.search(r'context = await browser\.new_context\([^)]+\)', content)
        if context_match:
            insert_pos = context_match.end()
            page_init = '''
        # Open a new page
        page = await context.new_page()
        
        # Capture console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        '''
            content = content[:insert_pos] + page_init + content[insert_pos:]
    
    # Fix 5: Add page ready check after navigation
    if 'await page.goto(' in content and 'PageHelpers.wait_for_page_ready' not in content:
        content = re.sub(
            r'(await page\.goto\([^)]+\))\s*\n',
            r'\1\n        \n        # Wait for page to be fully ready\n        await PageHelpers.wait_for_page_ready(page)\n        \n        # Verify page is not closed\n        if page.is_closed():\n            raise Exception("Page closed unexpectedly after navigation")\n        ',
            content
        )
    
    # Fix 6: Replace XPath selectors with robust selectors
    xpath_patterns = [
        (r"locator\('xpath=html/body/main/section/div\[2\]/div/div\[3\]/a/button'\)", "get_by_role('button', name='Get Started', exact=False).first"),
        (r"locator\('xpath=html/body/div/header/div/div\[2\]/a/button'\)", "get_by_text('Request New Vendor', exact=False).first"),
        (r"locator\('xpath=html/body/div/div/div\[2\]/div\[2\]/form/div\[2\]/input'\)", "locator('#vendor_email').first"),
        (r"locator\('xpath=html/body/div/div/div\[2\]/div\[2\]/form/div\[6\]/button\[2\]'\)", "get_by_role('button', name='Send Invitation', exact=False).first"),
    ]
    
    for pattern, replacement in xpath_patterns:
        content = re.sub(pattern, replacement, content)
    
    # Fix 7: Improve error handling in finally block
    if 'finally:' in content and 'try:' in content:
        # Ensure proper cleanup
        finally_block = re.search(r'finally:\s*\n(.*)', content, re.DOTALL)
        if finally_block:
            cleanup_code = '''finally:
        if context:
            try:
                await context.close()
            except:
                pass
        if browser:
            try:
                await browser.close()
            except:
                pass
        if pw:
            try:
                await pw.stop()
            except:
                pass
'''
            content = re.sub(r'finally:.*', cleanup_code, content, flags=re.DOTALL)
    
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
    """Fix all frontend test files"""
    test_dir = Path(__file__).parent
    
    # Get all frontend Playwright test files (TC002-TC023)
    test_files = []
    for i in range(2, 24):
        pattern = f'TC{i:03d}_*.py'
        test_files.extend(test_dir.glob(pattern))
    
    # Exclude backend API tests and already fixed files
    test_files = [
        f for f in test_files 
        if 'FIXED' not in f.name 
        and not any(x in f.name for x in ['health_check', 'readiness', 'send_otp', 'verify_otp', 'set_password', 'login_with_password', 'create_vendor_request', 'get_vendors', 'submit_', 'get_vendor_details', 'get_procurement_dashboard', 'list_followups', 'get_health_agents', 'get_metrics', 'refresh_token', 'logout', 'chatbot_chat'])
    ]
    
    print(f"Found {len(test_files)} frontend test files to fix\n")
    
    fixed_count = 0
    for test_file in sorted(test_files):
        try:
            if fix_test_file(test_file):
                fixed_count += 1
        except Exception as e:
            print(f"  ❌ Error fixing {test_file.name}: {e}")
    
    print(f"\n✅ Fixed {fixed_count} test files")
    print(f"📝 Run tests with: pytest --html=test-results/report.html --self-contained-html")

if __name__ == "__main__":
    main()

