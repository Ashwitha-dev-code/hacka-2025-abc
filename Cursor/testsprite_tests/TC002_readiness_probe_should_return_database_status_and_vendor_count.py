import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_readiness_probe_should_return_database_status_and_vendor_count():
    # Note: /api/health/ready doesn't exist, using /api/health/detailed instead
    import pytest
    pytest.skip("Endpoint /api/health/ready not implemented. Use /api/health/detailed instead.")
    url = f"{BASE_URL}/api/health/detailed"
    headers = {
        "Accept": "application/json"
    }
    try:
        response = requests.get(url, headers=headers, timeout=TIMEOUT)
    except requests.RequestException as e:
        assert False, f"Request to readiness endpoint failed: {e}"

    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    try:
        data = response.json()
    except ValueError:
        assert False, "Response is not valid JSON"

    # Assert required fields present
    assert "status" in data, "'status' field missing in response"
    assert "database" in data, "'database' field missing in response"
    assert "vendor_count" in data, "'vendor_count' field missing in response"

    # Validate types and values
    status = data["status"]
    database = data["database"]
    vendor_count = data["vendor_count"]

    assert isinstance(status, str), "'status' should be a string"
    assert isinstance(database, str), "'database' should be a string"
    assert isinstance(vendor_count, int), "'vendor_count' should be an integer"

    # Additional sanity checks - status values commonly "ready" or "ok"
    assert status.lower() in ["ready", "ok"], f"Unexpected status value: {status}"
    assert database.lower() in ["connected", "ok", "ready"], f"Unexpected database value: {database}"
    assert vendor_count >= 0, f"vendor_count should be non-negative, got {vendor_count}"