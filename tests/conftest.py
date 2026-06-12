import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def recommendation_payload():
    return {
        "marketPrice": 20_000,
        "quantityKg": 10,
        "marketLocation": "Pasar Bogor",
        "predictions": [
            {"className": "Bagus", "probability": 0.8},
            {"className": "Sedang", "probability": 0.15},
            {"className": "Busuk", "probability": 0.05},
        ],
    }

