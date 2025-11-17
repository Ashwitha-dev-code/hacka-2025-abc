# Quick Start: Frontend GUI Tests with Video Recording

## ✅ Fixed Issues

- ✅ Missing `pytest-html` plugin - now auto-installs
- ✅ Video recording enabled for all 23 tests
- ✅ Test runner handles missing dependencies gracefully

---

## 🚀 Run Frontend Tests (3 Steps)

### Step 1: Start Frontend
```bash
cd Cursor/frontend
npm run dev
```
Wait for: `Ready on http://localhost:3000`

### Step 2: Run Tests
```bash
cd testsprite_tests
python run_frontend_tests.py
```

### Step 3: Check Results
- **Videos**: `test-results/videos/*.webm`
- **HTML Report**: `test-results/report.html`
- **Console**: Detailed test output

---

## 🎥 Video Recording

**All tests automatically record videos!**

- Videos saved to: `test-results/videos/`
- One video per test
- 1280x720 resolution
- WebM format (playable in browsers)

---

## 🎬 Run Options

### Watch Tests Run Live
```bash
python run_frontend_tests.py --no-headless
```
Shows browser window while tests run (great for debugging!)

### Run Without Video (Faster)
```bash
python run_frontend_tests.py --no-video
```

### Run Specific Test
```bash
pytest TC001_Vendor_Request_Creation_by_Procurement_Team.py -v
```

---

## 📊 What You Get

### After Running Tests:

1. **23 Video Files** - One per test in `test-results/videos/`
2. **HTML Report** - `test-results/report.html` with:
   - Test results summary
   - Pass/fail status
   - Execution time
   - Video links
3. **Console Output** - Detailed logs of test execution

---

## 🔧 Dependencies

The test runner **auto-installs** these if missing:
- `pytest`
- `playwright`
- `pytest-asyncio`
- `pytest-html` (for HTML reports)
- Playwright Chromium browser

---

## 🐛 Troubleshooting

### Error: "unrecognized arguments: --html"
**Fixed!** The runner now auto-installs `pytest-html`.

### Frontend Not Running?
```bash
cd Cursor/frontend
npm run dev
```

### Videos Not Recording?
- Check `test-results/videos/` directory exists
- Ensure Playwright is installed: `playwright install chromium`

### Tests Timing Out?
- Check frontend is responding: `curl http://localhost:3000`
- Increase timeout in test files if needed

---

## ✅ Ready to Test!

Everything is configured and ready. Just run:

```bash
python run_frontend_tests.py
```

Videos will be recorded automatically! 🎥

