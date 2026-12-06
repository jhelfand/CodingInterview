# Rehearsal notes: FinTechCo Claude Code demo

Copy this file into `demo-kit/` (outside the repo) for your real run.

## Pre-flight dry run (cloud container, Dec 6)

Run in a scratch copy of `fintechco-demo-kit.zip` before the rehearsal on the laptop.

| Check | Expected | Actual |
| --- | --- | --- |
| `python3 -m pytest -q` (Phase 0) | 1 failed, 24 passed | 1 failed, 24 passed |
| `npm test` in `console/` | 6 passed | 6 passed |
| `pip install mcp` | installs | installed **mcp 2.3.0** |
| Tickets MCP server built to the Phase 2 spec | works | works over stdio: `list_tickets` returns all 3, `get_ticket("NOPE-1")` returns a clean error |
| `python3 -m pytest -q` after Phase 2 | 1 failed, rest passing | 1 failed, 28 passed (4 new tests) |
| `claude mcp list` before restart | — | `fintechco-tickets … Pending approval (run claude to approve)` |
| Commit, `git tag -f demo-start`, `./reset-demo.sh` | MCP files survive | survive; 1 failed, 28 passed |

### Things to fix or watch before the laptop run

1. **FastMCP was renamed in mcp 2.x.** `from mcp.server.fastmcp import FastMCP` raises `ModuleNotFoundError` on mcp 2.x. The new import is `from mcp.server.mcpserver import MCPServer`. Your prompt says "FastMCP", so Claude may write v1 code that breaks on import. Either:
   - change the prompt line to: *"using the official `mcp` Python SDK (v2: `MCPServer` from `mcp.server.mcpserver`; if it's v1, `FastMCP`). Check the installed version first."*, or
   - leave it and watch whether Claude notices on its own. If it does, that's a nice moment to narrate: "it ran it, saw the error, read the migration message, fixed it."
2. **The hook blocks `os.environ`.** `block_sensitive.py` blocks any tool input containing the text `.env`, so a Write or Edit with `os.environ` gets blocked (verified: exit 2). Not needed for the tickets server, but it could fire unexpectedly in beats 3, 5 or 6. If it does, it shows the hook is strict; it doesn't mean the hook is broken.
3. **`reset-demo.sh` still prints "Expect: 1 failed, 24 passed".** After Phase 2 it's 28 passed. Update that line so you don't do a double take mid-reset.
4. **Python on the Mac:** `mcp` needs Python ≥ 3.10. Homebrew Python may refuse `pip install` with *externally-managed-environment* (PEP 668). If Claude hits that, accepting a `.venv` is fine. Then `.mcp.json` must point at `.venv/bin/python`, not `python3`, or `/mcp` shows the server as failed.
5. `.mcp.json` uses a relative path (`tools/tickets_mcp/server.py`), so always start `claude` from `fintechco-demo/`.

## Setup

- `claude --version`:
- Python / Node:
- Phase 0 test results:

## Phase 1: opener commands

| Command | What it showed | Matches expectation? |
| --- | --- | --- |
| `/model` | | |
| `/skills` | | expect incident-triage |
| `/hooks` | | expect PreToolUse block_sensitive |
| `/mcp` | | expect nothing yet |
| `/permissions` | | |

Plan-mode architecture answer vs CODE-WALKTHROUGH.md (what it got wrong):

## Phase 2: tickets MCP server

- Did the plan match the requirements?
- FastMCP / MCPServer: did it hit the v2 rename? How did it recover?
- `pip install mcp`: any prompts or errors?
- pytest result:
- `/mcp` after restart:
- "What's in my ticket queue?":

## Phase 3: beats

| Beat | Time | What Claude did differently | Line I fumbled |
| --- | --- | --- | --- |
| 1. Setup (tickets via MCP) | | | |
| 2. Engineer: understand + plan | | | |
| 3. Engineer: run + verify | | | |
| 4. Guardrail (`.env` must be blocked) | | | |
| 5. SRE (skill should auto-load; exact prompt if not) | | | |
| 6. Data science (chart in `charts/`) | | | |
| 7. Console + feedback click | | | |
| 8. Recap | | | |

Total time:
