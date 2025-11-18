import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc007_multi_step_vendor_onboarding_form_submission():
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
        # -> Click the 'Start Onboarding' button to begin the vendor onboarding process.
        # Use page directly
        # Click the 'Start Onboarding' button to start the vendor onboarding process.
        elem = page.locator('xpath=html/body/main/section[8]/div/div/div/a/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click the 'Request New Vendor' button to start the multi-step vendor onboarding form.
        # Use page directly
        # Click the 'Request New Vendor' button to start vendor onboarding form.
        elem = page.get_by_text('Request New Vendor', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select a vendor category from the dropdown to complete the mandatory fields before sending the invitation.
        # Use page directly
        # Click the 'Vendor Category' dropdown to select a category.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select 'IT Supplier' as the vendor category and then click 'Send Invitation' to submit the business details form with all mandatory fields filled.
        # Use page directly
        # Select 'IT Supplier' from the vendor category dropdown.
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click the 'Send Invitation' button to submit the business details form and verify the submission is accepted with HTTP 200 response.
        # Use page directly
        # Click the 'Send Invitation' button to submit the business details form.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter the 'Vendor Email' field with a valid email address to resolve the validation error, then retry submitting the form.
        # Use page directly
        # Clear the 'Vendor Email' field to reset validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # -> Input a valid email address 'vendor@abc.com' into the 'Vendor Email' field and then retry submitting the business details form.
        # Use page directly
        # Re-enter a valid email address into the 'Vendor Email' field.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # -> Click the 'Send Invitation' button to submit the business details form and verify the submission is accepted with HTTP 200 response.
        # Use page directly
        # Click the 'Send Invitation' button to submit the business details form.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter the 'Vendor Email' field with a valid email address again, then clear and re-enter the 'Vendor Name' field to ensure both fields are properly recognized by the form validation, then retry submitting the form.
        # Use page directly
        # Clear the 'Vendor Email' field to reset validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # -> Clear and re-enter the 'Vendor Name' field with a valid name to ensure it is recognized by the form validation, then re-enter the 'Vendor Email' field with a valid email address again, and retry submitting the form.
        # Use page directly
        # Clear the 'Vendor Name' field to reset validation.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # -> Re-enter a valid vendor name 'ABC Technologies Pvt. Ltd.' into the 'Vendor Name' field, then re-enter a valid email 'vendor@abc.com' into the 'Vendor Email' field, and retry submitting the form.
        # Use page directly
        # Re-enter a valid vendor name into the 'Vendor Name' field.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('ABC Technologies Pvt. Ltd.')
        

        # -> Trigger blur events on 'Vendor Name' and 'Vendor Email' fields by focusing and then blurring them to ensure validation updates, then retry submitting the form.
        # Use page directly
        # Focus the 'Vendor Name' field to trigger validation.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # Use page directly
        # Focus the 'Vendor Email' field to trigger validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # Use page directly
        # Focus the 'Remarks' textarea to blur previous fields and trigger validation update.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[5]/textarea').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # Use page directly
        # Click the 'Send Invitation' button to retry submitting the business details form.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try clearing and re-entering the 'Vendor Email' field again, then clear and re-enter the 'Vendor Name' field again, and retry submitting the form to attempt to bypass the validation issue.
        # Use page directly
        # Clear the 'Vendor Email' field to reset validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # -> Re-enter a valid email address 'vendor@abc.com' into the 'Vendor Email' field and then retry submitting the business details form.
        # Use page directly
        # Re-enter a valid email address into the 'Vendor Email' field.
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Vendor Onboarding Completed Successfully').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test case failed: Multi-step vendor onboarding forms did not accept valid data and PDF document uploads as expected. Submission was not accepted as per the test plan.")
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

