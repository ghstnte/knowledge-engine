"""HTTP front end for the knowledge engine.

uvicorn loads the app object in this file as knowledge_engine.app:app.
"""

from fastapi import FastAPI, Header, HTTPException

from knowledge_engine.config import load_settings
from knowledge_engine.webhook import webhook_status

app = FastAPI()


@app.get("/health")
def health():
    """Report that the app is running."""
    return {"status": "ok"}


@app.post("/telegram/webhook")
def telegram_webhook(
    update: dict,
    secret_token: str | None = Header(
        default=None,
        alias="X-Telegram-Bot-Api-Secret-Token",
    ),
):
    """Check the Telegram secret and sender, then accept the update."""
    settings = load_settings()
    status_code = webhook_status(secret_token, update, settings)
    if status_code == 403:
        raise HTTPException(status_code=403, detail="secret does not match")
    return {"ok": True}
