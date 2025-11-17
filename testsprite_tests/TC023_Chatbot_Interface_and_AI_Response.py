import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc023_chatbot_interface_and_ai_response():
    pw = None
    browser = None
    context = None
    
    try:
        # Start a Playwright session in asynchronous mode
        pw = await async_api.async_playwright().start()
        
        # Launch a Chromium browser in headless mode with custom arguments
        browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--window-size=1280,720",         # Set the browser window size
                "--disable-dev-shm-usage",        # Avoid using /dev/shm which can cause issues in containers
                "--ipc=host",                     # Use host-level IPC for better stability
                "--single-process"                # Run the browser in a single process mode
            ],
        )
        
        # Create a new browser context (like an incognito window)
        # Enable video recording - videos saved to test-results/videos/
        from pathlib import Path
        video_dir = Path(__file__).parent / "test-results" / "videos"
        video_dir.mkdir(parents=True, exist_ok=True)
        
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=str(video_dir),
            record_video_size={"width": 1280, "height": 720},
        )
        context.set_default_timeout(20000)
        
        # Open a new page in the browser context
        page = await context.new_page()
        
        # Capture console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        
        
        # Navigate to your target URL and wait until the network request is committed
        await page.goto("http://localhost:3000", wait_until="load", timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
                # Verify page loaded successfully
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        
        # Wait for page to be fully loaded
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except async_api.Error:
            # Fallback to DOMContentLoaded if networkidle times out
            await page.wait_for_load_state("domcontentloaded", timeout=5000)
        
        # Wait for the main page to reach DOMContentLoaded state (optional for stability)
        try:
            await page.wait_for_load_state("domcontentloaded", timeout=3000)
        except async_api.Error:
            pass
        
        # Iterate through all iframes and wait for them to load as well
        for frame in page.frames:
            try:
                await frame.wait_for_load_state("domcontentloaded", timeout=3000)
            except async_api.Error:
                pass
        
        # Interact with the page elements to simulate user flow
        # -> Click on 'Try Chatbot' button to open chatbot interface.
        # Use page directly
        # Click on 'Try Chatbot' button to open chatbot interface
        elem = page.locator('xpath=html/body/main/section/div[2]/div/div[3]/a[2]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Input a test message to the chatbot input box and send it.
        # Use page directly
        # Input a test message to the chatbot input box
        elem = page.locator('xpath=html/body/div/div[2]/div/div[2]/form/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('What is the status of vendor onboarding for vendor ABC?')
        

        # -> Click the send button to submit the message to the chatbot and wait for the AI response.
        # Use page directly
        # Click send button to submit the message to chatbot
        elem = page.locator('xpath=html/body/div/div[2]/div/div[2]/form/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Chatbot response: The vendor onboarding is complete and all systems are operational.').first).to_be_visible(timeout=30000)
        except AssertionError:
            raise AssertionError('Test case failed: The AI-powered chatbot did not provide a relevant, context-aware response to the vendor query as expected in the test plan.')
        await asyncio.sleep(5)
    
    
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

