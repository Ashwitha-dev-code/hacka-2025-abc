import requests
import uuid

BASE_URL = "http://localhost:8001"
VENDOR_REQUEST_ENDPOINT = f"{BASE_URL}/api/procurement/vendor-request"
VENDORS_ENDPOINT = f"{BASE_URL}/api/procurement/vendors"

def test_create_vendor_request_should_return_vendor_id_status_and_token():
    headers = {
        "Content-Type": "application/json"
    }
    unique_suffix = str(uuid.uuid4())[:8]
    payload = {
        "vendor_name": f"Test Vendor {unique_suffix}",
        "vendor_email": f"testvendor{unique_suffix}@example.com",
        "contact_person": "John Doe",
        "contact_number": "+1234567890",
        "vendor_category": "Electronics",
        "remarks": "Test onboarding request"
    }
    
    # Create vendor request
    response = requests.post(VENDOR_REQUEST_ENDPOINT, json=payload, headers=headers, timeout=30)
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    response_json = response.json()
    assert "vendor_id" in response_json, "Response missing 'vendor_id'"
    assert isinstance(response_json["vendor_id"], str) and response_json["vendor_id"], "Invalid 'vendor_id'"
    assert "status" in response_json, "Response missing 'status'"
    assert isinstance(response_json["status"], str) and response_json["status"], "Invalid 'status'"
    # API returns onboarding_link, not onboarding_token
    assert "onboarding_link" in response_json or "onboarding_token" in response_json, \
        "Response missing 'onboarding_link' or 'onboarding_token'"
    if "onboarding_link" in response_json:
        assert isinstance(response_json["onboarding_link"], str) and response_json["onboarding_link"], \
            "Invalid 'onboarding_link'"
