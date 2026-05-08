import pytest
from fastapi.testclient import TestClient
from api.app import app
import os
from unittest.mock import patch, MagicMock

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

@patch("api.app.workflow_app.invoke")
def test_generate_tests_endpoint(mock_invoke):
    # Mocking the langgraph workflow response
    mock_invoke.return_value = {
        "generated_scenarios": [{"scenario_id": "TC001", "title": "Test Login"}],
        "generated_test_code": {"test_login.py": "def test_login(): pass"},
        "pytest_output": "1 passed in 0.01s",
        "failure_summary": "All tests passed successfully."
    }

    response = client.post("/generate-tests", json={"user_story": "As a user, I should be able to log in."})
    assert response.status_code == 200
    data = response.json()
    assert data["scenarios"] is not None
    assert "test_login.py" in data["generated_files"]
