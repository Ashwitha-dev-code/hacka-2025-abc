# Quick Start: Running UI Tests

## ✅ Prerequisites Check

Before running tests, ensure:

1. **Frontend is running:**
   ```bash
   cd Cursor/frontend
   npm run dev
   ```
   Should be accessible at: http://localhost:3000

2. **Backend is running (optional, for API tests):**
   ```bash
   cd Cursor/backend
   python -m uvicorn app.main:app --reload
   ```
   Should be accessible at: http://localhost:8000

## 🚀 Running Tests

### Method 1: Run All Tests (Recommended)
```bash
cd testsprite_tests
python run_frontend_tests.py
```

### Method 2: Run Single Test
```bash
cd testsprite_tests
pytest -v TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py
```

### Method 3: Run with Helper (Checks Prerequisites)
```bash
cd testsprite_tests
python run_tests_helper.py
```

### Method 4: Run Non-Headless (See Browser)
```bash
cd testsprite_tests
set HEADLESS=false
python run_frontend_tests.py
```

## 🔧 Current Status

### ✅ What's Working
- Test infrastructure is set up
- Frontend is accessible
- Helper utilities created (`test_helpers.py`)
- Fixed test example created (`TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py`)

### ⚠️ What Needs Fixing
- **All existing tests** need to be updated to use robust selectors
- Tests currently use brittle XPath selectors that break with page changes
- Need to replace XPath with text-based selectors

## 📝 How to Fix Tests

### Step 1: Use Helper Utilities
```python
from test_helpers import PageHelpers

# Wait for page ready
await PageHelpers.wait_for_page_ready(page)

# Click buttons safely
get_started = PageHelpers.get_get_started_button(page)
await PageHelpers.safe_click(get_started)
```

### Step 2: Use Text-Based Selectors
```python
# ❌ Don't use XPath
elem = page.locator('xpath=html/body/main/section/div[2]/div/div[3]/a/button')

# ✅ Use text-based selectors
elem = page.get_by_role("link", name="Get Started")
elem = page.get_by_role("button", name="Submit")
elem = page.get_by_label("Email")
```

### Step 3: Add Error Handling
```python
try:
    await PageHelpers.safe_click(button, timeout=15000)
except Exception as e:
    # Take screenshot for debugging
    await page.screenshot(path="error.png")
    raise
```

## 🐛 Debugging Failed Tests

### 1. Run Non-Headless
See what the browser is doing:
```bash
set HEADLESS=false
pytest -v TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py
```

### 2. Check Console Errors
Add to your test:
```python
page.on("console", lambda msg: print(f"Console: {msg.text}"))
page.on("pageerror", lambda error: print(f"Error: {error}"))
```

### 3. Take Screenshots
```python
await page.screenshot(path="debug.png")
```

### 4. Check Page Content
```python
content = await page.content()
print(content[:2000])  # First 2000 chars
```

## 📚 Example: Fixed Test

See `TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py` for a complete example showing:
- ✅ Robust selectors
- ✅ Error handling
- ✅ Helper utilities usage
- ✅ Proper cleanup

## 🎯 Next Steps

1. **Update all 23 test files** to use `test_helpers.py`
2. **Replace XPath selectors** with text-based selectors
3. **Add data-testid attributes** to frontend components for even more robust testing
4. **Run tests regularly** to catch regressions

## 💡 Tips

- Always wait for page to be ready before interacting
- Use `safe_click()` and `safe_fill()` helpers
- Increase timeouts if tests are flaky
- Use non-headless mode for debugging
- Check test videos in `test-results/videos/` after failures

