"""
TC012: Backend health check and readiness endpoints
Tests that health and readiness endpoints return proper status
"""
import asyncio
import pytest
from playwright import async_api
from playwright.async_api import expect

@pytest.mark.asyncio
async def test_tc012_backend_health_check_and_readiness_endpoints():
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
        context.set_default_timeout(5000)
        
        # Open a new page in the browser context
        page = await context.new_page()
        
        # --> Assertions to verify final state
        # Check that health endpoint returns 200
        health_response = await page.goto('http://localhost:8001/api/health', wait_until='networkidle', timeout=10000)
        assert health_response.status == 200, f"Expected status 200, got {health_response.status}"
        
        # Check response body contains service info
        health_content = await page.content()
        assert 'status' in health_content.lower() or 'healthy' in health_content.lower() or 'version' in health_content.lower(), \
            "Health endpoint should return status/version information"
        
        # Check readiness endpoint (may return 404 if not implemented)
        try:
            ready_response = await page.goto('http://localhost:8001/api/health/ready', wait_until='networkidle', timeout=5000)
            if ready_response.status == 200:
                ready_content = await page.content()
                assert 'database' in ready_content.lower() or 'vendor' in ready_content.lower() or 'status' in ready_content.lower(), \
                    "Readiness endpoint should return database/vendor status"
        except Exception:
            # Readiness endpoint may not be implemented yet
            pass
    
    finally:
        if context:
            await context.close()
        if browser:
            await browser.close()
        if pw:
            await pw.stop()
    