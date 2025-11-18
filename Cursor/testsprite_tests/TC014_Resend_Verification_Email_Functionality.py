import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc014_resend_verification_email_functionality():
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
        # -> Click the 'Get Started' button to begin vendor onboarding.
        # Use page directly
        # Click the 'Get Started' button to start the vendor onboarding process
        elem = page.get_by_role('button', name='Get Started', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Request New Vendor' button to start a new vendor submission.
        # Use page directly
        # Click 'Request New Vendor' button to start new vendor submission
        elem = page.get_by_text('Request New Vendor', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select a vendor category from the dropdown to complete the vendor details form.
        # Use page directly
        # Click the 'Vendor Category' dropdown to select a category
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select 'IT Supplier' as the vendor category and then click 'Send Invitation' to submit the vendor onboarding request.
        # Use page directly
        # Select 'IT Supplier' as the vendor category
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Send Invitation' button to submit the vendor onboarding request and proceed to the submission success page.
        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter a valid vendor email address in the Vendor Email input field to fix the validation error, then retry submitting the form by clicking 'Send Invitation'.
        # Use page directly
        # Clear and re-enter the vendor email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear the Vendor Email input field, re-enter the email address carefully, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter the Vendor Email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try clearing the Vendor Email field, re-enter a different valid email address, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter a different valid vendor email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor123@example.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try to clear the Vendor Email field, re-enter the email with a different format or domain, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter a different valid vendor email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('test.vendor@example.org')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try to clear the Vendor Email field, re-enter the email with a different format or domain, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter a different valid vendor email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor.test@domain.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try to clear the Vendor Email field, re-enter the email with a different format or domain, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter the Vendor Email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor.test@domain.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try to clear the Vendor Email field, re-enter the email with a different format or domain, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter the Vendor Email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor.test@domain.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try to clear the Vendor Email field, re-enter the email with a different format or domain, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter the Vendor Email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor.test@domain.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try to clear the Vendor Email field, re-enter the email with a different format or domain, and then click 'Send Invitation' again to attempt form submission.
        # Use page directly
        # Clear the Vendor Email input field to reset validation
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        # Use page directly
        # Re-enter the Vendor Email to fix validation error
        elem = page.locator('#vendor_email').first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor.test@domain.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the vendor onboarding request after fixing email input
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Verification Email Sent Successfully').first).to_be_visible(timeout=30000)
        except AssertionError:
            raise AssertionError("Test case failed: The verification email with submission summary was not sent successfully after clicking 'Resend Verification Email' on the submission success page as required by the test plan.")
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

