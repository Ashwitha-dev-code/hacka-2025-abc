# UI Testing Guide

## Quick Start

### Prerequisites
1. **Frontend must be running** on `http://localhost:3000`
   ```bash
   cd Cursor/frontend
   npm run dev
   ```

2. **Backend should be running** on `http://localhost:8000` (for API tests)
   ```bash
   cd Cursor/backend
   python -m uvicorn app.main:app --reload
   ```

### Running Tests

#### Option 1: Run All Tests
```bash
cd testsprite_tests
python run_frontend_tests.py
```

#### Option 2: Run Single Test
```bash
cd testsprite_tests
pytest -v TC001_Vendor_Request_Creation_by_Procurement_Team.py
```

#### Option 3: Run with Helper Script
```bash
cd testsprite_tests
python run_tests_helper.py
# Or run specific test:
python run_tests_helper.py TC001_Vendor_Request_Creation_by_Procurement_Team.py
```

#### Option 4: Run Tests Non-Headless (See Browser)
```bash
cd testsprite_tests
set HEADLESS=false
python run_frontend_tests.py
```

## Current Issues and Fixes

### Issue: Tests Failing with "TargetClosedError"

**Root Cause:**
- Tests use brittle XPath selectors that don't match current page structure
- Page structure changed after removing ScrollReveal component
- Selectors like `xpath=html/body/main/section/div[2]/div/div[3]/a/button` are too specific

**Solution:**
Use text-based selectors instead of XPath:

```python
# ❌ Bad: Brittle XPath
elem = page.locator('xpath=html/body/main/section/div[2]/div/div[3]/a/button')

# ✅ Good: Text-based selector
elem = page.get_by_role("link", name="Get Started")

# ✅ Good: Using helper
from test_helpers import PageHelpers
elem = PageHelpers.get_get_started_button(page)
```

### Fixing Tests

1. **Import the helper:**
   ```python
   from test_helpers import PageHelpers
   ```

2. **Use robust selectors:**
   ```python
   # Instead of XPath, use:
   - page.get_by_role("button", name="Text")
   - page.get_by_role("link", name="Text")
   - page.get_by_label("Label Text")
   - page.get_by_placeholder("Placeholder")
   - page.locator('input[name="field_name"]')
   ```

3. **Use helper methods:**
   ```python
   # Wait for page ready
   await PageHelpers.wait_for_page_ready(page)
   
   # Safe click
   await PageHelpers.safe_click(button, timeout=15000)
   
   # Safe fill
   await PageHelpers.safe_fill(input_field, "value", timeout=10000)
   ```

## Test Structure

Each test should:
1. Launch browser and create context
2. Navigate to page
3. Wait for page to be ready
4. Interact with elements using robust selectors
5. Verify expected outcomes
6. Clean up resources

## Common Selectors

### Landing Page
- **Get Started button:** `page.get_by_role("link", name="Get Started")`
- **Try Chatbot button:** `page.get_by_role("link", name="Try Chatbot")`

### Dashboard
- **Request New Vendor:** `page.get_by_role("link", name="Request New Vendor")`

### Forms
- **Input fields:** `page.get_by_label("Field Name")` or `page.locator('input[name="field_name"]')`
- **Select dropdowns:** `page.get_by_role("combobox")` or `page.locator('select, button[role="combobox"]')`
- **Submit buttons:** `page.get_by_role("button", name="Submit")`

## Debugging Tests

### Run Tests Non-Headless
```bash
set HEADLESS=false
python run_frontend_tests.py
```

### Check Page Structure
Add this to your test to see page structure:
```python
# Print page HTML structure
content = await page.content()
print(content[:2000])  # First 2000 chars

# Take screenshot
await page.screenshot(path="debug.png")
```

### Check Console Errors
```python
# Listen for console errors
page.on("console", lambda msg: print(f"Console: {msg.text}"))

# Listen for page errors
page.on("pageerror", lambda error: print(f"Page error: {error}"))
```

## Next Steps

1. **Update all test files** to use `test_helpers.py` utilities
2. **Replace XPath selectors** with text-based selectors
3. **Add data-testid attributes** to key elements in frontend for even more robust testing
4. **Run tests regularly** to catch regressions early

## Example: Fixed Test

See `TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py` for a complete example of how tests should be structured.

