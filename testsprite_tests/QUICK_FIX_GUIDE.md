# Quick Fix Guide for Frontend UI Tests

## 🚀 Quick Start

### 1. Ensure Frontend is Running
```bash
cd Cursor/frontend
npm run dev
```
Frontend should be accessible at: http://localhost:3000

### 2. Run Fixed Test
```bash
cd testsprite_tests
python run_single_test.py TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py
```

## 🔧 What Was Fixed

### Problem 1: Page Closing Unexpectedly
**Root Cause**: JavaScript errors or network failures causing page crash

**Solution**:
- ✅ Added console error capture
- ✅ Added JavaScript error detection
- ✅ Better error handling and recovery
- ✅ Screenshots at each step for debugging

### Problem 2: Brittle Selectors
**Root Cause**: XPath selectors breaking when page structure changes

**Solution**:
- ✅ Use ID/name attributes (most reliable)
- ✅ Multiple selector fallbacks
- ✅ Text-based selectors as backup
- ✅ Better element waiting strategies

### Problem 3: Missing Success Detection
**Root Cause**: Tests not detecting success properly

**Solution**:
- ✅ Wait for toast notifications
- ✅ Check for redirect to dashboard
- ✅ Multiple success indicator checks
- ✅ Better async operation handling

## 📊 Test Output

When you run the test, you'll see:
- ✅ Step-by-step progress messages
- ✅ Screenshots saved in `test-results/screenshots/`
- ✅ Console errors logged
- ✅ Video recordings in `test-results/videos/`

## 🐛 Debugging Failed Tests

### Step 1: Check Screenshots
Look at screenshots in order:
1. `01-landing-page.png` - Initial page load
2. `03-dashboard.png` - After clicking Get Started
3. `05-request-vendor-page.png` - Form page
4. `06-form-filled.png` - After filling form
5. `08-final-state.png` - Final state
6. `ERROR.png` - If test failed

### Step 2: Check Console Errors
Test output will show:
- JavaScript errors
- Console warnings
- Network errors

### Step 3: Check Backend Connection
If test requires backend:
```bash
cd Cursor/backend
python -m uvicorn app.main:app --reload
```
Backend should run on: http://localhost:8001

## 📝 Applying Fixes to Other Tests

To fix other tests, follow this pattern:

1. **Import the helpers**:
```python
from test_helpers import PageHelpers
```

2. **Add error capture**:
```python
console_errors = []
page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
```

3. **Use robust selectors**:
```python
# Instead of XPath, use:
element = page.locator('#element_id').first
# Or:
element = page.get_by_text("Button Text", exact=False).first
```

4. **Add screenshots**:
```python
await page.screenshot(path="test-results/screenshots/step-name.png", full_page=True)
```

5. **Wait properly**:
```python
await PageHelpers.wait_for_page_ready(page)
await PageHelpers.wait_for_navigation(page)
```

## ✅ Success Indicators

The test will pass if:
- ✅ Successfully navigates to dashboard
- ✅ Successfully navigates to request vendor page
- ✅ Form fields are filled correctly
- ✅ Form submission succeeds
- ✅ Redirects to dashboard OR shows success toast

## 🎯 Next Steps

1. **Run the fixed test** to verify it works
2. **Check screenshots** if it fails
3. **Review console errors** for JavaScript issues
4. **Apply same fixes** to other test files
5. **Add data-testid attributes** to key elements for more reliable tests

## 💡 Tips

- **Run tests one at a time** when debugging
- **Use `-s` flag** with pytest to see print statements
- **Check browser console** manually if needed
- **Verify backend is running** if test requires API calls
- **Increase timeouts** if tests are slow

## 📞 Need Help?

Check these files:
- `FIXING_TESTS.md` - Detailed troubleshooting guide
- `test_helpers.py` - Helper functions documentation
- `TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py` - Example of fixed test

