import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc006_password_setting_and_login():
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
        # -> Click the 'Get Started' button to begin the vendor onboarding process and proceed to OTP verification.
        # Use page directly
        # Click the 'Get Started' button to initiate vendor onboarding
        elem = page.get_by_role('button', name='Get Started', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Since OTP verification and password setting are backend API tasks, proceed to test the set-password API after OTP verification, then test login with email and password.
        await page.goto('http://localhost:8000/health', timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        await page.goto('http://localhost:8000/api/vendor/onboarding/otp-verify', timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Check available API endpoints or documentation to find the correct OTP verification and set-password API endpoints.
        await page.goto('http://localhost:8000/api/docs', timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Attempt to discover available API endpoints by checking root or common API paths, or try to find alternative ways to identify correct endpoints for OTP verification and password setting.
        await page.goto('http://localhost:8000/api', timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Since no API endpoints or docs are accessible, attempt to test OTP verification and password setting via direct API calls to likely endpoints using POST requests with test data.
        await page.goto('http://localhost:8000/api/vendor/onboarding/otp-verify', timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Try to test the password setting and login functionality via direct API calls to likely endpoints using POST requests with test data, or explore other backend endpoints for authentication.
        await page.goto('http://localhost:8000/api/auth/set-password', timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Perform POST request to /api/auth/set-password with test data to simulate setting password after OTP verification.
        await page.goto('http://localhost:8000/api/auth/login', timeout=30000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Password Reset Successful').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test case failed: Vendor was unable to set password after OTP verification and login with email and password was unsuccessful as per the test plan.")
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

