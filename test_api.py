from main import app
from fastapi.testclient import TestClient
from datetime import datetime

client = TestClient(app)

def test_analyze():
    response = client.get("/v1/analyze?dob=199001011430&gender=male")
    print("Analyze Response:", response.json())
    assert response.status_code == 200
    data = response.json()["data"]
    assert "pillars" in data
    assert "daeun" in data
    assert "analysis" in data

def test_fortune():
    response = client.get("/v1/fortune/today?day_master=甲")
    print("Fortune Response:", response.json())
    assert response.status_code == 200
    data = response.json()["data"]
    assert "summary" in data

if __name__ == "__main__":
    test_analyze()
    test_fortune()
    print("Tests passed locally!")
