import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_get_health_agents_should_return_agent_status():
    try:
        response = requests.get(
            f"{BASE_URL}/api/health/agents",
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    assert response.status_code == 200, f"Expected 200 but got {response.status_code}"
    
    data = response.json()
    assert "status" in data, "'status' missing in response"
    assert "agents" in data, "'agents' missing in response"
    assert isinstance(data["agents"], dict), "'agents' should be a dictionary"

