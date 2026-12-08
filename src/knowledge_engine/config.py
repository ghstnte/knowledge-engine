"""Settings read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Telegram values loaded from the environment."""

    telegram_webhook_secret: str
    telegram_allowed_user_id: int


def load_settings():
    """Read the webhook secret and the one allowed Telegram user id."""
    return Settings(
        telegram_webhook_secret=os.environ["TELEGRAM_WEBHOOK_SECRET"],
        telegram_allowed_user_id=int(os.environ["TELEGRAM_ALLOWED_USER_ID"]),
    )
