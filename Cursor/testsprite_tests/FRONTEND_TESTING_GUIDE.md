# Frontend GUI Testing with Video Recording Guide

## ✅ Video Recording Support

**Yes! Video recording is possible and recommended!** 

Playwright (which TestSprite uses for frontend tests) has **built-in video recording** support. All your frontend tests can record videos automatically.

---

## 🎥 How Video Recording Works

### Playwright Video Recording Features

1. **Automatic Recording**: Videos are recorded for each test automatically
2. **Saved on Failure**: Videos are saved when tests fail (or always, if configured)
3. **High Quality**: Records at 1280x720 resolution
4. **WebM Format**: Videos saved as `.webm` files (playable in browsers)
5. **Screenshots**: Can also capture screenshots at key points

---

## 🚀 Quick Start

### Option 1: Run All Frontend Tests with Video Recording

```bash
cd testsprite_tests
python run_frontend_tests.py
```

**Features:**
- ✅ Automatic video recording
- ✅ HTML test report
- ✅ Frontend connectivity check
- ✅ Auto-install dependencies

### Option 2: Run with Visible Browser (Watch Tests Run)

```bash
cd testsprite_tests
python run_frontend_tests.py --no-headless
```

This will:
- Show the browser window while tests run
- Still record videos
- Great for debugging!

### Option 3: Run Specific Test

```bash
cd testsprite_tests
pytest TC001_Vendor_Request_Creation_by_Procurement_Team.py -v --headed
```

---

## 📋 Prerequisites

### 1. Frontend Must Be Running

```bash
cd Cursor/frontend
npm run dev
# Frontend should be on http://localhost:3000
```

### 2. Install Dependencies

```bash
cd testsprite_tests
pip install pytest playwright pytest-asyncio
playwright install chromium
```

The `run_frontend_tests.py` script will auto-install these if missing.

---

## 🎬 Video Recording Configuration

### Current Setup

Videos are automatically recorded and saved to:
```
testsprite_tests/test-results/videos/
```

Each test gets its own video file named after the test.

### Customize Video Recording

Edit `conftest.py` to customize:
- Video resolution
- Video format
- When videos are saved (always vs. on failure only)
- Video quality

---

## 📊 Test Reports

After running tests, you'll get:

1. **HTML Report**: `test-results/report.html`
   - Full test results
   - Screenshots (if configured)
   - Links to videos

2. **Videos**: `test-results/videos/*.webm`
   - One video per test
   - Shows exactly what happened during test execution

3. **Console Output**: Detailed test execution logs

---

## 🎯 Best Practices

### 1. Run Tests Before Committing

```bash
python run_frontend_tests.py
```

### 2. Watch Tests Run (for debugging)

```bash
python run_frontend_tests.py --no-headless
```

### 3. Review Videos for Failed Tests

- Videos are especially useful when tests fail
- Shows exactly what the browser saw
- Helps identify UI issues

### 4. Share Videos with Team

- Videos are great for:
  - Bug reports
  - Demo purposes
  - Test documentation
  - Training new team members

---

## 🔧 Advanced Configuration

### Enable Screenshots Too

Add to your test:
```python
await page.screenshot(path="screenshot.png")
```

### Record Only on Failure

Edit `conftest.py`:
```python
record_video_dir=str(VIDEOS_DIR) if request.node.rep_call.failed else None
```

### Custom Video Settings

```python
context = await browser.new_context(
    record_video_dir=str(VIDEOS_DIR),
    record_video_size={"width": 1920, "height": 1080},  # Full HD
)
```

---

## 📝 TestSprite MCP vs Direct Playwright

### TestSprite MCP Server
- ✅ Generates test plans
- ✅ Creates test code structure
- ✅ Provides test organization
- ❌ Doesn't execute tests directly (uses pytest/Playwright)

### Direct Playwright (What We're Using)
- ✅ Full control over test execution
- ✅ Built-in video recording
- ✅ Screenshot support
- ✅ Trace files for debugging
- ✅ Best for video recording needs

**Recommendation**: Use TestSprite to **generate** tests, then run them with **Playwright directly** for best video recording support.

---

## 🎥 Example: Running Tests with Video

```bash
# 1. Start frontend
cd Cursor/frontend
npm run dev

# 2. In another terminal, run tests
cd testsprite_tests
python run_frontend_tests.py

# 3. Check results
# - Videos: test-results/videos/
# - Report: test-results/report.html
```

---

## 🐛 Troubleshooting

### Videos Not Recording?

1. Check `conftest.py` exists and is configured correctly
2. Ensure `test-results/videos/` directory exists
3. Check Playwright version: `playwright --version`

### Browser Not Launching?

1. Install browsers: `playwright install chromium`
2. Check frontend is running: `curl http://localhost:3000`

### Tests Timing Out?

1. Increase timeout in test files
2. Check network connectivity
3. Verify frontend is responding

---

## 📚 Additional Resources

- [Playwright Video Recording Docs](https://playwright.dev/python/docs/videos)
- [Playwright Screenshots](https://playwright.dev/python/docs/screenshots)
- [Playwright Trace Viewer](https://playwright.dev/python/docs/trace-viewer)

---

## ✅ Summary

**Yes, video recording is fully supported!**

- ✅ Playwright has built-in video recording
- ✅ Videos saved automatically
- ✅ Can watch tests run live
- ✅ Great for debugging and demos
- ✅ HTML reports with video links

**Run frontend tests now:**
```bash
cd testsprite_tests
python run_frontend_tests.py
```

