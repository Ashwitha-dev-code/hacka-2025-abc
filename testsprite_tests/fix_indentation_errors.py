"""
Fix indentation errors in test files
Fixes lines that have incorrect indentation after page.is_closed() checks
"""
import re
from pathlib import Path

def fix_indentation(file_path: Path) -> bool:
    """Fix indentation errors in a test file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    original_lines = lines.copy()
    fixed_lines = []
    
    for i, line in enumerate(lines):
        # Fix lines that have incorrect indentation after page.is_closed() check
        # Pattern: line starts with many spaces + await/if/try/except that should be at function level
        if i > 0:
            prev_line = lines[i-1].rstrip()
            # Check if previous line ends with page.is_closed() check
            if 'if page.is_closed():' in prev_line or 'raise Exception("Page closed unexpectedly after navigation")' in prev_line:
                # Next line should be at proper indentation level (8 spaces for try block content)
                if line.strip().startswith('await ') or line.strip().startswith('if ') or line.strip().startswith('try ') or line.strip().startswith('except '):
                    # Check if it's over-indented (more than 16 spaces)
                    indent = len(line) - len(line.lstrip())
                    if indent > 16:
                        # Fix to proper indentation (8 spaces)
                        fixed_lines.append(' ' * 8 + line.lstrip())
                        continue
        
        # Fix duplicate page.is_closed() checks
        if 'if page.is_closed():' in line and i > 0:
            # Check if previous line also has page.is_closed()
            if i > 1 and 'if page.is_closed():' in lines[i-2]:
                # Skip this duplicate
                continue
        
        fixed_lines.append(line)
    
    # Join and fix any remaining issues with regex
    content = ''.join(fixed_lines)
    
    # Fix pattern: raise Exception(...) followed by incorrectly indented await
    content = re.sub(
        r'(raise Exception\("Page closed unexpectedly after navigation"\))\s*\n\s{16,}(await asyncio\.sleep)',
        r'\1\n        \2',
        content
    )
    
    # Fix duplicate page.is_closed() checks
    content = re.sub(
        r'if page\.is_closed\(\):\s*\n\s+raise Exception\("Page closed unexpectedly after navigation"\)\s*\n\s+if page\.is_closed\(\):',
        'if page.is_closed():\n            raise Exception("Page closed unexpectedly after navigation")',
        content
    )
    
    # Fix incorrectly indented await after raise Exception
    content = re.sub(
        r'(raise Exception\("[^"]+"\))\s*\n\s{12,}(await asyncio\.sleep)',
        r'\1\n        \2',
        content
    )
    
    if content != ''.join(original_lines):
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

def main():
    """Fix indentation in all test files"""
    test_dir = Path(__file__).parent
    
    # Get all test files
    test_files = list(test_dir.glob('TC*.py'))
    
    # Exclude FIXED versions
    test_files = [f for f in test_files if 'FIXED' not in f.name]
    
    print(f"Fixing indentation in {len(test_files)} test files...\n")
    
    fixed_count = 0
    for test_file in sorted(test_files):
        try:
            if fix_indentation(test_file):
                print(f"  ✅ Fixed {test_file.name}")
                fixed_count += 1
        except Exception as e:
            print(f"  ❌ Error fixing {test_file.name}: {e}")
    
    print(f"\n✅ Fixed {fixed_count} files")

if __name__ == "__main__":
    main()

