"""POST /telegram/webhook checks the secret header and the sender."""

from fastapi.testclient import TestClient

from knowledge_engine.app import app

FAKE_SECRET = "test-webhook-secret"
ALLOWED_USER_ID = 1001
OTHER_USER_ID = 2002
SECRET_HEADER = "X-Telegram-Bot-Api-Secret-Token"


def message_from(user_id):
    """Build a synthetic Telegram update. The ids and the name are fake."""
    return {
        "update_id": 1,
        "message": {
            "message_id": 10,
            "from": {"id": user_id, "is_bot": False, "first_name": "Ada"},
            "chat": {"id": user_id, "type": "private"},
            "date": 1700000000,
            "text": "hello from a test",
        },
    }


def post_update(monkeypatch, user_id, secret):
    """Set fake settings, then POST one update.

    secret is None when the request should omit the header.
    """
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", FAKE_SECRET)
    monkeypatch.setenv("TELEGRAM_ALLOWED_USER_ID", str(ALLOWED_USER_ID))
    headers = {}
    if secret is not None:
        headers[SECRET_HEADER] = secret
    with TestClient(app) as client:
        return client.post(
            "/telegram/webhook",
            json=message_from(user_id),
            headers=headers,
        )


def test_allowed_user_with_good_secret_returns_200(monkeypatch):
    response = post_update(monkeypatch, ALLOWED_USER_ID, FAKE_SECRET)
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_bad_secret_returns_403(monkeypatch):
    response = post_update(monkeypatch, ALLOWED_USER_ID, "wrong-secret")
    assert response.status_code == 403


def test_missing_secret_returns_403(monkeypatch):
    response = post_update(monkeypatch, ALLOWED_USER_ID, None)
    assert response.status_code == 403


def test_other_user_returns_200(monkeypatch):
    response = post_update(monkeypatch, OTHER_USER_ID, FAKE_SECRET)
    assert response.status_code == 200
    assert response.json() == {"ok": True}
