# Troubleshooting Vendor Request Creation

## Issue: "Failed to create vendor request"

## Quick Fixes Applied

✅ **Email Resilience**: Vendor creation now succeeds even if email sending fails
✅ **Better Error Logging**: Full error tracebacks are now logged
✅ **Response Model**: Updated to include optional fields for email status

## How to Debug

### 1. Check Server Logs

Look at your terminal where the server is running. You should see detailed error messages like:

```
ERROR: Vendor request creation failed: <error message>
ERROR: Full traceback: <stack trace>
```

### 2. Common Issues and Solutions

#### Issue: SMTP Configuration Missing
**Symptoms**: Error mentions `SMTP_FROM_EMAIL`, `SMTP_USERNAME`, or `SMTP_PASSWORD`
**Solution**: Add to your `.env` file:
```env
SMTP_SERVER=mail.smtp2go.com
SMTP_PORT=2525
SMTP_USERNAME=Hackathon 4.0
SMTP_PASSWORD=cOPHv3N2WZP4FAmE
SMTP_FROM_EMAIL=your-actual-email@domain.com  # ⚠️ REQUIRED!
SMTP_USE_TLS=True
```

#### Issue: SMTP Authentication Failed
**Symptoms**: Error mentions "authentication failed" or "535"
**Solution**: 
- Verify `SMTP_USERNAME` and `SMTP_PASSWORD` are correct
- Check if SMTP2GO account is active
- Try alternative port: `SMTP_PORT=587`

#### Issue: Database Connection Failed
**Symptoms**: Error mentions Cosmos DB or database connection
**Solution**:
- Verify `COSMOS_ENDPOINT` and `COSMOS_KEY` in `.env`
- Check network connectivity to Azure

#### Issue: Validation Error
**Symptoms**: Error mentions field validation or Pydantic
**Solution**: Check that all required fields are provided:
- `vendor_name` (required)
- `vendor_email` (required, valid email format)

### 3. Test the Endpoint Directly

You can test the endpoint using curl or Postman:

```bash
curl -X POST http://localhost:8001/api/procurement/vendor-request \
  -H "Content-Type: application/json" \
  -d '{
    "vendor_name": "Test Vendor",
    "vendor_email": "test@example.com",
    "contact_person": "John Doe",
    "contact_number": "+91 9876543210",
    "vendor_category": "Office Supplies",
    "remarks": "Test"
  }'
```

### 4. Check Response

Even if email fails, vendor creation should now succeed. The response will include:
- `onboarding_link`: The onboarding URL (you can send manually)
- `email_error`: Error message if email failed
- `status`: Will be `"created_pending_email"` if email failed

## Next Steps

1. **Check server logs** for the actual error message
2. **Verify `.env` file** has all SMTP settings
3. **Try creating vendor again** - it should work now even if email fails
4. **Check the response** - it will include the onboarding link even if email failed

## Still Having Issues?

If vendor creation still fails:
1. Share the error message from server logs
2. Verify all environment variables are set
3. Check if the server restarted after `.env` changes

