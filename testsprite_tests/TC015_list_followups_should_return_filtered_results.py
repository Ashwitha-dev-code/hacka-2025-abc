import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_list_followups_should_return_filtered_results():
    # Test with filters
    params = {
        "status_filter": "pending",
        "vendor_id": None,
        "skip": 0,
        "limit": 10
    }
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/followups",
            params=params,
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    assert response.status_code == 200, f"Expected 200 but got {response.status_code}"
    
    data = response.json()
    assert isinstance(data, list), "Response should be a list of follow-ups"

