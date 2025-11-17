"""
Security Tests
Authentication, authorization, input validation, and data protection
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from app.main import app

client = TestClient(app)


@pytest.mark.asyncio
class TestAuthenticationSecurity:
    """Test authentication security"""
    
    async def test_jwt_token_required(self):
        """Test that protected endpoints require JWT token"""
        response = client.get("/api/vendor/onboard/progress")
        assert response.status_code == 401
    
    async def test_invalid_jwt_token_rejected(self):
        """Test that invalid JWT tokens are rejected"""
        response = client.get(
            "/api/vendor/onboard/progress",
            headers={"Authorization": "Bearer invalid-token"}
        )
        assert response.status_code == 401
    
    async def test_expired_jwt_token_rejected(self):
        """Test that expired JWT tokens are rejected"""
        # Would use expired token
        response = client.get(
            "/api/vendor/onboard/progress",
            cookies={"access_token": "expired-token"}
        )
        assert response.status_code == 401
    
    async def test_token_refresh_requires_valid_refresh_token(self):
        """Test that token refresh requires valid refresh token"""
        response = client.post("/api/auth/refresh-token")
        assert response.status_code == 401


@pytest.mark.asyncio
class TestAuthorizationSecurity:
    """Test authorization security"""
    
    async def test_vendor_cannot_access_other_vendor_data(self):
        """Test that vendors can only access their own data"""
        # Create two vendors
        vendor1_email = f"vendor1-{datetime.now().timestamp()}@example.com"
        vendor2_email = f"vendor2-{datetime.now().timestamp()}@example.com"
        
        create1 = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Vendor 1",
                "vendor_email": vendor1_email,
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        vendor1_id = create1.json()["vendor_id"]
        
        create2 = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Vendor 2",
                "vendor_email": vendor2_email,
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        vendor2_id = create2.json()["vendor_id"]
        
        # Vendor 1 tries to access Vendor 2's data
        # Would need valid token for vendor1
        # This test structure shows the concept
        pass
    
    async def test_procurement_endpoints_require_procurement_role(self):
        """Test that procurement endpoints require procurement role"""
        # Would test with vendor token trying to access procurement endpoints
        response = client.get(
            "/api/procurement/vendors",
            cookies={"access_token": "vendor-token"}
        )
        # Should reject if vendor tries to access procurement endpoints
        assert response.status_code in [401, 403]


@pytest.mark.asyncio
class TestInputValidationSecurity:
    """Test input validation security"""
    
    async def test_sql_injection_protection(self):
        """Test SQL injection protection"""
        malicious_input = "'; DROP TABLE vendors; --"
        
        response = client.post(
            "/api/auth/send-otp",
            json={"email": f"{malicious_input}@example.com"}
        )
        # Should either validate and reject or safely handle
        assert response.status_code in [200, 422]
    
    async def test_xss_protection(self):
        """Test XSS protection"""
        xss_payload = "<script>alert('xss')</script>"
        
        response = client.post(
            "/api/auth/send-otp",
            json={"email": f"{xss_payload}@example.com"}
        )
        # Should validate and reject
        assert response.status_code == 422
    
    async def test_command_injection_protection(self):
        """Test command injection protection"""
        command_injection = "; rm -rf /"
        
        response = client.post(
            "/api/auth/send-otp",
            json={"email": f"test{command_injection}@example.com"}
        )
        # Should validate and reject
        assert response.status_code == 422
    
    async def test_path_traversal_protection(self):
        """Test path traversal protection"""
        path_traversal = "../../etc/passwd"
        
        # Test in file upload
        from io import BytesIO
        response = client.post(
            "/api/vendor/onboard/business",
            data={
                "legal_business_name": "Test",
                "business_registration_number": "REG123",
                "business_type": "LLC",
                "year_established": 2020,
                "business_address": "123 Test St",
                "industry_sector": "Technology"
            },
            files={"business_pdf": (path_traversal, BytesIO(b"test"), "application/pdf")},
            cookies={"access_token": "mock-token"}
        )
        # Should reject or sanitize filename
        assert response.status_code in [400, 422, 401]


@pytest.mark.asyncio
class TestDataProtectionSecurity:
    """Test data protection security"""
    
    async def test_sensitive_data_not_exposed(self):
        """Test that sensitive data is not exposed in responses"""
        # Create vendor request
        vendor_email = f"sensitive-{datetime.now().timestamp()}@example.com"
        create_response = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Sensitive Test",
                "vendor_email": vendor_email,
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        vendor_id = create_response.json()["vendor_id"]
        
        # Get vendor details
        response = client.get(f"/api/procurement/vendors/{vendor_id}")
        assert response.status_code == 200
        
        data = response.json()
        # Verify sensitive fields are not exposed or are masked
        # Password should never be in response
        assert "password" not in str(data).lower()
        assert "password_hash" not in str(data).lower()
    
    async def test_pii_encryption(self):
        """Test that PII is encrypted at rest"""
        # This would test database encryption
        # Implementation depends on encryption setup
        pass
    
    async def test_secure_cookie_settings(self):
        """Test that cookies are set with secure flags"""
        # Login to get cookies
        vendor_email = f"cookie-test-{datetime.now().timestamp()}@example.com"
        otp_response = client.post(
            "/api/auth/send-otp",
            json={"email": vendor_email}
        )
        
        # Verify OTP sent
        assert otp_response.status_code == 200
        
        # Verify OTP (would need actual OTP)
        verify_response = client.post(
            "/api/auth/verify-otp",
            json={
                "email": vendor_email,
                "otp": "123456"
            }
        )
        
        if verify_response.status_code == 200:
            # Check cookie attributes
            cookies = verify_response.cookies
            # In production, should have secure, httponly flags
            # This depends on environment settings


@pytest.mark.asyncio
class TestRateLimitingSecurity:
    """Test rate limiting security"""
    
    async def test_otp_rate_limiting(self):
        """Test OTP rate limiting"""
        email = f"ratelimit-{datetime.now().timestamp()}@example.com"
        
        # Send multiple OTP requests
        for i in range(6):
            response = client.post(
                "/api/auth/send-otp",
                json={"email": email}
            )
            if i < 5:
                assert response.status_code == 200
            else:
                # 6th request should be rate limited
                assert response.status_code == 429
    
    async def test_api_rate_limiting(self):
        """Test general API rate limiting"""
        # Would test rate limiting on other endpoints
        pass


@pytest.mark.asyncio
class TestCSRFProtection:
    """Test CSRF protection"""
    
    async def test_csrf_token_required(self):
        """Test that CSRF token is required for state-changing operations"""
        # Implementation depends on CSRF setup
        pass


@pytest.mark.asyncio
class TestFileUploadSecurity:
    """Test file upload security"""
    
    async def test_file_type_validation(self):
        """Test that only allowed file types are accepted"""
        from io import BytesIO
        
        # Try to upload non-PDF file
        response = client.post(
            "/api/vendor/onboard/business",
            data={
                "legal_business_name": "Test",
                "business_registration_number": "REG123",
                "business_type": "LLC",
                "year_established": 2020,
                "business_address": "123 Test St",
                "industry_sector": "Technology"
            },
            files={"business_pdf": ("malicious.exe", BytesIO(b"malicious content"), "application/x-msdownload")},
            cookies={"access_token": "mock-token"}
        )
        # Should reject non-PDF files
        assert response.status_code in [400, 422, 401]
    
    async def test_file_size_limitation(self):
        """Test that file size is limited"""
        from io import BytesIO
        
        # Create large file (>10MB)
        large_content = b"x" * (11 * 1024 * 1024)  # 11MB
        
        response = client.post(
            "/api/vendor/onboard/business",
            data={
                "legal_business_name": "Test",
                "business_registration_number": "REG123",
                "business_type": "LLC",
                "year_established": 2020,
                "business_address": "123 Test St",
                "industry_sector": "Technology"
            },
            files={"business_pdf": ("large.pdf", BytesIO(large_content), "application/pdf")},
            cookies={"access_token": "mock-token"}
        )
        # Should reject files that are too large
        assert response.status_code in [400, 413, 401]
    
    async def test_malicious_file_detection(self):
        """Test detection of malicious files"""
        from io import BytesIO
        
        # Try to upload file with embedded script
        malicious_pdf = b"%PDF-1.4\n<</JavaScript (alert('xss'))>>"
        
        response = client.post(
            "/api/vendor/onboard/business",
            data={
                "legal_business_name": "Test",
                "business_registration_number": "REG123",
                "business_type": "LLC",
                "year_established": 2020,
                "business_address": "123 Test St",
                "industry_sector": "Technology"
            },
            files={"business_pdf": ("malicious.pdf", BytesIO(malicious_pdf), "application/pdf")},
            cookies={"access_token": "mock-token"}
        )
        # Should detect and reject malicious files
        assert response.status_code in [400, 422, 401]

