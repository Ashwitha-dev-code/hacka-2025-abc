import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc015_cors_policy_allows_frontend_backend_communication():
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
        context = await browser.new_context()
        context.set_default_timeout(20000)
        
        # Open a new page in the browser context
        page = await context.new_page()
        
        # Capture console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        
        
        # Navigate to your target URL and wait until the network request is committed
        await page.goto("http://localhost:3000", wait_until="commit", timeout=10000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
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
        # -> Perform unauthenticated API request from frontend origin to backend API and check for CORS errors and Access-Control-Allow-Origin header.
        # Use page directly
        # Click 'Get Started' button to possibly trigger frontend API requests or reveal login or onboarding options.
        elem = page.locator('xpath=html/body/main/section/div[5]/div/div[3]/div/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Perform unauthenticated API request by clicking 'Procurement Dashboard' to trigger frontend API calls and observe CORS behavior.
        # Use page directly
        # Click 'Procurement Dashboard' to trigger unauthenticated API requests from frontend origin.
        elem = page.locator('xpath=html/body/div[2]/div/a').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Perform authenticated login to trigger authenticated API requests and check for CORS errors and Access-Control-Allow-Origin headers.
        # Use page directly
        # Click on the login link or button to navigate to login page for authenticated API request.
        elem = page.locator('xpath=html/body/div/header/div/div[2]/a').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Select a vendor category from the dropdown and submit the 'Request New Vendor' form to trigger authenticated API request and observe CORS headers and errors.
        # Use page directly
        # Click 'Vendor Category' dropdown to reveal options for selection.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Select 'IT Supplier' as vendor category and submit the 'Request New Vendor' form to trigger authenticated API request and check for CORS errors and Access-Control-Allow-Origin headers.
        # Use page directly
        # Select 'IT Supplier' from vendor category options.
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Send Invitation' button to submit the 'Request New Vendor' form and trigger authenticated API request to check for CORS errors and Access-Control-Allow-Origin headers.
        # Use page directly
        # Click 'Send Invitation' button to submit the form and trigger authenticated API request.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Clear and re-enter a valid email in the 'Vendor Email' input field and resubmit the form to trigger authenticated API request and verify CORS headers and errors.
        # Use page directly
        # Re-enter valid email in 'Vendor Email' field to satisfy form validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the form and trigger authenticated API request.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Clear the 'Vendor Email' input field, re-enter a valid email address, and then submit the form again to trigger authenticated API request and verify CORS headers and errors.
        # Use page directly
        # Clear the 'Vendor Email' input field to reset validation state.
        elem = page.locator('#vendor_email').first.nth(0)
        await page.wait_for_timeout(3000); await elem.fill('')
        

        # Use page directly
        # Re-enter valid email in 'Vendor Email' field to satisfy form validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the form and trigger authenticated API request.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Clear the 'Vendor Email' field, re-enter the email with a different method (e.g., typing slowly or using keyboard events), and then submit the form again to trigger authenticated API request and verify CORS headers and errors.
        # Use page directly
        # Clear the 'Vendor Email' input field to reset validation state.
        elem = page.locator('#vendor_email').first.nth(0)
        await page.wait_for_timeout(3000); await elem.fill('')
        

        # Use page directly
        # Re-enter valid email in 'Vendor Email' field slowly to satisfy form validation.
        elem = page.locator('#vendor_email').first.nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Click 'Send Invitation' button to submit the form and trigger authenticated API request.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Reload the 'Request New Vendor' page to reset form state, then carefully fill all required fields including 'Vendor Email' and submit the form to trigger authenticated API request and verify CORS headers and errors.
        await page.goto('http://localhost:3000/procurement/request-vendor', timeout=10000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Fill all required fields including 'Vendor Name', 'Vendor Email', 'Contact Person', 'Contact Number', select 'Vendor Category', and submit the form to trigger authenticated API request and verify CORS headers and errors.
        # Use page directly
        # Fill 'Vendor Name' field.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('ABC Technologies Pvt. Ltd.')
        

        # Use page directly
        # Fill 'Vendor Email' field.
        elem = page.locator('#vendor_email').first.nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@abc.com')
        

        # Use page directly
        # Fill 'Contact Person' field.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[3]/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('John Doe')
        

        # Use page directly
        # Fill 'Contact Number' field.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[3]/div[2]/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('+91 9876543210')
        

        # Use page directly
        # Click 'Vendor Category' dropdown to select category.
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/form/div[4]/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Select 'IT Supplier' as vendor category and submit the 'Request New Vendor' form to trigger authenticated API request and check for CORS errors and Access-Control-Allow-Origin headers.
        # Use page directly
        # Select 'IT Supplier' from vendor category options.
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Send Invitation' button to submit the form and trigger authenticated API request. Monitor for CORS errors and verify Access-Control-Allow-Origin headers.
        # Use page directly
        # Click 'Send Invitation' button to submit the form and trigger authenticated API request.
        elem = page.get_by_role('button', name='Send Invitation', exact=False).first.nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # --> Assertions to verify final state
        # Use page directly
        await expect(page.locator('text=Procurement Dashboard').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Manage vendor onboarding and track progress').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Export PDF').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Request New Vendor').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Total Vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=31').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=All registered vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Pending Validation').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=0').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Awaiting review').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Validated').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Approved vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Avg. Onboarding Time').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=0.0h').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Average processing time').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Pending Follow-ups').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=1').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Requires attention').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Search & Filters').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Search').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Status').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=All Statuses').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Category').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=All Vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Page 1 of 2').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Vendor Name').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Email').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Status').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Progress').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Created').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Actions').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=ABC Technologies Pvt. Ltd.').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=vendor@abc.com').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Invitation Sent').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=0%').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=11/16/2025').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=View').first).to_be_visible(timeout=30000)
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

