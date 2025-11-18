# Missing Endpoints Analysis

## Current Test Coverage

**Total Backend Endpoints Found:** 41+ endpoints across 6 routers

### Tested Endpoints (20 tests)
1. ✅ `/api/health` - TC001
2. ⚠️ `/api/health/ready` - TC002 (skipped - endpoint doesn't exist)
3. ✅ `/api/auth/send-otp` - TC003
4. ✅ `/api/auth/verify-otp` - TC004
5. ⚠️ `/api/auth/set-password` - TC005 (skipped - needs setup)
6. ✅ `/api/auth/login-password` - TC006
7. ✅ `/api/procurement/vendor-request` - TC007
8. ✅ `/api/procurement/vendors` - TC008
9. ✅ `/api/vendor/onboard/business` - TC009
10. ✅ `/api/vendor/onboard/compliance` - TC010
11. ✅ `/api/vendor/onboard/contact` - TC011
12. ✅ `/api/vendor/onboard/banking` - TC012
13. ✅ `/api/procurement/vendors/{id}` - TC013
14. ✅ `/api/procurement/dashboard/metrics` - TC014
15. ✅ `/api/procurement/followups` - TC015
16. ✅ `/api/health/agents` - TC016
17. ✅ `/api/chatbot/chat` - TC017
18. ✅ `/api/metrics/performance` - TC018
19. ✅ `/api/auth/refresh-token` - TC019
20. ✅ `/api/auth/logout` - TC020

## Missing Endpoint Tests

### Health Router (3 endpoints)
- ✅ `/api/health` - TC001
- ✅ `/api/health/agents` - TC016
- ✅ `/api/health/detailed` - **MISSING** (exists but not tested)
- ⚠️ `/api/health/ready` - TC002 (endpoint doesn't exist in backend)

### Auth Router (6 endpoints)
- ✅ `/api/auth/send-otp` - TC003
- ✅ `/api/auth/verify-otp` - TC004
- ⚠️ `/api/auth/set-password` - TC005 (skipped)
- ✅ `/api/auth/login-password` - TC006
- ✅ `/api/auth/refresh-token` - TC019
- ✅ `/api/auth/logout` - TC020
- ❌ `/api/auth/login-otp` - **MISSING** (alternative login method)

### Procurement Router (9 endpoints)
- ✅ `/api/procurement/vendor-request` - TC007
- ✅ `/api/procurement/vendors` - TC008
- ✅ `/api/procurement/vendors/{id}` - TC013
- ✅ `/api/procurement/dashboard/metrics` - TC014
- ✅ `/api/procurement/followups` - TC015
- ❌ `/api/procurement/vendors/{id}/validate` - **MISSING**
- ❌ `/api/procurement/vendors/{id}/export` - **MISSING**
- ❌ `/api/procurement/vendors/{id}/activity` - **MISSING**
- ❌ `/api/procurement/vendors/{id}` (PUT) - **MISSING** (update vendor)

### Vendor Router (11 endpoints)
- ✅ `/api/vendor/onboard/business` - TC009
- ✅ `/api/vendor/onboard/compliance` - TC010
- ✅ `/api/vendor/onboard/contact` - TC011
- ✅ `/api/vendor/onboard/banking` - TC012
- ❌ `/api/vendor/submission` - **MISSING**
- ❌ `/api/vendor/validate` - **MISSING**
- ❌ `/api/vendor/export` - **MISSING**
- ❌ `/api/vendor/resend-verification` - **MISSING**
- ❌ `/api/vendor/onboard/{token}` (GET) - **MISSING** (get onboarding status)
- ❌ `/api/vendor/onboard/{token}/complete` - **MISSING**
- ❌ `/api/vendor/onboard/{token}/submit` - **MISSING**

### Followups Router (4 endpoints)
- ✅ `/api/procurement/followups` - TC015 (list)
- ❌ `/api/procurement/followups/{id}` (GET) - **MISSING**
- ❌ `/api/procurement/followups` (POST) - **MISSING** (create manual)
- ❌ `/api/procurement/followups/{id}/approve` (PUT) - **MISSING**

### Chatbot Router (4 endpoints)
- ✅ `/api/chatbot/chat` - TC017
- ❌ `/api/chatbot/chat/stream` - **MISSING**
- ❌ `/api/chatbot/chat/sessions/{id}` - **MISSING**
- ❌ `/api/chatbot/chat/health` - **MISSING**

### Metrics Router (4 endpoints)
- ✅ `/api/metrics/performance` - TC018
- ❌ `/api/metrics/llm-costs` - **MISSING**
- ❌ `/api/metrics/memory-usage` - **MISSING**
- ❌ `/api/metrics/aggregated` - **MISSING**

## Summary

- **Total Endpoints:** ~41 endpoints
- **Tested:** 20 endpoints (48%)
- **Missing Tests:** ~21 endpoints (52%)
- **Skipped:** 2 endpoints (need setup or don't exist)

## Priority Missing Tests

### High Priority
1. `/api/health/detailed` - Health check endpoint
2. `/api/procurement/vendors/{id}/validate` - Core validation functionality
3. `/api/procurement/vendors/{id}/export` - Export functionality
4. `/api/vendor/submission` - Vendor submission summary
5. `/api/vendor/validate` - Vendor validation
6. `/api/chatbot/chat/stream` - Streaming chat endpoint

### Medium Priority
7. `/api/procurement/vendors/{id}/activity` - Activity tracking
8. `/api/vendor/export` - Vendor export
9. `/api/vendor/resend-verification` - Resend verification
10. `/api/procurement/followups` (POST) - Create followup
11. `/api/procurement/followups/{id}/approve` - Approve followup
12. `/api/metrics/llm-costs` - LLM cost metrics
13. `/api/metrics/memory-usage` - Memory metrics
14. `/api/metrics/aggregated` - Aggregated metrics

### Low Priority
15. `/api/auth/login-otp` - Alternative login method
16. `/api/vendor/onboard/{token}` (GET) - Get onboarding status
17. `/api/vendor/onboard/{token}/complete` - Complete onboarding
18. `/api/vendor/onboard/{token}/submit` - Submit onboarding
19. `/api/procurement/vendors/{id}` (PUT) - Update vendor
20. `/api/procurement/followups/{id}` (GET) - Get followup details
21. `/api/chatbot/chat/sessions/{id}` - Chat session details
22. `/api/chatbot/chat/health` - Chatbot health check

## Recommendations

1. **Create tests for high-priority endpoints** first
2. **Use TestSprite MCP tools** to generate test cases for missing endpoints
3. **Update test plan** to include all 41 endpoints
4. **Aim for 85%+ coverage** (currently 48%)

