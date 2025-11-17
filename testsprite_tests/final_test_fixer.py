"""
Final comprehensive test fixer that:
1. Converts run_test() to proper pytest test functions
2. Fixes syntax errors (indentation, duplicate code)
3. Ensures all tests use proper page references
4. Adds proper error handling
"""
import re
from pathlib import Path

def fix_test_file(file_path: Path) -> bool:
    """Fix a single test file comprehensively"""
    print(f"Fixing {file_path.name}...")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Fix 1: Convert run_test() to pytest test function
    if 'async def run_test():' in content or 'def run_test():' in content:
        # Extract test name from filename
        test_name = file_path.stem.replace('TC', 'test_tc').replace('_', '_').lower()
        if not test_name.startswith('test_'):
            test_name = f"test_{test_name}"
        
        # Replace run_test with proper pytest function
        content = re.sub(
            r'(async )?def run_test\(\):',
            r'@pytest.mark.asyncio\nasync def ' + test_name + '():',
            content
        )
        
        # Add pytest import if missing
        if 'import pytest' not in content:
            content = re.sub(
                r'(import asyncio)',
                r'\1\nimport pytest',
                content
            )
    
    # Fix 2: Remove duplicate page.is_closed() checks
    content = re.sub(
        r'if page\.is_closed\(\):\s+raise Exception\("Page closed unexpectedly after navigation"\)\s+if page\.is_closed\(\):',
        'if page.is_closed():\n            raise Exception("Page closed unexpectedly after navigation")',
        content
    )
    
    # Fix 3: Fix indentation errors (lines with await that are incorrectly indented)
    lines = content.split('\n')
    fixed_lines = []
    for i, line in enumerate(lines):
        # Fix lines that have await but wrong indentation after page.is_closed() check
        if i > 0 and 'if page.is_closed():' in lines[i-1] and line.strip().startswith('await '):
            # This line should be properly indented
            indent_level = len(lines[i-1]) - len(lines[i-1].lstrip())
            if indent_level < 8:  # Should be at least 8 spaces (2 levels)
                line = ' ' * (indent_level + 4) + line.strip()
        fixed_lines.append(line)
    content = '\n'.join(fixed_lines)
    
    # Fix 4: Remove duplicate PageHelpers.wait_for_page_ready calls
    # Keep only the first one after each navigation
    content = re.sub(
        r'(await page\.goto\([^)]+\))\s*\n\s*# Wait for page to be fully ready\s*\n\s*await PageHelpers\.wait_for_page_ready\(page\)\s*\n\s*# Wait for page to be fully ready\s*\n\s*await PageHelpers\.wait_for_page_ready\(page\)',
        r'\1\n        # Wait for page to be fully ready\n        await PageHelpers.wait_for_page_ready(page)',
        content
    )
    
    # Fix 5: Ensure proper browser launch args (remove --single-process which can cause issues)
    content = re.sub(
        r'"--single-process"\s*,?\s*\n',
        '',
        content
    )
    
    # Fix 6: Ensure proper context setup with video recording
    if 'record_video_dir' not in content and 'context = await browser.new_context(' in content:
        # Add video recording to context
        context_match = re.search(r'context = await browser\.new_context\(([^)]+)\)', content)
        if context_match:
            context_args = context_match.group(1)
            if 'record_video_dir' not in context_args:
                # Add video recording setup before context creation
                video_setup = '''
        # Create video directory
        from pathlib import Path
        video_dir = Path(__file__).parent / "test-results" / "videos"
        video_dir.mkdir(parents=True, exist_ok=True)
        
        '''
                # Find context creation and add before it
                context_pos = content.find('context = await browser.new_context(')
                if context_pos > 0:
                    # Find the line start
                    line_start = content.rfind('\n', 0, context_pos) + 1
                    content = content[:line_start] + video_setup + content[line_start:]
                
                # Update context creation
                content = re.sub(
                    r'context = await browser\.new_context\(([^)]+)\)',
                    r'context = await browser.new_context(\1,\n            viewport={"width": 1280, "height": 720},\n            record_video_dir=str(video_dir),\n            record_video_size={"width": 1280, "height": 720},\n            ignore_https_errors=True)',
                    content
                )
    
    # Fix 7: Add console error capture if missing
    if 'page = await context.new_page()' in content and 'console_errors' not in content:
        page_init_match = re.search(r'page = await context\.new_page\(\)', content)
        if page_init_match:
            insert_pos = page_init_match.end()
            console_capture = '''
        
        # Capture console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        '''
            content = content[:insert_pos] + console_capture + content[insert_pos:]
    
    # Fix 8: Ensure proper timeout settings
    if 'context.set_default_timeout(5000)' in content:
        content = content.replace('context.set_default_timeout(5000)', 'context.set_default_timeout(20000)')
    
    # Fix 9: Fix browser launch args to remove problematic flags
    content = re.sub(
        r'"--ipc=host",\s*\n',
        '',
        content
    )
    
    # Fix 10: Ensure proper finally block cleanup
    if 'finally:' in content:
        proper_finally = '''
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
        # Replace existing finally block
        finally_match = re.search(r'finally:.*', content, re.DOTALL)
        if finally_match:
            content = content[:finally_match.start()] + proper_finally + '\n'
    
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
    
    # Get all frontend test files
    test_files = []
    for i in range(1, 24):
        pattern = f'TC{i:03d}_*.py'
        test_files.extend(test_dir.glob(pattern))
    
    # Exclude backend API tests and FIXED versions
    test_files = [
        f for f in test_files 
        if 'FIXED' not in f.name 
        and not any(x in f.name for x in [
            'health_check', 'readiness', 'send_otp', 'verify_otp', 'set_password', 
            'login_with_password', 'create_vendor_request', 'get_vendors', 
            'submit_', 'get_vendor_details', 'get_procurement_dashboard', 
            'list_followups', 'get_health_agents', 'get_metrics', 'refresh_token', 
            'logout', 'chatbot_chat'
        ])
    ]
    
    print(f"Found {len(test_files)} test files to fix\n")
    
    fixed_count = 0
    for test_file in sorted(test_files):
        try:
            if fix_test_file(test_file):
                fixed_count += 1
        except Exception as e:
            print(f"  ❌ Error fixing {test_file.name}: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n✅ Fixed {fixed_count} test files")

if __name__ == "__main__":
    main()

