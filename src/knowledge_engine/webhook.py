"""Decide the HTTP status for one Telegram webhook update.

This module does not call Telegram, and it does not write a file.
"""

import secrets


def secret_matches(header_value, expected):
    """Return True when header_value is exactly the expected secret."""
    if not isinstance(header_value, str):
        return False
    return secrets.compare_digest(header_value, expected)


def sender_id(update):
    """Return the user id on a message, or None when there is no sender."""
    message = update.get("message")
    if not isinstance(message, dict):
        return None
    sender = message.get("from")
    if not isinstance(sender, dict):
        return None
    user_id = sender.get("id")
    if not isinstance(user_id, int):
        return None
    return user_id


def save_note(update):
    """Accept the allowed user's message. Writes no file yet."""


def webhook_status(header_value, update, settings):
    """Return 403 for a bad secret, and 200 after the sender is checked.

    A stranger gets 200 and save_note is not called, so that message
    is not saved. The allowed user also gets 200, and save_note runs
    for that user only. Telegram retries when the status is not 200.
    """
    if not secret_matches(header_value, settings.telegram_webhook_secret):
        return 403
    if sender_id(update) != settings.telegram_allowed_user_id:
        return 200
    save_note(update)
    return 200
