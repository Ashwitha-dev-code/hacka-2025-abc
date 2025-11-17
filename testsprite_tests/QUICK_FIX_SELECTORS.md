# Quick Fix: Update Playwright Selectors

## The Problem
Tests are failing because XPath selectors don't match the actual rendered HTML structure.

## Quick Solution

### Step 1: Run Playwright Codegen
This will help you find the correct selectors:

```bash
cd testsprite_tests
playwright codegen http://localhost:3000
```

This opens a browser and records your interactions, generating correct selectors.

### Step 2: Update Selectors in Test Files

Replace brittle XPath selectors with better alternatives:

#### Pattern 1: Text-Based Selectors
```python
# OLD:
elem = frame.locator('xpath=html/body/main/section/div[2]/div/div[3]/a/button')

# NEW:
elem = frame.locator('text=Get Started').first
```

#### Pattern 2: CSS Selectors with Href
```python
# For links:
elem = frame.locator('a[href="/procurement/dashboard"] button').first
```

#### Pattern 3: Button with Text
```python
elem = frame.locator('button:has-text("Get Started")').first
```

### Step 3: Common Selector Updates Needed

| Test | Current XPath | Better Selector |
|------|--------------|-----------------|
| TC001 | `html/body/main/section/div[2]/div/div[3]/a/button` | `text=Get Started` or `a[href="/procurement/dashboard"] button` |
| TC002 | Similar pattern | `a[href*="onboard"]` or text-based |
| TC023 | `html/body/main/section/div[2]/div/div[3]/a[2]/button` | `text=Try Chatbot` or `a[href="/chatbot"] button` |

### Step 4: Test After Updates

```bash
# Run single test to verify
pytest TC001_Vendor_Request_Creation_by_Procurement_Team.py -v --headed

# Run all tests
python run_frontend_tests.py
```

---

## Alternative: Add Data Attributes

For a more robust solution, add `data-testid` to frontend components:

### In Frontend Code:
```tsx
<Link href="/procurement/dashboard">
  <Button data-testid="get-started-button">
    Get Started
  </Button>
</Link>
```

### In Tests:
```python
elem = frame.locator('[data-testid="get-started-button"]')
```

This is the most reliable approach for long-term maintenance!

