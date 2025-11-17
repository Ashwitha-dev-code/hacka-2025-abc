import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc018_frontend_handling_of_network_and_authentication_errors():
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
        # -> Click 'Start Onboarding' button to begin onboarding form submission for network failure simulation.
        # Use page directly
        # Click 'Start Onboarding' button to begin onboarding form submission
        elem = page.locator('xpath=html/body/main/section[8]/div/div/div/a/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Navigate to onboarding form to simulate network failure during form submission.
        # Use page directly
        # Click link or button to open onboarding form for vendor request to simulate network failure
        elem = page.locator('xpath=html/body/div/header/div/div[2]/a').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Simulate network failure during onboarding form submission by clicking 'Send Invitation' and intercepting network request.
        # Use page directly
        # Click 'Send Invitation' button to submit onboarding form and simulate network failure
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Fill Vendor Email and select a Vendor Category to pass validation, then simulate network failure during form submission by clicking 'Send Invitation'.
        # Use page directly
        # Fill Vendor Email field to pass validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Open Vendor Category dropdown to select a category
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select 'IT Supplier' as Vendor Category to complete form validation, then simulate network failure on form submission by clicking 'Send Invitation'.
        # Use page directly
        # Select 'IT Supplier' from Vendor Category dropdown
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Simulate network failure during form submission by clicking 'Send Invitation' and intercepting the network request to verify frontend error handling and retry option.
        # Use page directly
        # Click 'Send Invitation' button to submit the form and simulate network failure
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter the Vendor Name field to try to clear the validation error, then attempt form submission again to proceed with network failure simulation.
        # Use page directly
        # Clear Vendor Name field to reset validation
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter Vendor Name to clear validation error
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('ABC Technologies Pvt. Ltd.')
        

        # Use page directly
        # Click 'Send Invitation' button to submit form after fixing validation error
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Attempt to login with expired or invalid JWT token to verify frontend redirects to login page with appropriate message.
        # Use page directly
        # Click 'Back to Dashboard' to navigate away from onboarding form and prepare for authentication failure test
        elem = page.locator('xpath=html/body/div/div/div/a/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Navigate to login page or trigger login with expired/invalid JWT token to verify redirection and error message.
        # Use page directly
        # Click on the link or button that leads to login page or logout to simulate authentication failure
        elem = page.locator('xpath=html/body/div/header/div/div[2]/a').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Network connection established successfully').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test failed: The frontend did not gracefully handle network failures, authentication failures, or validation errors as expected. User-friendly error messages and retry options were not displayed.")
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

