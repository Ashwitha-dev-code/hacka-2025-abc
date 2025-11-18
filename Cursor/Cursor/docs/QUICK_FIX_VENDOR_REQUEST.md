# Quick Fix: Vendor Request Creation Failure

## 🔍 Most Common Issues

### Issue 1: Missing Dependencies
**Error**: `ModuleNotFoundError: No module named 'agno'` or `pydantic_settings`

**Fix**:
```bash
cd backend
pip install -r requirements.txt
```

### Issue 2: Server Not Restarted After .env Changes
**Error**: Old configuration values being used

**Fix**:
1. Stop the server (Ctrl+C)
2. Restart: `uvicorn app.main:app --reload --port 8001`

### Issue 3: SMTP Configuration Error
**Error**: Email sending fails, causing vendor creation to fail

**Check**:
- `SMTP_FROM_EMAIL` must be a real email (not `noreply@yourdomain.com`)
- `SMTP_USERNAME` and `SMTP_PASSWORD` are correct
- Server can reach `mail.smtp2go.com:2525`

**Test SMTP**:
```python
import asyncio
import aiosmtplib
from email.mime.text import MIMEText

async def test_smtp():
    message = MIMEText("Test email")
    message["From"] = "noreply@hackathon2025.com"
    message["To"] = "test@example.com"
    message["Subject"] = "Test"
    
    async with aiosmtplib.SMTP(
        hostname="mail.smtp2go.com",
        port=2525,
        use_tls=False,
        start_tls=True,
    ) as smtp:
        await smtp.login("Hackathon 4.0", "cOPHv3N2WZP4FAmE")
        await smtp.send_message(message)
    print("Email sent!")

asyncio.run(test_smtp())
```

### Issue 4: Cosmos DB Connection Error
**Error**: Database connection fails

**Check**:
- `COSMOS_ENDPOINT` is correct
- `COSMOS_KEY` is valid
- Network can reach Azure Cosmos DB

### Issue 5: Agent Initialization Error
**Error**: AGNO agents fail to initialize

**Check**:
- AGNO is installed: `pip install agno`
- Cosmos DB adapter is working
- Check server startup logs for agent initialization errors

## 🚀 Quick Diagnostic Steps

### Step 1: Check Server Logs
Look at your server console output when you try to create a vendor. The error message will show:
- What failed (email, database, agent, etc.)
- The exact error message
- Stack trace

### Step 2: Test Health Endpoint
```bash
# PowerShell
Invoke-WebRequest -Uri http://localhost:8001/health -Method GET

# Should return: {"status":"healthy","service":"vendor-onboarding-api","version":"1.0.0"}
```

### Step 3: Test Database Connection
```bash
# PowerShell
Invoke-WebRequest -Uri http://localhost:8001/health/ready -Method GET

# Should return: {"status":"ready","database":"connected","vendor_count":0}
```

### Step 4: Check .env File
Verify these critical settings:
```env
SMTP_FROM_EMAIL=noreply@hackathon2025.com  # Must be real email
SMTP_USERNAME=Hackathon 4.0
SMTP_PASSWORD=cOPHv3N2WZP4FAmE
SMTP_SERVER=mail.smtp2go.com
SMTP_PORT=2525
BACKEND_URL=http://localhost:8001
```

## 🔧 Immediate Fixes

### Fix 1: Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### Fix 2: Restart Server
```bash
# Stop server (Ctrl+C)
# Then restart:
uvicorn app.main:app --reload --port 8001
```

### Fix 3: Check Browser Console
Open browser DevTools (F12) → Console tab
Look for the actual error message from the API call

### Fix 4: Check Network Tab
Open browser DevTools (F12) → Network tab
Click on the failed request → Response tab
See the actual error message from the backend

## 📋 Expected Error Messages

### If Email Fails:
```json
{
  "vendor_id": "vendor-xxx",
  "status": "created_pending_email",
  "message": "Vendor request created but email failed: [error]",
  "onboarding_link": "http://localhost:3000/vendor/onboard/[token]",
  "email_error": "[error details]"
}
```

### If Database Fails:
```json
{
  "detail": "Failed to create vendor request: [database error]"
}
```

### If Agent Fails:
```json
{
  "detail": "Failed to create vendor request: [agent error]"
}
```

## ✅ What Should Work

After fixes, vendor creation should:
1. ✅ Create vendor record in Cosmos DB
2. ✅ Generate onboarding token
3. ✅ Send invitation email (or provide link if email fails)
4. ✅ Return success response with vendor_id

**Even if email fails, vendor should still be created** and you'll get the onboarding link in the response!

## 🆘 Still Not Working?

1. **Share the exact error message** from:
   - Browser console (F12 → Console)
   - Network tab (F12 → Network → failed request → Response)
   - Server logs (terminal where uvicorn is running)

2. **Check server is running**:
   ```bash
   # Should see: "Application startup complete"
   ```

3. **Verify .env file** is in `backend/` directory and has all required values

4. **Test with curl/Postman**:
   ```bash
   # PowerShell
   $body = @{
       vendor_name = "Test Vendor"
       vendor_email = "test@example.com"
       contact_person = "Test Person"
       contact_number = "+1234567890"
       vendor_category = "Office Supplies"
       remarks = "Test"
   } | ConvertTo-Json
   
   Invoke-WebRequest -Uri http://localhost:8001/api/procurement/vendor-request -Method POST -Body $body -ContentType "application/json"
   ```

