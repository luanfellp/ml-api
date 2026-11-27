from fastapi.testclient import TestClient

from app import app

client = TestClient(app)

VALID = {
    "sepal_length": 5.1,
    "sepal_width": 3.5,
    "petal_length": 1.4,
    "petal_width": 0.2,
}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_predict_valid():
    r = client.post("/predict", json=VALID)
    assert r.status_code == 200
    assert r.json()["species"] == "setosa"


def test_predict_invalid():
    r = client.post("/predict", json={**VALID, "sepal_length": -1})
    assert r.status_code == 422
