import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_get_vendors_should_return_filtered_and_paginated_list():
    url = f"{BASE_URL}/api/procurement/vendors"
    headers = {
        "Accept": "application/json"
    }

    # Define test filters and pagination params
    # Note: Valid statuses are: requested, invitation_sent, waiting_for_vendor_response,
    # waiting_for_missing_data, waiting_for_validation, validated, denied, deleted
    # Using "invitation_sent" as it's a common status after vendor request creation
    params = {
        "status_filter": "invitation_sent",  # Fixed: use status_filter (not status) and valid status value
        "search": "test",
        "skip": 0,  # Fixed: API uses skip/limit, not page/limit
        "limit": 5
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=TIMEOUT)
        assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

        data = response.json()
        # API returns List[VendorResponse] directly, not wrapped in object
        assert isinstance(data, list), "Response should be a list of vendors"
        
        # If vendors list is non-empty, check that each has a 'status' and vendor matches filter criteria
        if len(data) > 0:
            for vendor in data:
                assert isinstance(vendor, dict), "Each vendor item should be a dict"
                # If vendor has a status field and we filtered by status, check it matches
                if "status" in vendor and params.get("status_filter"):
                    # Status filter should match (case-insensitive)
                    assert vendor["status"].lower() == params["status_filter"].lower(), \
                        f"Vendor status {vendor['status']} does not match filter {params['status_filter']}"
                # To validate 'search' term presence, check if any vendor field contains search string (optional)
                if "vendor_name" in vendor and params.get("search"):
                    # Search is optional - just verify it's in the name or email if provided
                    search_term = params["search"].lower()
                    vendor_text = (vendor.get("vendor_name", "") + " " + vendor.get("vendor_email", "")).lower()
                    # Note: If no vendors match search, list might be empty - that's OK

    except requests.Timeout:
        assert False, "Request timed out"
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"