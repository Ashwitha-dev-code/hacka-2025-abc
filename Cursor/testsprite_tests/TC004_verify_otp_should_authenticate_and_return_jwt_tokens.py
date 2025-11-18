import requests
import time

BASE_URL = "http://localhost:8001"
TIMEOUT = 30


def verify_otp_should_authenticate_and_return_jwt_tokens():
    session = requests.Session()
    email = "testvendor@example.com"
    onboarding_token = None
    otp = None
    vendor_id = None

    try:
        # Step 1: Create a new vendor onboarding request to get onboarding_token and vendor_id
        vendor_request_payload = {
            "vendor_name": "Test Vendor Inc",
            "vendor_email": email,
            "contact_person": "Test Contact",
            "contact_number": "1234567890",
            "vendor_category": "IT Services",
            "remarks": "Automated test onboarding request"
        }
        create_resp = session.post(
            f"{BASE_URL}/api/procurement/vendor-request",
            json=vendor_request_payload,
            timeout=TIMEOUT
        )
        assert create_resp.status_code == 201, f"Expected 201 Created but got {create_resp.status_code}"
        create_data = create_resp.json()
        vendor_id = create_data.get("vendor_id")
        # API returns onboarding_link, extract token from link if needed
        onboarding_link = create_data.get("onboarding_link")
        if onboarding_link:
            # Extract token from link format: http://localhost:3000/vendor/onboard/{token}
            onboarding_token = onboarding_link.split("/")[-1] if "/" in onboarding_link else None
        else:
            onboarding_token = create_data.get("onboarding_token")
        assert vendor_id, "vendor_id missing in response"
        assert onboarding_token or onboarding_link, "onboarding_token or onboarding_link missing in response"

        # Step 2: Send OTP to the vendor email using onboarding_token
        send_otp_payload = {
            "email": email,
            "onboarding_token": onboarding_token
        }
        send_otp_resp = session.post(
            f"{BASE_URL}/api/auth/send-otp",
            json=send_otp_payload,
            timeout=TIMEOUT
        )
        assert send_otp_resp.status_code == 200, f"Expected 200 OK from send-otp but got {send_otp_resp.status_code}"
        send_otp_data = send_otp_resp.json()
        assert send_otp_data.get("success") is True, "OTP send was not successful"
        assert send_otp_data.get("email") == email, "Returned email does not match"

        # NOTE: In real test environment, OTP would be delivered via email.
        # For testing, assume OTP retrieval via a test hook or mock.
        # We'll simulate waiting and retrieving OTP via a test API or mock here.
        # For demonstration, we simulate OTP retrieval with a retry pattern.

        # Dummy function placeholder to fetch OTP from a test hook or DB - to be replaced in real env
        def fetch_otp_for_email(email_address):
            # This should be implemented in real test env to query test email inbox or DB.
            # Here, we'll raise Exception to indicate manual OTP fetch required.
            # For demonstration purposes only - replace with actual OTP retrieval logic.
            # For now, return None to simulate retry logic.
            return None

        retries = 10
        wait_seconds = 1
        for _ in range(retries):
            otp = fetch_otp_for_email(email)
            if otp:
                break
            time.sleep(wait_seconds)

        assert otp is not None, "OTP could not be retrieved for email within retry limit"

        # Step 3: Verify OTP at /api/auth/verify-otp with email, otp and onboarding_token
        verify_otp_payload = {
            "email": email,
            "otp": otp,
            "onboarding_token": onboarding_token
        }
        verify_resp = session.post(
            f"{BASE_URL}/api/auth/verify-otp",
            json=verify_otp_payload,
            timeout=TIMEOUT
        )
        assert verify_resp.status_code == 200, f"Expected 200 OK from verify-otp but got {verify_resp.status_code}"
        verify_data = verify_resp.json()

        # Validate response fields
        assert verify_data.get("success") is True, "OTP verification not successful"
        assert "access_token" in verify_data and isinstance(verify_data["access_token"], str) and verify_data["access_token"], "Access token missing or invalid"
        assert "refresh_token" in verify_data and isinstance(verify_data["refresh_token"], str) and verify_data["refresh_token"], "Refresh token missing or invalid"
        assert verify_data.get("vendor_id") == vendor_id, "Vendor ID in response does not match created vendor"
        assert verify_data.get("vendor_email") == email, "Vendor email in response does not match"

    finally:
        # Cleanup: Delete the created vendor to keep environment clean if API available
        if vendor_id:
            try:
                delete_resp = session.delete(
                    f"{BASE_URL}/api/procurement/vendors/{vendor_id}",
                    timeout=TIMEOUT
                )
                # The delete endpoint is not documented in PRD, so if 404 or not implemented, ignore
            except Exception:
                pass
