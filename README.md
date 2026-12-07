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

## Secrets

This repository is public. Never commit secrets, tokens, `.env`, or real Obsidian vault notes. Tests use synthetic sample notes only.

## Pull requests

Keep each pull request small enough to explain line by line. See [AGENTS.md](AGENTS.md).

## License

[MIT](LICENSE).
