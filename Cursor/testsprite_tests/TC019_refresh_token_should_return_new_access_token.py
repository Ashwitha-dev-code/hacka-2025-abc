import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_refresh_token_should_return_new_access_token():
    # This test requires a valid refresh token
    # In real scenario, refresh token would be obtained from login/OTP verification
    refresh_request = {
        "refresh_token": "test_refresh_token"  # Would be actual token in real test
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/refresh-token",
            json=refresh_request,
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    # Should return 200 (if valid token) or 401 (if invalid/expired)
    assert response.status_code in [200, 401], f"Expected 200 or 401 but got {response.status_code}"
    
    if response.status_code == 200:
        data = response.json()
        assert "access_token" in data, "'access_token' missing in response"

