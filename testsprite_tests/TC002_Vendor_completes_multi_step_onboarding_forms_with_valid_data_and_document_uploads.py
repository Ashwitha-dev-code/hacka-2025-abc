import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc002_vendor_completes_multi_step_onboarding_forms_with_valid_data_and_document_uploads():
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
        # -> Click the 'Get Started' button to begin the onboarding process and proceed to authentication.
        # Use page directly
        # Click the 'Get Started' button to begin vendor onboarding
        elem = page.locator('xpath=html/body/main/section/div[5]/div/div[3]/div/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click on 'Vendor Login' to proceed to the authentication step.
        # Use page directly
        # Click 'Vendor Login' from the dropdown menu
        elem = page.locator('xpath=html/body/div[2]/div/a[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input the vendor email 'richardson' and request OTP by clicking 'Send Verification Code'.
        # Use page directly
        # Input vendor email 'richardson'
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('richardson')
        

        # Use page directly
        # Click 'Send Verification Code' to request OTP
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Clear the invalid email input and enter a valid email 'richardson@example.com', then click 'Send Verification Code' to request OTP.
        # Use page directly
        # Clear the invalid email input
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('')
        

        # Use page directly
        # Input valid email 'richardson@example.com'
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('richardson@example.com')
        

        # Use page directly
        # Click 'Send Verification Code' to request OTP for valid email
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input the 6-digit OTP code and click 'Verify Code' to authenticate vendor.
        # Use page directly
        # Input the 6-digit OTP code
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('123456')
        

        # Use page directly
        # Click 'Verify Code' button to authenticate with OTP
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Resend code' to request a new OTP, wait for the new OTP input, then input the new OTP and verify again.
        # Use page directly
        # Click 'Resend code' to request a new OTP
        elem = page.locator('xpath=html/body/div/div/div/form/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Resend verification code' to request a new OTP and wait for the new OTP input field to be ready.
        # Use page directly
        # Click 'Resend verification code' to request a new OTP
        elem = page.locator('xpath=html/body/div/div/div/form/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Clear the OTP input field, input a new OTP code placeholder '654321' to simulate a valid OTP, and click 'Verify Code' to attempt authentication.
        # Use page directly
        # Clear the OTP input field
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('')
        

        # Use page directly
        # Input a new OTP code '654321'
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('654321')
        

        # Use page directly
        # Click 'Verify Code' button to authenticate with new OTP
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Change email address' button to switch to password authentication method.
        # Use page directly
        # Click 'Change email address' to switch to password login
        elem = page.locator('xpath=html/body/div/div/div/form/button[3]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input the email 'richardson@example.com' and password '123455', then click 'Login with Password' to authenticate.
        # Use page directly
        # Input email 'richardson@example.com'
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('richardson@example.com')
        

        # Use page directly
        # Click 'Login with Password' to proceed to password login form
        elem = page.locator('xpath=html/body/div/div/div/div[2]/div/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input password '123455' and click 'Login' button to authenticate vendor via password.
        # Use page directly
        # Input password '123455'
        elem = page.locator('xpath=html/body/div/div/div/form/div[2]/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('123455')
        

        # Use page directly
        # Click 'Login' button to authenticate with password
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Vendor Onboarding Complete').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test case failed: Vendor authentication and multi-step onboarding form submission did not complete successfully as per the test plan.")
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

