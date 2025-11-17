"""
Pytest configuration and fixtures for TestSprite tests.
Enables video recording for Playwright frontend tests.
"""
import pytest
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from pathlib import Path
import os

# Create videos directory for test recordings
VIDEOS_DIR = Path(__file__).parent / "test-results" / "videos"
VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

@pytest.fixture(scope="function")
async def browser_context(browser: Browser, request):
    """
    Create a browser context with video recording enabled.
    Videos are saved per test function.
    """
    # Get test name for video file naming
    test_name = request.node.name.replace("test_", "").replace("_", "-")
    video_path = VIDEOS_DIR / f"{test_name}.webm"
    
    # Create context with video recording
    context = await browser.new_context(
        viewport={"width": 1280, "height": 720},
        record_video_dir=str(VIDEOS_DIR),
        record_video_size={"width": 1280, "height": 720},
    )
    
    yield context
    
    # Close context and save video
    await context.close()
    
    # Rename video file to match test name
    # Playwright saves videos with UUID names, we'll keep them as-is
    # but they'll be in the videos directory

@pytest.fixture(scope="function")
async def page(browser_context: BrowserContext):
    """
    Create a new page in the browser context.
    """
    page = await browser_context.new_page()
    yield page
    await page.close()

@pytest.fixture(scope="session")
async def browser():
    """
    Launch browser for the test session.
    Set headless=False to see browser during test execution.
    Set headless=True for CI/CD environments.
    """
    # Check if we should run in headed mode (show browser)
    # Set HEADLESS=false environment variable to see browser
    headless = os.getenv("HEADLESS", "true").lower() == "true"
    
    playwright = await async_playwright().start()
    
    browser = await playwright.chromium.launch(
        headless=headless,
        args=[
            "--window-size=1280,720",
            "--disable-dev-shm-usage",
            "--ipc=host",
        ],
    )
    
    yield browser
    
    await browser.close()
    await playwright.stop()

