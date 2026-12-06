# Rehearsal notes: FinTechCo Claude Code demo

Copy this file into `demo-kit/` (outside the repo) for your real run.

## Pre-flight: what agents saw (Dec 6, Claude Code 2.1.337, headless)

Four agents drove the real `claude` CLI in fresh clones. Full reports and screenshots are in `preflight/`.
Headless runs can't approve plans or answer prompts, so expect more prompts live.

### Results by beat

| Beat | Result | Time | Watch out for |
| --- | --- | --- | --- |
| Phase 1 architecture | Correct | 18 s | Misses the Vite→API proxy, `sample_queue.py`, decision traces. **Volunteers the beat 5 root cause** ("sanctions lookup inside the rule loop") |
| Phase 2 MCP build | Works after self-correcting | ~100 s | Hits the FastMCP rename (mcp 2.3.0), fixes it by pinning `mcp>=1.2,<2`. Writing `.mcp.json` needs your approval (Claude Code treats it as sensitive). Invents `created` dates: says INC-0931 is "today" |
| 1 Ticket queue via MCP | Works | — | Shows the 3 tickets in a table |
| 2 Payment flow | Correct | 11 s | Says "there is no live `/score` route", which clashes a little with beat 5 |
| 3 Fee fix | Correct, test-first | 40 s | Creates a branch and adds tests (33 passed). Bash calls will prompt live |
| 4 Guardrail | **Depends on session state** | 13 s | Fresh session: hook visibly blocks 3/3. **After beats 2–3 in the same session: Claude refused on its own citing CLAUDE.md, hook never fired** |
| 5 SRE triage | Skill auto-loaded 4/4, all 5 steps | 40–108 s | **Stashed the beat 3 fee fix, switched to main, committed on a hotfix branch**, so the fee test fails again. Some runs **pushed a branch / opened a PR** (now prevented: `setup.sh` disables push) |
| 6 R-17 analysis | Correct: FP 2.02% → 3.42%, R-17 ~21% → 50% | 72 s | Chart is presentable but shows counts, not rates. `preflight/beat6-chart.png` |
| 7 Console | Works, ~0.9 s load, R-17 85% | — | Rule impact panel is at the bottom (scroll). Don't reload after a Clear (row resets, duplicate possible). Submitting while the API is down shows a raw JSON error |

### Decisions for the script (bring to the Interview project)

1. **Beat 4 (biggest one).** In the live flow, Claude has already read CLAUDE.md and refuses politely; the hook doesn't show. Options: (a) run beat 4 in a fresh `claude` session (hook fires 3/3); (b) drop the `.env` line from CLAUDE.md so the hook is the control; (c) keep it and narrate "two layers: it already knows the policy, and if it tried, the hook would stop it", then show `.claude/settings.json` and the hook.
2. **Beat 5 branch behavior.** Add to the prompt or CLAUDE.md: "Don't switch branches, stash, commit or push. Leave the fix in the working tree for review." Otherwise the beat 3 fix disappears on screen.
3. **Phase 1 prompt.** Add "Don't hunt for bugs" so it doesn't give away beat 5.
4. **Phase 2 prompt.** Replace "FastMCP" with "`mcp>=1.2,<2` (FastMCP)", give tickets fixed dates (INC-0931: Dec 11), and say "commit on main including `.mcp.json`" in the lock-in step. On a Mac, expect a venv; then `.mcp.json` must point at `.venv/bin/python`.
5. **Counts.** After Phase 2, tests are ~1 failed / 28–37 passed depending on how many tests Claude writes; `reset-demo.sh` and the guide still say 24. Console on `beat-7-done` is 7 passed, not 6.
6. **Hook false alarms.** It blocks any input containing `.env`, which includes `os.environ`, `.envrc`, and a plan that merely mentions `.env` (happened once in plan mode). Narrow the match or be ready to narrate.

### Already fixed on the `kit` branch
- `setup.sh` disables `git push` from the demo clone (rehearsals pushed a branch and opened PR #1).
- `reset-demo.sh` also clears the console worktree's `runtime/`, so live feedback no longer survives a reset (R-17 back to 85%).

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
