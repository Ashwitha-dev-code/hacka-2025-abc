import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect

@pytest.mark.asyncio
async def test_tc001_vendor_request_creation_by_procurement_team():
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
        # Verify page loaded successfully
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await page.wait_for_load_state("networkidle", timeout=15000)
        

        
        # Verify page loaded successfully
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        
        # Wait for the main page to be fully loaded
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except async_api.Error:
            # If networkidle times out, at least wait for DOMContentLoaded
            await page.wait_for_load_state("domcontentloaded", timeout=5000)
        
        # Interact with the page elements to simulate user flow
        # -> Click 'Get Started' button to begin vendor onboarding process.
        # Ensure we have a valid page
        if not context.pages:
            raise Exception("No pages available in context")
        frame = context.pages[-1]
        if frame.is_closed():
            raise Exception("Page is closed")
        # Click 'Get Started' button to start vendor onboarding process
        elem = frame.locator('xpath=html/body/main/section/div[2]/div/div[3]/a/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Request New Vendor' button to open the vendor request creation form.
        frame = context.pages[-1]
        # Click 'Request New Vendor' button to open vendor request creation form
        elem = frame.locator('xpath=html/body/div/header/div/div[2]/a/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select a vendor category from the dropdown and optionally fill remarks, then submit the vendor request.
        frame = context.pages[-1]
        # Click vendor category dropdown to select a category
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Select 'IT Supplier' as the vendor category and then click 'Send Invitation' to submit the vendor request.
        frame = context.pages[-1]
        # Select 'IT Supplier' from vendor category dropdown
        elem = frame.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click 'Send Invitation' button to submit the vendor request and trigger the onboarding invitation email.
        frame = context.pages[-1]
        # Click 'Send Invitation' button to submit the vendor request
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[6]/button[2]').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter the vendor_email field with a valid email address, then retry submitting the form.
        frame = context.pages[-1]
        # Clear the vendor_email field to reset validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        frame = context.pages[-1]
        # Re-enter valid vendor_email to fix validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        frame = context.pages[-1]
        # Click 'Send Invitation' button to submit the vendor request after fixing email field
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[6]/button[2]').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear and re-enter the vendor_email field again carefully, then retry submitting the form.
        frame = context.pages[-1]
        # Clear the vendor_email field to reset validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        frame = context.pages[-1]
        # Re-enter valid vendor_email to fix validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor@abc.com')
        

        frame = context.pages[-1]
        # Click 'Send Invitation' button to submit the vendor request after fixing email field
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[6]/button[2]').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear the vendor_email field, re-enter a different valid email 'vendor.test@abc.com', and try submitting the form again.
        frame = context.pages[-1]
        # Clear the vendor_email field to reset validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        frame = context.pages[-1]
        # Re-enter a different valid vendor_email to fix validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor.test@abc.com')
        

        frame = context.pages[-1]
        # Click 'Send Invitation' button to submit the vendor request after fixing email field
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[6]/button[2]').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try clearing and re-entering the vendor_email field with minimal required fields only (vendor_name and vendor_email) filled, then submit the form again to isolate the issue.
        frame = context.pages[-1]
        # Clear contact_person field to test minimal required fields
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[3]/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        frame = context.pages[-1]
        # Clear contact_number field to test minimal required fields
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[3]/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        frame = context.pages[-1]
        # Clear remarks field to test minimal required fields
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[5]/textarea').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        frame = context.pages[-1]
        # Clear vendor_email field to reset validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('')
        

        frame = context.pages[-1]
        # Re-enter valid vendor_email to fix validation error
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[2]/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('vendor.test@abc.com')
        

        frame = context.pages[-1]
        # Click 'Send Invitation' button to submit the vendor request with minimal required fields
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[6]/button[2]').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Try to submit the vendor request by clicking 'Send Invitation' button without changing any fields to check if the validation error persists or changes.
        frame = context.pages[-1]
        # Click 'Send Invitation' button to attempt submission without changing fields
        elem = frame.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[6]/button[2]').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # --> Assertions to verify final state
        frame = context.pages[-1]
        try:
            await expect(frame.locator('text=Vendor Onboarding Successful').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test failed: Procurement team could not successfully create a new vendor onboarding request and trigger the invitation email with a secure token as per the test plan.")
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

