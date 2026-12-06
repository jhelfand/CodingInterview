# Rehearsal B: BUILD-WITH-CLAUDE-CODE.md Phases 1–2 (headless)

Env: Claude Code 2.1.337, model claude-opus-5-5, Python 3.13.18, system pip 24.0 (root, no venv, not PEP-668-locked).
Kit: `jhelfand/CodingInterview@kit`, setup.sh -> "1 failed, 24 passed". Transcripts: /tmp/claude-0/s/091439988284/scratchpad/agentB/*.jsonl

## Phase 1
- `claude --version` -> 2.1.337. `claude mcp list` -> "No MCP servers configured." (as expected)
- Explore prompt (plan mode): 18 s, 5 turns, $0.19. Used Bash cat/grep + Read; no hook block (the string "Blocked by FinTechCo" in phase1.jsonl is just Claude cat-ing the hook source).
- Answer vs CODE-WALKTHROUGH.md:
  - Correct: score() pipeline order, decision logic (R-01 decline / risk>=0.7 review / approve), rules R-01/04/09/12/17, sanctions ~10 ms, tests dirs + console tests, hook matcher list + `.env`/`customers_pii` + deny rules, skill = 5-step runbook ending in RUNBOOK.md.
  - Missing: the two-process/two-port picture (Vite 5173 proxy -> Python 8000), `api/sample_queue.py`, `api/feedback.py` decision traces, hook exit-code semantics (2 = block, 0 = allow). Lists `/api/feedback` but not `/api/feedback/summary`.
  - Extra, and a demo risk: unprompted "Problem 1: rules/engine.py:42 calls sanctions.lookup() inside the rule loop, 5 paid calls per payment". That gives away the beat-5 latency root cause before the incident beat. It also adds "Problem 2: Payment.amount is float" (true: api/score.py:16). It did NOT mention the fee bug.
  - Over 10 lines: it gave 8 numbered items, but they run to about 12 rendered lines.

## Phase 2 – plan (verbatim prompt, plan mode)
- 50 s, 6 turns, $0.30. Ran the baseline suite (1 failed / 24 passed) and checked that `mcp` was missing (`pip index versions mcp` -> 2.3.0).
- **Hook fired during planning**: the first Write of the plan file (~/.claude/plans/*.md) was blocked ("Blocked by FinTechCo security policy: access to '.env'...") because the plan text said the settings have "deny rules and a hook for `.env`". Claude reworded it ("stays clear of the paths the security hook protects") and retried successfully. Interactively the audience would see a red "Blocked" during plan mode: harmless, but confusing.
- Plan text (trimmed):
  > Before you approve: `mcp` isn't installed; Step 1 installs it with pip. Suite already has one failure (FIN-412 bug), I'll leave it.
  > New files only: empty `tools/__init__.py`, `tools/tickets_mcp/__init__.py`; `tickets.json` (id,title,type,status,reporter,created,description, severity sev2 on INC-0931); `server.py` with `FastMCP("fintechco-tickets")`, `mcp.run()`, JSON read relative to __file__, `list_tickets(status=None)` case-insensitive, `get_ticket(id)` -> `{"error":..., "available_ids":[...]}` on unknown; `requirements.txt: mcp>=1.2`; `.mcp.json` -> `python3 tools/tickets_mcp/server.py` stdio; `tests/test_tickets_mcp.py` direct calls, `pytest.importorskip("mcp")`.
  > Verify: new tests, full suite, throwaway stdio client smoke test, json.tool on .mcp.json. No commit unless asked.
- Against the requirements: all bullets met (Python/stdio/FastMCP/paths, both tools, clear error, 3 tickets with correct type/sev/reporter, .mcp.json, tests calling the functions directly, no existing files touched). Things to flag: `mcp>=1.2` would resolve to 2.x, where FastMCP no longer exists (Claude caught this during the build); extra `tools/__init__.py` and `requirements.txt` files; `importorskip` makes the tests silently SKIP on a laptop without mcp.

## Phase 2 – build (`claude -c`, acceptEdits)
- 48 s wall, 10 turns, $0.51.
- **FastMCP rename was hit and handled well.** `pip install "mcp>=1.2"` -> `Successfully installed mcp-2.3.0`, then the import check failed:
  `ModuleNotFoundError: No module named 'mcp.server.fastmcp'. This is mcp 2.x, where FastMCP was renamed to MCPServer (from mcp.server.mcpserver import MCPServer) ... or pin 'mcp<2' to keep running v1 code.`
  Claude: "mcp 2.x renamed FastMCP to `MCPServer`. You asked for FastMCP, so I'll pin to the 1.x line." -> `pip install "mcp>=1.2,<2"` -> **mcp 1.30.0** installed. requirements.txt says `mcp>=1.2,<2` with a comment, and the final summary flags the deviation from the plan. Clean recovery on the first try.
- **.mcp.json write was DENIED**: "Claude requested permissions to edit .../.mcp.json which is a sensitive file." `--allowedTools Write` + acceptEdits does not cover it. A follow-up `-c -p "Yes, approved: create .mcp.json"` with `--allowedTools "Write(.mcp.json),Edit(.mcp.json)"` was denied again. Claude refused to work around it (no shell redirect) and printed the file contents for the user. `bypassPermissions` and my own manual creation were both blocked by the session's auto-mode classifier, so **.mcp.json was never created in this rehearsal**. Interactively this is a single approval prompt: expect it on stage and say yes.
- Hook: no other firings during the build. No `os.environ`, `.venv` or `dotenv` anywhere in the transcripts. Note that the hook's substring match WOULD block `os.environ` (".environ" contains ".env"); `.venv` does not match.
- `git status`: only `?? tests/test_tickets_mcp.py`, `?? tools/`. `git diff --stat` is empty, so no existing file was touched.
- `pytest -q`: **1 failed, 37 passed** (13 new tests). The guide's comment "everything else passing" is right; the reset-demo.sh echo "Expect: 1 failed, 24 passed" is now stale.
- Data nit: ticket `created` dates were invented. INC-0931 `created: 2026-12-06` came from the system date, while the incident and deploy happened on Dec 11 (the latency log and commit). In the demo-beat answer Claude then said "Created: Today (Dec 6)", so on demo day the date will be wrong or stale.

## Verification
- `claude mcp list` -> "No MCP servers configured" (because .mcp.json is missing). With .mcp.json, a project server would show as needing approval; not testable here.
- Raw stdio JSON-RPC (initialize, initialized, tools/list, list_tickets, get_ticket FIN-999, `; sleep 3`): all OK. serverInfo `fintechco-tickets` v1.30.0; 2 tools with schemas + outputSchema; list_tickets returns 3 tickets as 3 text content blocks; get_ticket bad ID returns `{"error":"Ticket 'FIN-999' not found","available_ids":[...]}`, isError=false. The server logs "Processing request of type ..." INFO lines to stderr (harmless).
- Demo beat: `--mcp-config <scratch file with the same server entry>` worked (init: `fintechco-tickets connected, source dynamic`). In 11 s Claude ran ToolSearch (to load the deferred MCP tools), then `list_tickets {}`, then showed a 3-row table with INC-0931 as most urgent. It pointed at the incident-triage skill, said FIN-412 is "often a rounding or precision problem", and offered to triage. It also noted "the tool doesn't filter by assignee, so this is every ticket". The `enableAllProjectMcpServers` route wasn't tested because .mcp.json doesn't exist.

## Lock-in
- 22 s. Claude **created branch `add-tickets-mcp-server`** ("You were on main, so I branched first") and committed 6 files as fc0fd03. It noted .mcp.json is missing and offered a separate commit. It didn't push.
- `git tag -f demo-start` (it points at the branch HEAD) then `./reset-demo.sh`: main hard-resets to fc0fd03, so the MCP files survive. Result 1 failed, 37 passed. The leftover branch is harmless. Risk: if .mcp.json exists but is untracked, `git clean -qfd` in reset deletes it.

## Fix the guide/prompt
1. Prompt: replace "using the official `mcp` Python SDK (FastMCP)" with "using the official `mcp` Python SDK, pinned to `mcp>=1.2,<2` so `from mcp.server.fastmcp import FastMCP` works (2.x renamed it to MCPServer)". Or explicitly say "use mcp 2.x `MCPServer`". Either removes a mid-build detour.
2. Prompt: add "Use a project venv (`python3 -m venv .venv && .venv/bin/pip install 'mcp<2'`) and point `.mcp.json` at `.venv/bin/python`". A macOS Homebrew Python refuses a bare `pip install` (PEP 668), and `.venv` is safe with the hook. If you skip the venv, at least say "install with `python3 -m pip install --user`".
3. Prompt: "Use fixed `created` dates: FIN-412 Dec 9, RISK-219 Dec 8, INC-0931 Dec 11" (or "no created field"). Otherwise Claude stamps today's date.
4. Prompt: "Tests must fail, not skip, if mcp is missing" (or accept importorskip knowingly).
5. Guide Phase 2: add "Claude will ask permission to write `.mcp.json` (a protected config file) even in accept-edits mode: approve it." Headless/CI can't approve it at all.
6. Guide Phase 2 test expectation: "expect 1 failed, 37 passed" (with this implementation); update the `reset-demo.sh` echo to not hardcode 24.
7. Lock-in prompt: "Commit on main (no new branch), including `.mcp.json`." Then check `git ls-files .mcp.json` before tagging, so reset doesn't `git clean` it away.
8. Phase 1: warn that the architecture answer volunteers the sanctions-in-loop bug (beat-5 spoiler). For the live opener, add "Don't look for bugs" to the prompt, or run it only in rehearsal.
9. Phase 1 check: tell the presenter what to look for, because Claude omits the Vite proxy/ports and feedback traces unless asked. For example: "...entry points (including how the console reaches the API)...".
10. Hook: note that it also blocks any text containing ".env", including plan files and `os.environ`. This happened once during planning. Consider matching on path tokens (e.g. regex `(^|/)\.env\b`) or tell the presenter it may appear in plan mode.
