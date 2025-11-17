import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc004_password_based_vendor_login_and_password_setting():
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
        # -> Find and navigate to the authentication or password setting interface to set vendor password via /api/auth/set-password.
        # Use page directly
        # Click 'Get Started' button to explore options for authentication or password setting
        elem = page.locator('xpath=html/body/main/section/div[5]/div/div[3]/div/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click on 'Vendor Login' to navigate to the login and password setting interface.
        # Use page directly
        # Click 'Vendor Login' from the dropdown menu
        elem = page.locator('xpath=html/body/div[2]/div/a[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Set vendor password via /api/auth/set-password with a valid password using the provided credentials.
        await page.goto('http://localhost:3000/api/auth/set-password', timeout=10000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Click 'Login with Password' button to proceed with password login flow.
        # Use page directly
        # Click 'Login with Password' button to switch to password login mode
        elem = page.locator('xpath=html/body/div/div/div/div[2]/div/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input email and password, then click login to verify successful login and JWT token issuance.
        # Use page directly
        # Input email address for login
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@example.com')
        

        # Use page directly
        # Input valid password for login
        elem = page.locator('xpath=html/body/div/div/div/form/div[2]/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('123455')
        

        # Use page directly
        # Click login button to submit login form
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Perform a POST request to /api/auth/set-password with valid password to confirm password set success, then retry login with valid and invalid passwords to verify authentication behavior.
        await page.goto('http://localhost:3000/api/auth/set-password', timeout=10000)
        
        # Wait for page to be fully ready
        await PageHelpers.wait_for_page_ready(page)
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        await asyncio.sleep(3)
        

        # -> Click 'Login with Password' button to switch to password login mode and test login with valid password.
        # Use page directly
        # Click 'Login with Password' button to switch to password login mode
        elem = page.locator('xpath=html/body/div/div/div/div[2]/div/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input email and valid password, then click login to verify successful login and JWT token issuance.
        # Use page directly
        # Input email address for login
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@example.com')
        

        # Use page directly
        # Input valid password for login
        elem = page.locator('xpath=html/body/div/div/div/form/div[2]/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('123455')
        

        # Use page directly
        # Click login button to submit login form
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Click 'Login with Password' button to switch to password login mode and attempt login with valid password.
        # Use page directly
        # Click 'Login with Password' button to switch to password login mode
        elem = page.locator('xpath=html/body/div/div/div/div[2]/div/button[2]').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # -> Input email and valid password, then click login to verify successful login and JWT token issuance.
        # Use page directly
        # Input email address for login
        elem = page.locator('xpath=html/body/div/div/div/form/div/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('vendor@example.com')
        

        # Use page directly
        # Input valid password for login
        elem = page.locator('xpath=html/body/div/div/div/form/div[2]/input').nth(0)
        await page.wait_for_timeout(3000); await elem.fill('123455')
        

        # Use page directly
        # Click login button to submit login form
        elem = page.locator('xpath=html/body/div/div/div/form/button').nth(0)
        await page.wait_for_timeout(3000); await elem.click(timeout=5000)
        

        # --> Assertions to verify final state
        # Use page directly
        try:
            await expect(page.locator('text=Authentication Successful! JWT tokens issued.').first).to_be_visible(timeout=1000)
        except AssertionError:
            raise AssertionError("Test case failed: Setting a password and logging in with email and password did not return success with JWT tokens as expected.")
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

