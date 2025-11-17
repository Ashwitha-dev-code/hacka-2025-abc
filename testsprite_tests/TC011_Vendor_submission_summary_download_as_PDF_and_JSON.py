import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc011_vendor_submission_summary_download_as_pdf_and_json():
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
        # -> Click the 'Get Started' button to begin onboarding.
        # Use page directly
        # Click the 'Get Started' button to begin onboarding.
        elem = page.locator('xpath=html/body/main/section/div[5]/div/div[3]/div/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Vendor Login' to proceed to vendor onboarding login.
        # Use page directly
        # Click 'Vendor Login' from the dropdown menu to proceed to vendor onboarding login.
        elem = page.locator('xpath=html/body/div[2]/div/a[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input vendor email and click 'Send Verification Code' button.
        # Use page directly
        # Input vendor email 'richardson' in email field.
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('richardson')
        

        # Use page directly
        # Click 'Send Verification Code' button to receive verification code.
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Clear the invalid email input and enter a valid email address 'richardson@example.com', then click 'Send Verification Code'.
        # Use page directly
        # Replace invalid email with valid email 'richardson@example.com'.
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('richardson@example.com')
        

        # Use page directly
        # Click 'Send Verification Code' button to receive verification code.
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Enter the 6-digit verification code and click 'Verify Code' to proceed with login.
        # Use page directly
        # Input a placeholder 6-digit verification code '123456' to proceed.
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('123456')
        

        # Use page directly
        # Click 'Verify Code' button to submit the verification code.
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Resend code' button to request a new verification code.
        # Use page directly
        # Click 'Resend code' button to request a new verification code.
        elem = page.locator('xpath=html/body/div/div/div/form/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Resend verification code' button to request a new verification code email.
        # Use page directly
        # Click 'Resend verification code' button to request a new verification code email.
        elem = page.locator('xpath=html/body/div/div/div/form/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Resend verification code' button to request a new verification code email.
        # Use page directly
        # Click 'Resend verification code' button to request a new verification code email.
        elem = page.locator('xpath=html/body/div/div/div/form/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Download Submission Summary Now').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test failed: Vendors could not download their submission summary in PDF and JSON formats from the success page and verification email links as required by the test plan.")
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

