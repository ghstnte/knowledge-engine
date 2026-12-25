# 003: Secrets live in Fly secrets, never in git or chat

Date: 2026-12-24
Status: Accepted

## Context

This repository is public. The app needs these secrets, listed by name
in `.env.example`:

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_WEBHOOK_SECRET`
- `GITHUB_TOKEN`, to write notes to the private vault repo
- `GROQ_API_KEY`, for summaries and answers

`TELEGRAM_ALLOWED_USER_ID` and `GITHUB_VAULT_REPO` are settings, not
secrets, but they are kept out of the repo the same way.

A leaked bot token lets someone else run the bot. A leaked GitHub token
lets someone read or change the vault. Anything committed to a public
repo should be treated as leaked, even after it is deleted.

## Decision

- In production, secrets are stored only as Fly secrets
  (`fly secrets set NAME=value`). The app reads them from environment
  variables, as `config.py` does.
- On a laptop, values go in a local `.env` file. `.env` is in
  `.gitignore`.
- `.env.example` lists every name with an empty value. It is the only
  env file in git.
- `GITHUB_TOKEN` is a fine-grained token that can reach only the vault
  repo, with only the permission it needs to write notes there.
- Secret values are never pasted into issues, pull requests, commit
  messages, logs, or chats with an AI agent. ghstnte sets them himself.
- Tests use made-up values and synthetic notes, and mock every
  outside API. CI has no secrets.
- The webhook checks `X-Telegram-Bot-Api-Secret-Token` with
  `secrets.compare_digest` and only saves messages from the one allowed
  user id.

## Consequences

- Cloning the repo gives no access to anything.
- If the GitHub token leaks, the damage is limited to the vault repo.
- A new secret needs three changes: a name in `.env.example`, a
  `fly secrets set` on the desktop, and code that reads it from the
  environment.
- If a secret is ever committed or pasted somewhere, rotate it right
  away. Deleting the commit is not enough.
