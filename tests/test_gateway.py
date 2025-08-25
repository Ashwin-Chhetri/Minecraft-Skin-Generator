from fastapi.testclient import TestClient
from steps.step1_prompt_gateway.app import app

client = TestClient(app)

def test_basic_normalize():
    r = client.post("/prompt/normalize", json={"prompt":"cute arctic fox with scarf and boots"})
    assert r.status_code == 200
    j = r.json()
    assert "arctic fox" in j["theme"] or j["theme"] == "arctic fox"
    assert "wool" in j["materials"] or "boots" in j["accessories"]

def test_blocked_prompt():
    r = client.post("/prompt/normalize", json={"prompt":"make me a Mario skin"})
    assert r.status_code == 400
