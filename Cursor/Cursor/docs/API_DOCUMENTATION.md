# API Documentation - Intelligent Vendor Onboarding

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://vendor-onboarding-api.azurewebsites.net`

## Authentication

All vendor onboarding endpoints require JWT authentication via HTTP-only cookies.

### Get JWT Token:
1. Request OTP: `POST /api/auth/send-otp`
2. Verify OTP: `POST /api/auth/verify-otp`
3. JWT tokens automatically set in cookies

## API Endpoints

### Health & Status

#### GET /api/health
Basic health check

**Response**:
```json
{
  "status": "healthy",
  "service": "vendor-onboarding-api",
  "version": "1.0.0"
}
```

#### GET /api/health/ready
Readiness probe with database connection check

**Response**:
```json
{
  "status": "ready",
  "database": "connected",
  "vendor_count": 42
}
```

---

### Authentication Endpoints

#### POST /api/auth/send-otp
Send OTP to email for verification

**Request Body**:
```json
{
  "email": "vendor@example.com",
  "onboarding_token": "abc123def456" // Optional, for vendor flow
}
```

**Response** (200):
```json
{
  "success": true,
  "message": "OTP sent successfully to your email",
  "email": "vendor@example.com",
  "expires_in_seconds": 600
}
```

**Errors**:
- `429`: Rate limit exceeded (5 requests per hour)
- `400`: Invalid email or token

#### POST /api/auth/verify-otp
Verify OTP and receive JWT tokens

**Request Body**:
```json
{
  "email": "vendor@example.com",
  "otp": "123456",
  "onboarding_token": "abc123def456" // Optional
}
```

**Response** (200):
```json
{
  "success": true,
  "message": "Authentication successful",
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 28800,
  "vendor_id": "vendor-123",
  "vendor_email": "vendor@example.com",
  "vendor_status": "invitation_sent"
}
```

**Cookies Set**:
- `access_token`: HttpOnly, Secure, SameSite=Strict (8 hours)
- `refresh_token`: HttpOnly, Secure, SameSite=Strict (7 days)

**Errors**:
- `400`: Invalid or expired OTP
- `401`: Authentication failed

---

### Procurement Endpoints

#### POST /api/procurement/vendor-request
Create vendor onboarding request and send invitation

**Request Body**:
```json
{
  "vendor_name": "ABC Technologies Pvt. Ltd.",
  "vendor_email": "vendor@abc.com",
  "contact_person": "John Doe",
  "contact_number": "+91 9876543210",
  "vendor_category": "IT Supplier",
  "remarks": "Urgent onboarding required"
}
```

**Response** (201):
```json
{
  "vendor_id": "vendor-123e4567-e89b-12d3-a456-426614174000",
  "status": "invitation_sent",
  "message": "Vendor request created and invitation email sent successfully",
  "onboarding_link_sent": true
}
```

#### GET /api/procurement/vendors
List all vendors with filters and search

**Query Parameters**:
- `status_filter`: Filter by status (optional)
- `category_filter`: Filter by category (optional)
- `search`: Search by name or email (optional)
- `skip`: Pagination offset (default: 0)
- `limit`: Results per page (default: 20, max: 100)

**Example**:
```
GET /api/procurement/vendors?status_filter=waiting_for_validation&limit=50
```

**Response** (200):
```json
[
  {
    "id": "vendor-123",
    "vendor_name": "ABC Technologies",
    "vendor_email": "vendor@abc.com",
    "status": "waiting_for_validation",
    "created_at": "2025-11-15T10:30:00Z",
    "updated_at": "2025-11-15T14:20:00Z",
    "business_details_completed": true,
    "contact_details_completed": true,
    "banking_details_completed": true,
    "compliance_completed": true,
    "progress_percentage": 100,
    "contact_person": "John Doe",
    "vendor_category": "IT Supplier",
    "overall_confidence_score": 0.92
  }
]
```

#### GET /api/procurement/vendors/{vendor_id}
Get detailed vendor information

**Response** (200):
```json
{
  "vendor": {
    "id": "vendor-123",
    "vendor_name": "ABC Technologies",
    ...
    "business_details": {...},
    "contact_details": {...},
    "banking_details": {...},
    "compliance_details": {...}
  },
  "activity_timeline": [
    {
      "timestamp": "2025-11-15T10:30:00Z",
      "actor": "System",
      "action": "Invitation email sent",
      "type": "invitation_sent"
    }
  ],
  "validation_results": [...]
}
```

#### PUT /api/procurement/vendors/{vendor_id}/validate
Approve vendor

**Response** (200):
```json
{
  "success": true,
  "vendor_id": "vendor-123",
  "status": "validated",
  "message": "Vendor validated successfully"
}
```

#### PUT /api/procurement/vendors/{vendor_id}/deny
Deny vendor with reason

**Request Body**:
```json
{
  "reason": "Incomplete documentation"
}
```

#### DELETE /api/procurement/vendors/{vendor_id}
Delete vendor (soft or hard)

**Query Parameters**:
- `hard_delete`: Boolean (default: false)

**Response** (200):
```json
{
  "success": true,
  "vendor_id": "vendor-123",
  "message": "Vendor marked as deleted",
  "hard_delete": false
}
```

#### GET /api/procurement/dashboard/metrics
Get dashboard metrics

**Response** (200):
```json
{
  "total_vendors": 42,
  "pending_validation": 8,
  "validated_vendors": 30,
  "denied_vendors": 2,
  "avg_onboarding_time_hours": 18.5,
  "pending_followups": 5,
  "status_distribution": {
    "invitation_sent": 5,
    "waiting_for_validation": 8,
    "validated": 30,
    "denied": 2
  },
  "onboarding_trend": [
    {"date": "2025-11-01", "count": 3},
    {"date": "2025-11-02", "count": 5}
  ]
}
```

---

### Vendor Onboarding Endpoints (Authenticated)

#### POST /api/vendor/onboard/business
Submit business details with PDF document

**Request**: `multipart/form-data`

**Form Fields**:
- `legal_business_name`: string (required)
- `business_registration_number`: string (required)
- `business_type`: string (required, one of: "Sole Proprietorship", "LLC", "Corporation", "Partnership")
- `year_established`: integer (required, 1800-2025)
- `business_address`: string (required)
- `number_of_employees`: integer (optional)
- `industry_sector`: string (required)
- `business_pdf`: file (required, PDF only, max 5MB)

**Response** (200):
```json
{
  "vendor_id": "vendor-123",
  "section": "business_details",
  "status": "completed",
  "message": "Business details submitted successfully",
  "validation_completed": true,
  "confidence_score": 0.94,
  "matching_fields": ["legal_business_name", "business_registration_number"],
  "mismatches": [],
  "document_uploaded": true,
  "document_url": "https://..."
}
```

**Errors**:
- `400`: Invalid form data or file type
- `413`: File too large (>5MB)
- `422`: Document parsing failed

#### POST /api/vendor/onboard/contact
Submit contact details with PDF

Similar structure to business endpoint.

#### POST /api/vendor/onboard/banking
Submit banking details with PDF

Similar structure to business endpoint.

#### POST /api/vendor/onboard/compliance
Submit compliance details with PDF

Similar structure to business endpoint.

#### GET /api/vendor/onboard/progress
Get current onboarding progress

**Response** (200):
```json
{
  "vendor_id": "vendor-123",
  "progress_percentage": 75,
  "business_details_completed": true,
  "contact_details_completed": true,
  "banking_details_completed": true,
  "compliance_completed": false,
  "status": "onboarding_in_progress"
}
```

---

### Follow-up Endpoints

#### GET /api/followups
List all follow-ups

**Query Parameters**:
- `status_filter`: Filter by status (optional)
- `vendor_id`: Filter by vendor (optional)
- `skip`: Pagination offset (default: 0)
- `limit`: Results per page (default: 50)

**Response** (200):
```json
[
  {
    "id": "followup-123",
    "vendor_id": "vendor-456",
    "type": "missing_data",
    "status": "sent",
    "subject": "Complete Your Business Details",
    "body": "Dear vendor, ...",
    "confidence_score": 0.91,
    "generated_by_llm": true,
    "created_at": "2025-11-15T11:00:00Z"
  }
]
```

#### POST /api/followups/manual
Trigger manual follow-up

**Request Body**:
```json
{
  "vendor_id": "vendor-123",
  "issue_type": "manual_clarification",
  "custom_message": "Please provide updated banking info",
  "validation_issues": ["bank_name", "account_number"]
}
```

#### PUT /api/followups/{followup_id}/approve
Approve and send draft follow-up

**Response** (200):
```json
{
  "success": true,
  "followup_id": "followup-123",
  "status": "sent",
  "message": "Follow-up email sent successfully"
}
```

---

## Error Responses

All errors follow this format:
```json
{
  "detail": "Error message description",
  "type": "error_type"
}
```

### Common HTTP Status Codes
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation error)
- `401`: Unauthorized (not authenticated)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found
- `413`: Payload Too Large (file >5MB)
- `422`: Unprocessable Entity (document parsing failed)
- `429`: Too Many Requests (rate limited)
- `500`: Internal Server Error

---

## Rate Limits

- **OTP Requests**: 5 per hour per email
- **API Calls**: 100 per minute per IP (future)
- **LLM Tokens**: 1M per month (monitored)

## Interactive API Documentation

FastAPI provides interactive Swagger UI:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

Try out endpoints directly from the browser!

---

**Version**: 1.0  
**Last Updated**: November 2025

