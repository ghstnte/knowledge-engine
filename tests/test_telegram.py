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


def watch_saves(monkeypatch):
    """Replace save_note with a recorder and return the list it fills."""
    saved = []

    def record(update):
        saved.append(update)

    monkeypatch.setattr("knowledge_engine.webhook.save_note", record)
    return saved


def test_allowed_user_with_good_secret_returns_200(monkeypatch):
    saved = watch_saves(monkeypatch)
    response = post_update(monkeypatch, ALLOWED_USER_ID, FAKE_SECRET)
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert saved == [message_from(ALLOWED_USER_ID)]


def test_bad_secret_returns_403(monkeypatch):
    saved = watch_saves(monkeypatch)
    response = post_update(monkeypatch, ALLOWED_USER_ID, "wrong-secret")
    assert response.status_code == 403
    assert saved == []


def test_missing_secret_returns_403(monkeypatch):
    saved = watch_saves(monkeypatch)
    response = post_update(monkeypatch, ALLOWED_USER_ID, None)
    assert response.status_code == 403
    assert saved == []


def test_stranger_message_is_not_saved(monkeypatch):
    saved = watch_saves(monkeypatch)
    response = post_update(monkeypatch, OTHER_USER_ID, FAKE_SECRET)
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert saved == []


def test_save_note_writes_no_file(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    from knowledge_engine.webhook import save_note

    save_note(message_from(ALLOWED_USER_ID))
    assert list(tmp_path.iterdir()) == []
