# knowledge-engine

This project will become a Telegram bot that files notes into a private Obsidian vault. Search over those notes (RAG), a `ke` command-line tool, and an MCP server come later.

## Architecture

`knowledge_engine` (`src/knowledge_engine`) is the only place behavior lives. Three front ends stay thin and call that package:

- a Telegram bot
- a `ke` CLI
- an MCP server

## Setup

Requires Python 3.12.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

`ruff check .` and `ruff format --check .` are the same checks GitHub Actions runs.

Copy `.env.example` to `.env` on your own machine when a later change needs settings. Put your own values only in `.env`.

## Deploy to Fly.io

The `Dockerfile` runs the app with uvicorn on port 8080. `fly.toml` runs one small Machine that stops when idle and starts again when a request arrives. Install [flyctl](https://fly.io/docs/flyctl/install/) and run `fly auth login` first.

1. Create the app on Fly.io without deploying it yet. Keep the existing `fly.toml` when asked:

   ```bash
   fly launch --no-deploy
   ```

2. Set each secret from `.env.example`. Replace every `<...>` with your own value, and never commit those values:

   ```bash
   fly secrets set \
     TELEGRAM_BOT_TOKEN=<TELEGRAM_BOT_TOKEN> \
     TELEGRAM_ALLOWED_USER_ID=<TELEGRAM_ALLOWED_USER_ID> \
     TELEGRAM_WEBHOOK_SECRET=<TELEGRAM_WEBHOOK_SECRET> \
     GITHUB_TOKEN=<GITHUB_TOKEN> \
     GITHUB_VAULT_REPO=<GITHUB_VAULT_REPO> \
     GROQ_API_KEY=<GROQ_API_KEY>
   ```

   One way to make a webhook secret: `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.

3. Deploy one Machine, then check that it answers:

   ```bash
   fly deploy --ha=false
   curl https://<app>.fly.dev/health
   ```

4. Tell Telegram where to send updates. Use the same webhook secret as in step 2. Telegram sends it back in the `X-Telegram-Bot-Api-Secret-Token` header, and the app rejects requests without it:

   ```bash
   curl "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/setWebhook" \
     -d url=https://<app>.fly.dev/telegram/webhook \
     -d secret_token=<TELEGRAM_WEBHOOK_SECRET>
   ```

   `curl "https://api.telegram.org/bot<TELEGRAM_BOT_TOKEN>/getWebhookInfo"` shows the webhook Telegram has saved.

## Secrets

This repository is public. Never commit secrets, tokens, `.env`, or real Obsidian vault notes. Tests use synthetic sample notes only.

## Pull requests

Keep each pull request small enough to explain line by line. See [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE).
