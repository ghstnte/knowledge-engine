# Agent rules

The owner of this repo is learning and must be able to explain every line. Write code a beginner can read out loud.

## Small pull requests

Each pull request does one thing. Aim for about 150 changed lines or fewer, excluding lockfiles.

## Tests first

Add or update a failing test that describes the behavior before the implementation.

## Pull request description

Every pull request description has these sections:

- **Why** — the problem or goal
- **What changed** — the files and the behavior
- **How it works** — a plain-language walkthrough of each new file and function
- **Proof** — the exact commands run and their output
- **What to learn from this** — the idea a reader should take away

## Simple code

Prefer the standard library. Add a dependency only when the ticket asks for it, or when the standard library cannot do the job. Skip clever abstractions.

## No secrets

This repo is public. Never commit secrets, tokens, `.env` files, or real Obsidian vault notes. Tests use synthetic sample notes only. `.env.example` lists names with empty values.

## One core package

All logic lives in the `knowledge_engine` package. The Telegram bot, `ke` CLI, and MCP server stay thin front ends over that package.

## No containers unless asked

Do not add Docker, docker-compose, or dev containers unless the ticket asks.
