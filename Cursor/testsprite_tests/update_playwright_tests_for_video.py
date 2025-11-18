#!/usr/bin/env python3
"""
Script to update all Playwright tests to enable video recording.
"""
import re
from pathlib import Path

def update_test_file(file_path: Path):
    """Update a Playwright test file to enable video recording"""
    content = file_path.read_text(encoding='utf-8')
    
    # Check if video recording is already configured
    if 'record_video_dir' in content:
        return False  # Already has video recording
    
    # Pattern to find: context = await browser.new_context()
    pattern = r'(context = await browser\.new_context\(\))'
    
    replacement = '''# Enable video recording - videos saved to test-results/videos/
        from pathlib import Path
        video_dir = Path(__file__).parent / "test-results" / "videos"
        video_dir.mkdir(parents=True, exist_ok=True)
        
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=str(video_dir),
            record_video_size={"width": 1280, "height": 720},
        )'''
    
    if re.search(pattern, content):
        content = re.sub(pattern, replacement, content)
        file_path.write_text(content, encoding='utf-8')
        return True
    
    return False

def main():
    """Update all Playwright test files"""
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
            if update_test_file(test_file):
                print(f"[OK] Updated: {test_file.name}")
                updated_count += 1
            else:
                print(f"[SKIP] Already has video recording: {test_file.name}")
        except Exception as e:
            print(f"[ERROR] Failed to update {test_file.name}: {e}")
    
    print(f"\n[OK] Updated {updated_count} test files with video recording")
    print("\nVideos will be saved to: test-results/videos/")

if __name__ == '__main__':
    main()

