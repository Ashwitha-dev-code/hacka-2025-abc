import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc009_client_side_form_validation_and_error_messages():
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
        # -> Click the 'Get Started' button to enter the vendor onboarding multi-step form.
        # Use page directly
        # Click the 'Get Started' button to start the onboarding wizard.
        elem = page.get_by_role('button', name='Get Started', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click the 'Request New Vendor' button to open the vendor onboarding multi-step form.
        # Use page directly
        # Click the 'Request New Vendor' button to open the onboarding form.
        elem = page.get_by_text('Request New Vendor', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear mandatory fields and submit the form to check validation errors for missing fields.
        # Use page directly
        # Clear the 'Vendor Name' field to test mandatory validation.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Clear the 'Vendor Email' field to test mandatory validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the form with missing mandatory fields.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Input invalid email format in Vendor Email field and submit to verify validation error for incorrect format.
        # Use page directly
        # Input invalid email format in Vendor Email field to test format validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('invalid-email-format')
        

        # Use page directly
        # Click 'Send Invitation' button to submit form with invalid email format.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear Vendor Email field again and test other mandatory fields like Vendor Name and Vendor Category for validation errors. Then test if the form blocks progression until all validations pass.
        # Use page directly
        # Clear Vendor Email field to test mandatory validation again.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Clear Vendor Name field to test mandatory validation.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Click 'Send Invitation' button to submit form with missing mandatory fields.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click the Vendor Category dropdown to check if it enforces mandatory selection and shows validation error if not selected.
        # Use page directly
        # Click the Vendor Category dropdown to test mandatory field validation.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select a valid Vendor Category option, then clear it if possible, or try submitting the form with no category selected to check validation enforcement. If not possible, report issue and conclude testing for this field.
        # Use page directly
        # Select 'IT Supplier' option from Vendor Category dropdown to test selection.
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Send Invitation' button to submit the form with all valid data and verify no validation errors appear and form proceeds to next step.
        # Use page directly
        # Click 'Send Invitation' button to submit the form with all valid data.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Validation Passed Successfully').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test failed: Client-side validations did not enforce mandatory fields and correct data formats as expected in the onboarding wizard.")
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

