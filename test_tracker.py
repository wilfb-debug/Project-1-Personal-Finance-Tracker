import os
from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient

# Mock Firestore before importing app so tests never touch live GCP resources
with patch("google.cloud.firestore.Client", return_value=MagicMock()):
    import app as app_module

client = TestClient(app_module.app)
TEST_KEY = "unit-test-secret-key"


@pytest.fixture(autouse=True)
def set_test_api_key(monkeypatch):
    monkeypatch.setenv("FINANCE_API_KEY", TEST_KEY)


def test_root_is_public():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Finance Tracker API!"}


def test_missing_api_key_returns_401():
    response = client.get("/transactions")
    assert response.status_code == 401


def test_invalid_api_key_returns_401():
    response = client.get("/transactions", headers={"X-API-Key": "wrong-key"})
    assert response.status_code == 401


def test_get_transactions_authorized():
    sample_data = [{"amount": 100.0, "category": "Food", "type": "expense", "date": "10-12-2026"}]
    with patch.object(app_module, "load_transactions", return_value=sample_data):
        response = client.get("/transactions", headers={"X-API-Key": TEST_KEY})
        assert response.status_code == 200
        assert response.json() == {"transactions": sample_data}


def test_add_transaction_and_summary():
    store = []

    def mock_load():
        return list(store)

    def mock_save(tx_list):
        store.clear()
        store.extend(tx_list)

    with patch.object(app_module, "load_transactions", side_effect=mock_load), \
         patch.object(app_module, "save_transactions", side_effect=mock_save):
        client.post(
            "/transactions",
            headers={"X-API-Key": TEST_KEY},
            json={"amount": 2000.0, "category": "Salary", "type": "income", "date": "01-12-2026"},
        )
        client.post(
            "/transactions",
            headers={"X-API-Key": TEST_KEY},
            json={"amount": 350.0, "category": "Rent", "type": "expense", "date": "05-12-2026"},
        )

        summary = client.get("/summary", headers={"X-API-Key": TEST_KEY})
        assert summary.status_code == 200
        assert summary.json() == {
            "total_income": 2000.0,
            "total_expense": 350.0,
            "balance": 1650.0,
        }


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "finance-tracker-api"}
