# 002: All logic lives in the core package; front ends stay thin

Date: 2026-12-24
Status: Accepted

## Context

The project has three ways in:

- a Telegram bot (the FastAPI webhook in `app.py`)
- a `ke` command-line tool
- an MCP server for Claude Code and Cursor

All three do the same jobs: save a note to the vault, search notes,
and ask a question over them. If each front end had its own copy of
that logic, the copies would drift apart. A bug fixed in the bot would
still be there in the CLI. Tests would have to be written three times.

The repo owner is learning and must be able to explain every line, so
there should be one place to read for each behavior.

## Decision

All behavior lives in the `knowledge_engine` package under
`src/knowledge_engine/`. AGENTS.md states this as a rule.

A front end only does three things:

1. Read input in its own format (a Telegram update, CLI arguments,
   an MCP tool call).
2. Call a function in the core package.
3. Turn the result into its own output (a Telegram reply, text or
   `--json`, an MCP tool result).

For example, `app.py` reads the webhook header and the update, then
calls `webhook_status` in `webhook.py`. The check itself is in
`webhook.py`, and `webhook.py` knows nothing about HTTP.

Later steps follow the same rule: `ke add` (issue #19), `ke search`
and `ke ask` (issue #20), and the MCP tools (issues #23 and #25) call
the same save, search, and ask functions the bot uses.

## Consequences

- Each behavior is tested once, in the core package, without starting
  a web server, a CLI, or an MCP client.
- A fix in the core reaches all three front ends at once.
- Front-end tests stay small: they check that input is passed through
  and output is shaped right.
- A new front end is cheap to add, as long as it does not grow its own
  logic. Reviews should reject logic that lands in a front end.
- Core modules such as `webhook.py` do not import FastAPI, so they
  stay easy to call from any front end.
