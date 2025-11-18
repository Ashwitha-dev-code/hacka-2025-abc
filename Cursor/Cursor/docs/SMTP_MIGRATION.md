# SMTP Email Migration Summary

## Overview
Migrated email functionality from Azure Communication Services to SMTP (SMTP2GO) for sending emails.

## Changes Made

### 1. Configuration Updates (`app/core/config.py`)
- **Removed**: Azure Communication Services settings
  - `AZURE_COMMUNICATION_CONNECTION_STRING`
  - `AZURE_COMMUNICATION_SENDER_EMAIL`
- **Added**: SMTP configuration settings
  - `SMTP_SERVER`: `mail.smtp2go.com` (default)
  - `SMTP_PORT`: `2525` (default)
  - `SMTP_USERNAME`: Required (e.g., "Hackathon 4.0")
  - `SMTP_PASSWORD`: Required (e.g., "cOPHv3N2WZP4FAmE")
  - `SMTP_FROM_EMAIL`: Required (sender email address)
  - `SMTP_USE_TLS`: `True` (default, enables TLS encryption)

### 2. Email Service Updates (`app/services/email_service.py`)
- **Replaced**: Azure Communication Services Email client with SMTP
- **Implementation**: Uses `aiosmtplib` for async SMTP email sending
- **Features**:
  - Supports multiple SMTP ports with appropriate TLS/SSL configuration
  - Port 2525, 587, 8025, 80, 25: Uses STARTTLS (TLS upgrade after connection)
  - Port 465, 8465, 443: Uses direct TLS/SSL
  - Maintains same API interface (no changes needed in calling code)

### 3. OpenAI Service Updates (`app/services/openai_service.py`)
- **Updated**: `send_email()` method now uses `EmailService` instead of Azure Communication Services
- **Benefit**: Centralized email sending through single service

### 4. Dependencies (`requirements.txt`)
- **Removed**: `azure-communication-email==1.1.0`
- **Added**: `aiosmtplib==3.0.2`

### 5. Test Updates (`tests/conftest.py`)
- **Updated**: Mock fixture to mock `aiosmtplib.send` instead of Azure Email client

### 6. Environment Configuration (`ENV_SETUP.md`)
- **Updated**: Replaced Azure Communication Services settings with SMTP configuration

## SMTP Configuration Details

### SMTP2GO Settings
- **Server**: `mail.smtp2go.com`
- **Port**: `2525` (default, supports STARTTLS)
- **Username**: `Hackathon 4.0`
- **Password**: `cOPHv3N2WZP4FAmE`
- **Alternative Ports**:
  - TLS ports: 8025, 587, 80, 25 (all support STARTTLS)
  - SSL ports: 465, 8465, 443 (direct TLS/SSL)

### Port Configuration Logic
The email service automatically selects the correct TLS/SSL method based on the port:
- **Ports 465, 8465, 443**: Direct TLS/SSL (`use_tls=True`, `start_tls=False`)
- **All other ports**: STARTTLS (`use_tls=False`, `start_tls=True`)

## Environment Variables Required

Add these to your `.env` file:

```ini
# SMTP Email Configuration (SMTP2GO)
SMTP_SERVER=mail.smtp2go.com
SMTP_PORT=2525
SMTP_USERNAME=Hackathon 4.0
SMTP_PASSWORD=cOPHv3N2WZP4FAmE
SMTP_FROM_EMAIL=noreply@yourdomain.com
SMTP_USE_TLS=True
```

**Important**: Replace `SMTP_FROM_EMAIL` with your actual sender email address.

## Migration Steps

1. **Install new dependency**:
   ```bash
   pip install aiosmtplib==3.0.2
   ```

2. **Update `.env` file**:
   - Remove Azure Communication Services variables
   - Add SMTP configuration variables (see above)

3. **Restart the application**:
   ```bash
   python -m uvicorn app.main:app --reload
   ```

## Testing

The email service maintains the same API, so existing code should work without changes:
- `send_invitation_email()` - Vendor onboarding invitations
- `send_otp_email()` - OTP verification emails
- `send_followup_email()` - Follow-up emails

## Benefits

1. **Cost Savings**: SMTP2GO is typically more cost-effective than Azure Communication Services
2. **Flexibility**: Can easily switch SMTP providers if needed
3. **Standard Protocol**: Uses standard SMTP protocol, widely supported
4. **No Breaking Changes**: Same API interface, no code changes needed in other modules

## Troubleshooting

### Common Issues

1. **Authentication Failed**:
   - Verify `SMTP_USERNAME` and `SMTP_PASSWORD` are correct
   - Check for extra spaces in credentials

2. **Connection Timeout**:
   - Verify `SMTP_SERVER` and `SMTP_PORT` are correct
   - Check firewall/network settings
   - Try alternative ports (587, 8025)

3. **TLS/SSL Errors**:
   - Ensure `SMTP_USE_TLS=True` for encrypted connections
   - For port 2525, STARTTLS is used automatically
   - For ports 465, 8465, 443, direct TLS is used

4. **Email Not Received**:
   - Check spam folder
   - Verify `SMTP_FROM_EMAIL` is a valid sender address
   - Check SMTP2GO account status and sending limits

## Notes

- The email service uses async SMTP sending for better performance
- Each email send creates a new SMTP connection (no persistent connection)
- Message IDs are generated using UUID4 for tracking purposes
- All email templates (HTML) remain unchanged

