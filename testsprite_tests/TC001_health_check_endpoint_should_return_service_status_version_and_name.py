import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_health_check_endpoint_should_return_service_status_version_and_name():
    url = f"{BASE_URL}/api/health"
    headers = {
        "Accept": "application/json"
    }
    try:
        response = requests.get(url, headers=headers, timeout=TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as e:
        assert False, f"Request to {url} failed: {e}"

    assert response.status_code == 200, f"Expected status code 200 but got {response.status_code}"

    try:
        data = response.json()
    except ValueError:
        assert False, "Response content is not valid JSON"

    assert isinstance(data, dict), "Response JSON is not an object"
    assert "status" in data, "Response JSON does not contain 'status'"
    assert "service" in data, "Response JSON does not contain 'service'"
    assert "version" in data, "Response JSON does not contain 'version'"

    assert isinstance(data["status"], str) and data["status"], "'status' must be a non-empty string"
    assert isinstance(data["service"], str) and data["service"], "'service' must be a non-empty string"
    assert isinstance(data["version"], str) and data["version"], "'version' must be a non-empty string"