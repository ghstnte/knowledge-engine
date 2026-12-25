# 001: Host the app on Fly.io, with Render as the fallback

Date: 2026-12-24
Status: Accepted

## Context

The Telegram bot needs a public HTTPS URL so Telegram can send
updates to `POST /telegram/webhook`. The app is one small FastAPI
process started by uvicorn. One person uses it, a few times a day,
so it sits idle most of the time.

The host should:

- run the app from a Dockerfile in this repo
- keep secrets out of the repo
- cost little or nothing while the bot is idle
- be set up from files a reviewer can read in a pull request

## Decision

Deploy to Fly.io (issue #9):

- A `Dockerfile` and a `fly.toml` live in the repo.
- One Machine only: `fly deploy --ha=false`.
- `min_machines_running = 0`, with auto-stop and auto-start, so the
  Machine stops when idle and starts again when a request arrives.
- Secrets are set with `fly secrets set` (see decision 003).
- ghstnte runs the first deploy and the Telegram `setWebhook` call
  from his desktop. The agent does not deploy.

Render is the fallback. Switch to it if Fly.io stops working for this
project, for example if deploys keep failing or the account terms no
longer fit a hobby budget.

## Consequences

- The deploy setup is two files that can be reviewed line by line.
- The first message after an idle period is slower, because the
  Machine has to start.
- Only one Machine runs, so there is no high availability. If it
  breaks, the bot is down until it is fixed.
- The Dockerfile is not tied to Fly. Moving to Render means a new
  service that builds the same Dockerfile, the same environment
  variable names from `.env.example`, and a new `setWebhook` call
  with the new URL. No code in `knowledge_engine` should change.
