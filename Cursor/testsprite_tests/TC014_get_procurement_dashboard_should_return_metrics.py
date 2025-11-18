import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_get_procurement_dashboard_should_return_metrics():
    # Fixed: actual endpoint is /api/procurement/dashboard/metrics
    try:
        response = requests.get(
            f"{BASE_URL}/api/procurement/dashboard/metrics",
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    assert response.status_code == 200, f"Expected 200 but got {response.status_code}: {response.text}"
    
    data = response.json()
    # Dashboard should return metrics
    assert isinstance(data, dict), "Dashboard response should be a dictionary"

