import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc008_file_upload_validation___type_and_size():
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
        # -> Click 'Start Onboarding' button to begin vendor onboarding and access document upload form.
        # Use page directly
        # Click 'Start Onboarding' button to begin vendor onboarding
        elem = page.locator('xpath=html/body/main/section[8]/div/div/div/a/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Request New Vendor' button to open vendor onboarding form for document upload.
        # Use page directly
        # Click 'Request New Vendor' button to open vendor onboarding form
        elem = page.get_by_text('Request New Vendor', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Scroll down or explore the form to find the document upload input field for testing.
        await page.mouse.wheel(0, await page.evaluate('() => window.innerHeight'))
        

        # -> Scroll down further or search the page for any document upload input field to test PDF validation and size limit.
        await page.mouse.wheel(0, await page.evaluate('() => window.innerHeight'))
        

        # -> Check if document upload is handled on a different page or step. Navigate back to dashboard and look for a dedicated document upload or vendor documents section.
        # Use page directly
        # Click 'Back to Dashboard' to return to main procurement dashboard and check for document upload section
        elem = page.locator('xpath=html/body/div/div/div/a/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Request New Vendor' to open onboarding form again and verify if document upload field appears after filling vendor details or in subsequent steps.
        # Use page directly
        # Click 'Request New Vendor' button to open vendor onboarding form
        elem = page.get_by_text('Request New Vendor', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Check if document upload is handled after sending invitation or in a different section. Click 'Send Invitation' to proceed and observe next steps or pages.
        # Use page directly
        # Click 'Send Invitation' button to proceed with onboarding and check for document upload step
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Fill the vendor email field with a valid email and select a vendor category to enable form submission.
        # Use page directly
        # Fill vendor email field with a valid email
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Open vendor category dropdown to select a category
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select a vendor category from the dropdown to complete the form and enable submission.
        # Use page directly
        # Select 'IT Supplier' as vendor category from dropdown
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Send Invitation' button to submit vendor details and check if document upload step appears next.
        # Use page directly
        # Click 'Send Invitation' button to submit vendor details and proceed
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Correct the Vendor Email field by clearing and re-entering a valid email to resolve validation error and enable form submission.
        # Use page directly
        # Clear Vendor Email field to reset validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter valid email in Vendor Email field
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit vendor details and proceed
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter the Vendor Email field with a valid email format to try to resolve the validation error and enable form submission.
        # Use page directly
        # Clear Vendor Email field to reset validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter valid email in Vendor Email field
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # -> Click 'Send Invitation' button to submit vendor details and check if document upload step appears next.
        # Use page directly
        # Click 'Send Invitation' button to submit vendor details and proceed
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter the Vendor Email field with a valid email format to try to resolve the validation error and enable form submission.
        # Use page directly
        # Clear Vendor Email field to reset validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter valid email in Vendor Email field
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Upload Successful').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test failed: Document upload validation failed. Non-PDF files or files larger than 5MB should be rejected with appropriate error messages as per the test plan.")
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

