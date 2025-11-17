# Fixing Frontend UI Tests

## Current Issues

1. **Page Closing Unexpectedly**: Tests fail with `TargetClosedError: Target page, context or browser has been closed`
2. **Brittle Selectors**: Tests use XPath selectors that don't match current page structure
3. **Missing Error Handling**: Tests don't capture console errors or JavaScript errors
4. **Backend Dependency**: Tests may fail if backend is not running

## Solutions Implemented

### 1. Enhanced Test Helpers (`test_helpers.py`)

- ✅ Console error capture
- ✅ JavaScript error detection
- ✅ Robust selector strategies
- ✅ Better waiting mechanisms
- ✅ Toast notification detection
- ✅ Success indicator detection

### 2. Fixed Test Example (`TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py`)

- ✅ Multiple selector fallbacks
- ✅ Screenshot capture on each step
- ✅ Console error logging
- ✅ Better error messages
- ✅ Handles backend connection failures gracefully

### 3. Test Runner Script (`run_single_test.py`)

- ✅ Checks prerequisites (frontend/backend)
- ✅ Creates necessary directories
- ✅ Better error reporting

## How to Run Tests

### Option 1: Run Single Test (Recommended for debugging)

```bash
cd testsprite_tests
python run_single_test.py TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py
```

### Option 2: Run with pytest directly

```bash
cd testsprite_tests
pytest -v -s TC001_Vendor_Request_Creation_by_Procurement_Team_FIXED.py
```

### Option 3: Run all tests

```bash
cd testsprite_tests
python run_frontend_tests.py
```

## Debugging Failed Tests

1. **Check Screenshots**: Look in `test-results/screenshots/` for screenshots at each step
2. **Check Videos**: Look in `test-results/videos/` for video recordings
3. **Check Console Errors**: Test output will show JavaScript errors
4. **Check Backend**: Ensure backend is running if test requires API calls

## Common Issues and Fixes

### Issue: "Page closed unexpectedly"

**Possible Causes:**
- JavaScript error causing page crash
- Network error (backend not running)
- Timeout waiting for element

**Fix:**
- Check console errors in test output
- Ensure backend is running (if required)
- Increase timeout values
- Check screenshots to see what page looked like before crash

### Issue: "Element not found"

**Possible Causes:**
- Selector doesn't match current page structure
- Element not loaded yet
- Element hidden or not visible

**Fix:**
- Use ID or name attributes (most reliable)
- Add wait for element visibility
- Check screenshots to verify element exists
- Use text-based selectors as fallback

### Issue: "Test passes but functionality doesn't work"

**Possible Causes:**
- Test doesn't wait for async operations
- Success indicator not detected
- Toast notification not captured

**Fix:**
- Add explicit waits for API calls
- Check for multiple success indicators
- Wait for toast notifications
- Verify redirect to expected page

## Next Steps

1. **Update All Tests**: Apply the same fixes to all test files
2. **Add Data Attributes**: Consider adding `data-testid` attributes to key elements
3. **Mock Backend**: Consider mocking backend responses for faster tests
4. **Parallel Execution**: Run tests in parallel for faster execution

## Best Practices

1. **Use ID/Name Selectors**: Most reliable, least likely to break
2. **Add Screenshots**: Capture screenshots at key steps for debugging
3. **Capture Errors**: Log console errors and JavaScript errors
4. **Multiple Fallbacks**: Try multiple selector strategies
5. **Wait Properly**: Wait for network idle, DOM ready, and React hydration
6. **Handle Backend Failures**: Don't fail tests if backend is optional

