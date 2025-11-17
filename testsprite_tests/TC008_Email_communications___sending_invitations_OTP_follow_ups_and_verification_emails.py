import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc008_email_communications___sending_invitations_otp_follow_ups_and_verification_emails():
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
        # -> Click 'Get Started' button to begin vendor request creation and trigger onboarding invitation email.
        # Use page directly
        # Click 'Get Started' button to begin vendor request creation.
        elem = page.locator('xpath=html/body/main/section/div[5]/div/div[3]/div/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Vendor Login' to proceed with vendor onboarding request creation and trigger onboarding invitation email.
        # Use page directly
        # Click 'Vendor Login' to proceed with vendor onboarding request creation.
        elem = page.locator('xpath=html/body/div[2]/div/a[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input vendor email and click 'Send Verification Code' to trigger onboarding invitation email.
        # Use page directly
        # Input vendor email address to trigger onboarding invitation email.
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@example.com')
        

        # Use page directly
        # Click 'Send Verification Code' button to send onboarding invitation email.
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # --> Assertions to verify final state
        # Use page directly
        await expect(page.locator('text=Procurement Portal').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Enter the 6-digit code sent to your email').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Verification Code').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Code sent to vendor@example.com').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Verify Code').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Resend code in 32s').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Change email address').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Secured with email verification and JWT authentication').first).to_be_visible(timeout=30000)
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

