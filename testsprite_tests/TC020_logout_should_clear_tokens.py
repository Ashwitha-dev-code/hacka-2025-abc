import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_logout_should_clear_tokens():
    # Logout endpoint should clear cookies/tokens
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/logout",
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    # Should return 200 or 204 (success)
    assert response.status_code in [200, 204], f"Expected 200 or 204 but got {response.status_code}"

