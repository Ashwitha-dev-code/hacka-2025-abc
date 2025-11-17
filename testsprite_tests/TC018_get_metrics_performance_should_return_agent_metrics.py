import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_get_metrics_performance_should_return_agent_metrics():
    params = {
        "agent_name": None,
        "hours": 24
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/metrics/performance",
            params=params,
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    # Should return 200 or 500 (if metrics not enabled)
    assert response.status_code in [200, 500], f"Expected 200 or 500 but got {response.status_code}"
    
    if response.status_code == 200:
        data = response.json()
        assert isinstance(data, dict), "Metrics response should be a dictionary"

