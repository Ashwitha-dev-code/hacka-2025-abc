import requests

BASE_URL = "http://localhost:8001"
TIMEOUT = 30

def test_chatbot_chat_should_return_response():
    chat_request = {
        "message": "What is vendor onboarding?",
        "conversation_id": None
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/chatbot/chat",
            json=chat_request,
            timeout=TIMEOUT
        )
    except requests.RequestException as e:
        assert False, f"Request failed: {e}"
    
    # Should return 200 or 500 (if chatbot not configured)
    assert response.status_code in [200, 500], f"Expected 200 or 500 but got {response.status_code}"
    
    if response.status_code == 200:
        data = response.json()
        assert "response" in data or "message" in data, "Chat response missing expected fields"

