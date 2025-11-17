"""
Fixed version of TC001 test with robust selectors and error handling
This demonstrates the correct way to write tests with current page structure
"""
import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect
from test_helpers import PageHelpers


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
                "--window-size=1280,720",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ],
        )
        
        # Create a new browser context
        from pathlib import Path
        video_dir = Path(__file__).parent / "test-results" / "videos"
        video_dir.mkdir(parents=True, exist_ok=True)
        
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=str(video_dir),
            record_video_size={"width": 1280, "height": 720},
            ignore_https_errors=True,
        )
        context.set_default_timeout(20000)  # Increased timeout
        
        # Open a new page
        page = await context.new_page()
        
        # Capture console errors
        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        
        # Navigate to landing page
        print("Navigating to landing page...")
        await page.goto("http://localhost:3000", wait_until="domcontentloaded", timeout=30000)
        
        # Wait for page to be fully ready
        print("Waiting for page to be ready...")
        await PageHelpers.wait_for_page_ready(page)
        
        # Check for JavaScript errors
        js_errors = await PageHelpers.check_page_errors(page)
        if js_errors:
            print(f"⚠️ JavaScript errors detected: {js_errors}")
        
        # Verify page is not closed
        if page.is_closed():
            raise Exception("Page closed unexpectedly after navigation")
        
        # Take screenshot for debugging
        await page.screenshot(path="test-results/screenshots/01-landing-page.png", full_page=True)
        
        # Click 'Get Started' button (it's a dropdown menu)
        print("Looking for 'Get Started' button...")
        try:
            # Find the "Get Started" button (DropdownMenuTrigger)
            get_started_button = page.get_by_role("button", name="Get Started", exact=False).first
            if await get_started_button.count() == 0:
                get_started_button = page.locator('button:has-text("Get Started")').first
            
            if await get_started_button.count() > 0:
                await get_started_button.wait_for(state="visible", timeout=15000)
                await get_started_button.scroll_into_view_if_needed()
                await get_started_button.click(timeout=10000)
                
                # Wait for dropdown to open
                await asyncio.sleep(500)
                
                # Click "Procurement Dashboard" option in the dropdown
                print("Clicking 'Procurement Dashboard' in dropdown...")
                dashboard_option = page.get_by_text("Procurement Dashboard", exact=False).first
                if await dashboard_option.count() == 0:
                    dashboard_option = page.locator('a[href="/procurement/dashboard"]').first
                
                if await dashboard_option.count() > 0:
                    await dashboard_option.wait_for(state="visible", timeout=5000)
                    await dashboard_option.click(timeout=5000)
                else:
                    raise Exception("Could not find 'Procurement Dashboard' option in dropdown")
            else:
                raise Exception("Could not find 'Get Started' button")
        except Exception as e:
            # Try direct link as fallback
            print(f"Dropdown approach failed: {e}, trying direct link...")
            try:
                dashboard_link = page.locator('a[href="/procurement/dashboard"]').first
                if await dashboard_link.count() > 0:
                    await PageHelpers.safe_click(dashboard_link, timeout=10000, page=page)
                else:
                    await page.screenshot(path="test-results/screenshots/02-get-started-not-found.png", full_page=True)
                    raise Exception(f"Could not find 'Get Started' button or dashboard link. Console errors: {console_errors}")
            except Exception as e2:
                await page.screenshot(path="test-results/screenshots/02-get-started-not-found.png", full_page=True)
                raise Exception(f"Could not navigate to dashboard: {e2}. Console errors: {console_errors}")
        
        # Wait for navigation to dashboard
        print("Waiting for navigation to dashboard...")
        await PageHelpers.wait_for_navigation(page)
        
        # Verify we're on the dashboard page
        await expect(page).to_have_url("http://localhost:3000/procurement/dashboard", timeout=15000)
        await page.screenshot(path="test-results/screenshots/03-dashboard.png", full_page=True)
        
        # Click 'Request New Vendor' button
        print("Looking for 'Request New Vendor' button...")
        request_vendor = PageHelpers.get_request_new_vendor_button(page)
        
        try:
            await PageHelpers.safe_click(request_vendor, timeout=15000, page=page)
        except Exception as e:
            # Try alternative selectors
            print(f"First selector failed: {e}, trying alternatives...")
            alt_selectors = [
                page.get_by_text("Request New Vendor", exact=False),
                page.locator('a:has-text("Request New Vendor")'),
                page.locator('[href*="request-vendor"]'),
            ]
            clicked = False
            for selector in alt_selectors:
                try:
                    if await selector.count() > 0:
                        await PageHelpers.safe_click(selector.first, timeout=10000, page=page)
                        clicked = True
                        break
                except:
                    continue
            
            if not clicked:
                await page.screenshot(path="test-results/screenshots/04-request-vendor-not-found.png", full_page=True)
                raise Exception(f"Could not find 'Request New Vendor' button. Console errors: {console_errors}")
        
        # Wait for navigation to request vendor page
        print("Waiting for navigation to request vendor page...")
        await PageHelpers.wait_for_navigation(page)
        await page.screenshot(path="test-results/screenshots/05-request-vendor-page.png", full_page=True)
        
        # Fill vendor name - use ID selector first (most reliable)
        print("Filling vendor name...")
        vendor_name_input = page.locator('#vendor_name').first
        if await vendor_name_input.count() == 0:
            vendor_name_input = page.locator('input[name="vendor_name"]').first
        if await vendor_name_input.count() == 0:
            vendor_name_input = page.locator('input[placeholder*="vendor name" i]').first
        
        await PageHelpers.safe_fill(vendor_name_input, "Test Vendor Inc", timeout=10000)
        
        # Fill vendor email
        print("Filling vendor email...")
        vendor_email_input = page.locator('#vendor_email').first
        if await vendor_email_input.count() == 0:
            vendor_email_input = page.locator('input[name="vendor_email"]').first
        if await vendor_email_input.count() == 0:
            vendor_email_input = page.locator('input[type="email"]').first
        
        await PageHelpers.safe_fill(vendor_email_input, "vendor.test@abc.com", timeout=10000)
        
        # Fill contact person (optional)
        try:
            contact_person_input = page.locator('#contact_person').first
            if await contact_person_input.count() > 0:
                await PageHelpers.safe_fill(contact_person_input, "John Doe", timeout=5000)
        except:
            pass  # Optional field
        
        # Select vendor category - use Select component
        print("Selecting vendor category...")
        try:
            # Try multiple strategies to find the select trigger
            trigger_selectors = [
                'button[role="combobox"]',
                '[role="combobox"]',
                'button:has-text("Select category")',
                'button:has-text("Select")',
                '#vendor_category + button',
                'select[name="vendor_category"]',
            ]
            
            category_selected = False
            for selector in trigger_selectors:
                try:
                    if await PageHelpers.select_dropdown_option(page, selector, "IT Supplier", timeout=10000):
                        category_selected = True
                        print("✅ Category selected successfully")
                        break
                except Exception as e:
                    print(f"Selector {selector} failed: {e}")
                    continue
            
            if not category_selected:
                print("⚠️ Could not select category. Continuing anyway...")
        except Exception as e:
            print(f"⚠️ Could not select category: {e}. Continuing anyway...")
        
        await page.screenshot(path="test-results/screenshots/06-form-filled.png", full_page=True)
        
        # Click Send Invitation button
        print("Clicking Send Invitation button...")
        send_button = page.get_by_role("button", name="Send Invitation", exact=False).first
        if await send_button.count() == 0:
            send_button = page.get_by_text("Send Invitation", exact=False).first
        
        await PageHelpers.safe_click(send_button, timeout=15000, page=page)
        
        # Wait for form submission and success indicator
        print("Waiting for success indicator...")
        await asyncio.sleep(2000)  # Wait for API call
        
        # Check for success
        success_found = await PageHelpers.wait_for_success_indicator(page, timeout=10000)
        
        if not success_found:
            # Check if we're redirected to dashboard (success)
            current_url = page.url
            if "dashboard" in current_url:
                success_found = True
            else:
                # Check for error messages
                error_elements = page.locator('[role="alert"], .error, [class*="error"]')
                if await error_elements.count() > 0:
                    error_text = await error_elements.first.text_content()
                    print(f"❌ Error found: {error_text}")
                    await page.screenshot(path="test-results/screenshots/07-error.png", full_page=True)
        
        await page.screenshot(path="test-results/screenshots/08-final-state.png", full_page=True)
        
        # Print console errors if any
        if console_errors:
            print(f"⚠️ Console errors during test: {console_errors}")
        
        assert success_found, f"Vendor request creation failed. Console errors: {console_errors}. Current URL: {page.url}"
        
        print("✅ Test passed!")
        await asyncio.sleep(1)
    
    except Exception as e:
        # Take screenshot on failure
        try:
            if 'page' in locals() and not page.is_closed():
                await page.screenshot(path="test-results/screenshots/ERROR.png", full_page=True)
        except:
            pass
        raise e
    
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
