"""Testes da integração do modelo com a API Flask."""
import pytest

from app import create_app

VALID_PATIENT = {
    "Age": 35, "SystolicBP": 150, "DiastolicBP": 100,
    "BS": 15.0, "BodyTemp": 98.0, "HeartRate": 88,
}


@pytest.fixture(scope="module")
def client():
    return create_app().test_client()


def test_predict_returns_known_class(client):
    response = client.post("/predict", json=VALID_PATIENT)
    assert response.status_code == 200
    assert response.get_json()["risk"] in {"low risk", "mid risk", "high risk"}


def test_predict_rejects_missing_field(client):
    payload = {k: v for k, v in VALID_PATIENT.items() if k != "BS"}
    response = client.post("/predict", json=payload)
    assert response.status_code == 400


def test_predict_rejects_out_of_range_value(client):
    response = client.post("/predict", json={**VALID_PATIENT, "HeartRate": 7})
    assert response.status_code == 400


def test_front_end_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Maternal Health Risk Triage" in response.data
