import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers

@pytest.mark.asyncio
async def test_tc015_procurement_dashboard_vendor_list_and_filtering():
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
        # -> Click 'Get Started' button to proceed to login or dashboard.
        # Use page directly
        # Click 'Get Started' button to proceed to login or dashboard
        elem = page.get_by_role('button', name='Get Started', exact=False).first.nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Apply filter by status and search by vendor name to test filtering and search functionality.
        # Use page directly
        # Input a vendor name in the search box to test search functionality
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/div/div/input').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.fill('NonexistentVendor')
        

        # Use page directly
        # Open status filter dropdown to apply a status filter
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/div/div[2]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click on a status filter option 'Requested' to apply a filter and verify vendor list updates accordingly.
        # Use page directly
        # Click 'Requested' status filter option to apply filter
        elem = page.locator('xpath=html/body/div[3]/div/div/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click the 'Clear filters' button below the vendor list to reset all filters and verify vendor list repopulates with data.
        # Use page directly
        # Click 'Clear filters' button below vendor list to reset all filters
        elem = page.locator('xpath=html/body/div/div/div[3]/div[2]/div/div/table/tbody/tr/td/div/div/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Clear the 'Requested' status filter to 'All' or equivalent to ensure no filters block vendor visibility.
        # Use page directly
        # Click the status filter dropdown to open options
        elem = page.locator('xpath=html/body/div/div/div[2]/div[2]/div/div[2]/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click the 'All Vendors' or equivalent option to clear the status filter and show all vendors.
        # Use page directly
        # Click 'All Vendors' or equivalent option in status filter dropdown to clear filter
        elem = page.locator('xpath=html/body/div[3]/div').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # -> Click the 'Clear filters' button below the vendor list to reset all filters and verify vendor list repopulates with data.
        # Use page directly
        # Click 'Clear filters' button below vendor list to reset all filters
        elem = page.locator('xpath=html/body/div/div/div[3]/div[2]/div/div/table/tbody/tr/td/div/div/button').nth(0)
        await elem.wait_for(state="visible", timeout=8000); await elem.click()
        

        # --> Assertions to verify final state
        # Use page directly
        await expect(page.locator('text=Procurement Dashboard').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Manage vendor onboarding and track progress').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Export PDF').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Request New Vendor').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Total Vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=0').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=All registered vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Pending Validation').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Awaiting review').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Validated').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Approved vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Avg. Onboarding Time').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=0h').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Average processing time').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Pending Follow-ups').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Requires attention').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Search & Filters').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Search').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Status').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Waiting For Validation').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Category').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=All Vendors').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Page 1 of 1').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Vendor Name').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Email').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Status').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Progress').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Created').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=Actions').first).to_be_visible(timeout=30000)
        await expect(page.locator('text=No vendors found  Create your first vendor request to get started! Request New Vendor').first).to_be_visible(timeout=30000)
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

