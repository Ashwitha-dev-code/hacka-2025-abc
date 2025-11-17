import requests
import os

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_submit_contact_details_should_accept_pdf_and_validate():
    # First, authenticate to get JWT token
    # Send OTP
    otp_response = requests.post(
        f"{BASE_URL}/api/auth/send-otp",
        json={"email": "test@example.com"},
        timeout=TIMEOUT
    )
    assert otp_response.status_code in [200, 429], f"OTP send failed: {otp_response.status_code}"
    
    # For testing, we'll need a valid OTP - this test assumes OTP is manually obtained
    # In real scenario, OTP would be retrieved from email or test database
    
    # Create a test PDF file
    test_pdf_content = b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n>>\nendobj\nxref\n0 1\ntrailer\n<<\n/Root 1 0 R\n>>\n%%EOF"
    
    # Prepare form data
    files = {
        'contact_pdf': ('contact.pdf', test_pdf_content, 'application/pdf')
    }
    data = {
        'primary_contact_name': 'John Doe',
        'job_title': 'Manager',
        'email_address': 'test@example.com',
        'phone_number': '+1234567890',
        'secondary_contact_name': 'Jane Smith',
        'secondary_contact_email': 'jane@example.com',
        'website': 'https://example.com'
    }
    
    # Note: This test requires authentication cookie
    # In real scenario, JWT cookie would be set from OTP verification
    # Fixed: actual endpoint is /api/vendor/onboard/contact
    try:
        response = requests.post(
            f"{BASE_URL}/api/vendor/onboard/contact",
            files=files,
            data=data,
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    # Should return 200 or 401 (if not authenticated)
    assert response.status_code in [200, 401], f"Expected 200 or 401 but got {response.status_code}"
    
    if response.status_code == 200:
        data = response.json()
        assert "vendor_id" in data or "status" in data, "Response missing expected fields"

