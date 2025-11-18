"""
Test helper utilities for Playwright tests
Provides robust selectors and common test utilities with error capture
"""
from playwright.async_api import Page, Locator
import asyncio


class PageHelpers:
    """Helper class for common page interactions"""
    
    @staticmethod
    async def wait_for_page_ready(page: Page, timeout: int = 30000):
        """Wait for page to be fully loaded and ready"""
        try:
            await page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception:
            # Fallback to domcontentloaded if networkidle times out
            await page.wait_for_load_state("domcontentloaded", timeout=5000)
        
        # Wait for React to hydrate
        try:
            await page.wait_for_function(
                "document.readyState === 'complete'",
                timeout=5000
            )
        except Exception:
            pass  # Continue even if this times out
    
    @staticmethod
    async def capture_console_errors(page: Page):
        """Capture console errors and warnings"""
        errors = []
        warnings = []
        
        def handle_console(msg):
            if msg.type == "error":
                errors.append(msg.text)
            elif msg.type == "warning":
                warnings.append(msg.text)
        
        page.on("console", handle_console)
        return errors, warnings
    
    @staticmethod
    async def check_page_errors(page: Page):
        """Check for JavaScript errors on the page"""
        errors = []
        try:
            # Check for unhandled promise rejections
            await page.evaluate("""
                () => {
                    window.__playwright_errors__ = [];
                    window.addEventListener('error', (e) => {
                        window.__playwright_errors__.push(e.message);
                    });
                    window.addEventListener('unhandledrejection', (e) => {
                        window.__playwright_errors__.push(e.reason?.toString() || 'Unhandled rejection');
                    });
                }
            """)
            
            # Wait a bit for errors to accumulate
            await asyncio.sleep(1)
            
            errors = await page.evaluate("() => window.__playwright_errors__ || []")
        except Exception:
            pass
        
        return errors
    
    @staticmethod
    def get_get_started_button(page: Page) -> Locator:
        """Get the 'Get Started' button using text content"""
        # Try multiple strategies
        selectors = [
            page.get_by_role("link", name="Get Started", exact=False),
            page.get_by_text("Get Started", exact=False),
            page.locator('a:has-text("Get Started")'),
            page.locator('button:has-text("Get Started")'),
        ]
        return selectors[0]  # Return first, will try others in safe_click
    
    @staticmethod
    def get_try_chatbot_button(page: Page) -> Locator:
        """Get the 'Try Chatbot' button using text content"""
        return page.get_by_role("link", name="Try Chatbot", exact=False).first
    
    @staticmethod
    def get_request_new_vendor_button(page: Page) -> Locator:
        """Get the 'Request New Vendor' button"""
        # Try multiple strategies
        selectors = [
            page.get_by_role("link", name="Request New Vendor", exact=False),
            page.get_by_text("Request New Vendor", exact=False),
            page.locator('a:has-text("Request New Vendor")'),
        ]
        return selectors[0]
    
    @staticmethod
    async def safe_click(locator: Locator, timeout: int = 10000, page: Page = None):
        """Safely click an element with proper waiting"""
        try:
            await locator.wait_for(state="visible", timeout=timeout)
            await locator.scroll_into_view_if_needed()
            await locator.click(timeout=timeout)
        except Exception as e:
            # If first selector fails, try alternatives
            if page:
                # Try text-based selector
                text = await locator.text_content() if await locator.count() > 0 else None
                if text:
                    alt_locator = page.get_by_text(text, exact=False).first
                    try:
                        await alt_locator.wait_for(state="visible", timeout=5000)
                        await alt_locator.scroll_into_view_if_needed()
                        await alt_locator.click(timeout=5000)
                        return
                    except:
                        pass
            raise e
    
    @staticmethod
    async def safe_fill(locator: Locator, value: str, timeout: int = 10000):
        """Safely fill an input field"""
        await locator.wait_for(state="visible", timeout=timeout)
        await locator.scroll_into_view_if_needed()
        await locator.clear()
        await locator.fill(value)
    
    @staticmethod
    async def wait_for_navigation(page: Page, timeout: int = 15000):
        """Wait for navigation to complete"""
        try:
            await page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception:
            try:
                await page.wait_for_load_state("domcontentloaded", timeout=5000)
            except Exception:
                # If navigation already happened, just wait a bit
                await asyncio.sleep(1)
    
    @staticmethod
    async def wait_for_toast(page: Page, timeout: int = 10000):
        """Wait for toast notification to appear"""
        try:
            # Wait for toast container
            await page.wait_for_selector('[role="status"], [data-sonner-toast], .toast', timeout=timeout)
            # Wait a bit for toast to be visible
            await asyncio.sleep(500)
        except Exception:
            # Toast might not appear, continue anyway
            pass
    
    @staticmethod
    async def wait_for_success_indicator(page: Page, timeout: int = 15000):
        """Wait for success indicator (toast, message, or redirect)"""
        try:
            # Check for toast notification
            await PageHelpers.wait_for_toast(page, timeout=5000)
            
            # Check for success text
            success_texts = [
                "success",
                "invitation sent",
                "vendor created",
                "vendor request created",
            ]
            
            for text in success_texts:
                try:
                    locator = page.get_by_text(text, exact=False).first
                    if await locator.count() > 0:
                        return True
                except:
                    continue
            
            # Check if redirected to dashboard (success)
            current_url = page.url
            if "dashboard" in current_url:
                return True
            
            return False
        except Exception:
            return False
    
    @staticmethod
    async def select_dropdown_option(page: Page, trigger_selector: str, option_text: str, timeout: int = 10000):
        """Select an option from a dropdown/select component"""
        try:
            # Find and click the trigger (combobox or select button)
            trigger = page.locator(trigger_selector).first
            await trigger.wait_for(state="visible", timeout=timeout)
            await trigger.scroll_into_view_if_needed()
            await trigger.click(timeout=5000)
            
            # Wait for dropdown to open
            await asyncio.sleep(500)
            
            # Find and click the option
            # Try multiple strategies for finding the option
            option_selectors = [
                page.locator(f'[role="option"]:has-text("{option_text}")').first,
                page.get_by_text(option_text, exact=False).first,
                page.locator(f'text="{option_text}"').first,
            ]
            
            for option in option_selectors:
                try:
                    if await option.count() > 0:
                        await option.wait_for(state="visible", timeout=5000)
                        await option.scroll_into_view_if_needed()
                        await option.click(timeout=5000)
                        # Wait for selection to complete
                        await asyncio.sleep(300)
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            print(f"Dropdown selection failed: {e}")
            return False
    
    @staticmethod
    async def fill_form_field(page: Page, field_name: str, value: str, field_type: str = "input", timeout: int = 10000):
        """Fill a form field by label name or placeholder"""
        try:
            # Try multiple strategies to find the field
            selectors = [
                page.get_by_label(field_name, exact=False),
                page.get_by_placeholder(field_name, exact=False),
                page.locator(f'input[name="{field_name}"]'),
                page.locator(f'textarea[name="{field_name}"]'),
                page.locator(f'[name="{field_name}"]'),
            ]
            
            for selector in selectors:
                try:
                    if await selector.count() > 0:
                        await selector.first.wait_for(state="visible", timeout=timeout)
                        await selector.first.scroll_into_view_if_needed()
                        await selector.first.fill(value)
                        return True
                except:
                    continue
            
            return False
        except Exception as e:
            print(f"Form field fill failed: {e}")
            return False
    
    @staticmethod
    async def upload_file(page: Page, file_input_selector: str, file_path: str, timeout: int = 10000):
        """Upload a file to a file input"""
        try:
            file_input = page.locator(file_input_selector).first
            await file_input.wait_for(state="visible", timeout=timeout)
            await file_input.set_input_files(file_path)
            await asyncio.sleep(500)  # Wait for upload to process
            return True
        except Exception as e:
            print(f"File upload failed: {e}")
            return False
    
    @staticmethod
    async def send_chatbot_message(page: Page, message: str, timeout: int = 10000):
        """Send a message in the chatbot interface"""
        try:
            # Find chat input
            chat_input = page.locator('textarea[placeholder*="message"], input[placeholder*="message"], [role="textbox"]').first
            await chat_input.wait_for(state="visible", timeout=timeout)
            await chat_input.fill(message)
            
            # Find and click send button
            send_button = page.locator('button[type="submit"], button:has-text("Send"), button[aria-label*="send"]').first
            await send_button.click(timeout=5000)
            
            # Wait for response
            await asyncio.sleep(2000)
            return True
        except Exception as e:
            print(f"Chatbot message send failed: {e}")
            return False
    
    @staticmethod
    async def navigate_to_step(page: Page, step_number: int, timeout: int = 10000):
        """Navigate to a specific step in multi-step form"""
        try:
            # Find step indicator or navigation button
            step_button = page.locator(f'button:has-text("Step {step_number}"), [data-step="{step_number}"]').first
            if await step_button.count() > 0:
                await step_button.click(timeout=timeout)
                await asyncio.sleep(1000)
                return True
            
            # Try using Next/Previous buttons
            if step_number > 1:
                for _ in range(step_number - 1):
                    next_button = page.locator('button:has-text("Next"), button[aria-label*="next"]').first
                    if await next_button.count() > 0:
                        await next_button.click(timeout=5000)
                        await asyncio.sleep(1000)
            
            return True
        except Exception as e:
            print(f"Step navigation failed: {e}")
            return False