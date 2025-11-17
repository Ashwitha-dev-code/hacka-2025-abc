# Extended Test Plan - Comprehensive Endpoint Coverage

## Missing Endpoints to Test

### Health & Monitoring (3 missing)
1. GET `/api/health/ready` - Readiness probe with database check
2. GET `/api/health/agents` - Agent health status
3. GET `/api/health/detailed` - Detailed health check

### Authentication (2 missing)
1. POST `/api/auth/refresh-token` - Refresh JWT access token
2. POST `/api/auth/logout` - Logout and clear tokens

### Procurement (7 missing)
1. GET `/api/procurement/vendors/{vendor_id}` - Get vendor details
2. POST `/api/procurement/vendors/{vendor_id}/validate` - Validate vendor submission
3. PUT `/api/procurement/vendors/{vendor_id}` - Update vendor status
4. DELETE `/api/procurement/vendors/{vendor_id}` - Delete vendor
5. GET `/api/procurement/vendors/{vendor_id}/export` - Export vendor PDF
6. GET `/api/procurement/dashboard` - Dashboard metrics
7. GET `/api/procurement/vendors/{vendor_id}/activity` - Vendor activity timeline

### Vendor Onboarding (6 missing)
1. POST `/api/vendor/contact` - Submit contact details
2. POST `/api/vendor/banking` - Submit banking details
3. GET `/api/vendor/submission` - Get vendor submission data
4. POST `/api/vendor/validate` - Comprehensive validation
5. GET `/api/vendor/export` - Export submission PDF/JSON
6. POST `/api/vendor/resend-verification` - Resend verification email

### Follow-ups (4 missing)
1. GET `/api/followups` - List follow-ups
2. POST `/api/followups/manual` - Trigger manual follow-up
3. GET `/api/followups/{followup_id}` - Get follow-up details
4. PUT `/api/followups/{followup_id}/approve` - Approve draft follow-up

### Chatbot (4 missing)
1. POST `/api/chatbot/chat` - Send chat message
2. POST `/api/chatbot/chat/stream` - Stream chat response
3. GET `/api/chatbot/chat/sessions/{session_id}` - Get chat session
4. GET `/api/chatbot/chat/health` - Chatbot health check

### Metrics (4 missing)
1. GET `/api/metrics/performance` - Agent performance metrics
2. GET `/api/metrics/llm-costs` - LLM cost metrics
3. GET `/api/metrics/memory-usage` - Memory usage metrics
4. GET `/api/metrics/aggregated` - Aggregated metrics

## Total Additional Tests Needed: 30

## Frontend GUI Tests Needed

### Vendor Onboarding Flow
1. Multi-step wizard navigation
2. Form validation and error display
3. File upload functionality
4. Auto-save and draft recovery
5. Progress indicator
6. Success page display

### Authentication Flow
1. OTP request and verification UI
2. Password set and login UI
3. Error message display
4. Token expiration handling

### Procurement Dashboard
1. Vendor list display
2. Search and filter functionality
3. Pagination controls
4. Vendor detail modal/page
5. Export PDF functionality
6. Activity timeline display

### Chatbot Interface
1. Chat message input and send
2. Message history display
3. Streaming response display
4. Session management

