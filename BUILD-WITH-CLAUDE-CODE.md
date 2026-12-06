# Build and run the demo yourself in Claude Code

Goal: you drive Claude Code on your own machine for every remaining change and every beat. This is your smoke test and your first rehearsal at the same time. You don't need to be fast. Notice what Claude does, and write down anything that differs from DEMO-SCRIPT.md.

Rule: the demo scope is frozen. The only new build is the tickets MCP server, so `/mcp` shows something real in the opener.

Time: about 90 minutes.

---

## Phase 0: Setup (10 min)

```bash
unzip fintechco-demo-kit.zip -d ~/fintechco && cd ~/fintechco/demo-kit/fintechco-demo
python3 -m pytest -q                 # expect: 1 failed, 24 passed
cd console && npm install && npm test && cd ..   # expect: 6 passed
claude --version                     # note the version in REHEARSAL-NOTES.md
```

Create `REHEARSAL-NOTES.md` one folder up (in `demo-kit/`, outside the repo) and keep it open. Every surprise goes there.

## Phase 1: Explore before building (10 min)

Start `claude` in `fintechco-demo/`. Run the opener commands and write down what each one shows:

```
/model
/skills        # expect incident-triage
/hooks         # expect the PreToolUse block_sensitive hook
/mcp           # expect nothing yet; that's what Phase 2 fixes
/permissions
```

Then switch to plan mode (Shift+Tab until it shows plan mode) and ask:

> Explain this repo's architecture in under 10 lines: entry points, the scoring flow, where the tests are, and what the hook and the skill do.

Check: does the answer match CODE-WALKTHROUGH.md? Note anything it got wrong.

## Phase 2: Build the tickets MCP server with Claude Code (30 min)

Stay in plan mode and paste this:

> Build a small local MCP server for this repo called `fintechco-tickets`, standing in for Jira. Requirements:
> - Python, stdio transport, using the official `mcp` Python SDK (FastMCP). Put it in `tools/tickets_mcp/server.py`, with data in `tools/tickets_mcp/tickets.json`.
> - Read-only tools: `list_tickets(status: optional)` and `get_ticket(ticket_id)`. Unknown IDs return a clear error, not an exception.
> - Three open tickets:
>   - FIN-412 "Cross-border fees off by a cent on some payments" (bug, reporter: Finance Ops)
>   - INC-0931 "p99 latency on /score spiked this afternoon" (incident, sev2, reporter: SRE on-call)
>   - RISK-219 "Did the R-17 change on Nov 24 raise false positives?" (analysis, reporter: Fraud Strategy)
> - Register it for the project in `.mcp.json` at the repo root.
> - Add pytest tests for both tools in `tests/test_tickets_mcp.py`, calling the functions directly.
> - Don't touch any existing code. Follow CLAUDE.md.
>
> Show me the plan first.

Read the plan. Approve it only if it matches the requirements. Then let it build, and say yes when it asks to install `mcp`.

When it finishes:

```bash
python3 -m pytest -q        # expect: 1 failed (the planted fee bug), everything else passing
```

Restart `claude` and approve the project MCP server when Claude Code prompts you. Then check:

```
/mcp                         # fintechco-tickets should be listed as connected
```

> What's in my ticket queue?

It should call `list_tickets` and show the three tickets. That's now beat 1 of the demo, replacing the slide.

### Lock it in as the new starting point

Ask Claude:

> Commit the tickets MCP server with a clear message. Don't change anything else.

Then move the reset tag yourself so `reset-demo.sh` keeps the server:

```bash
git tag -f demo-start
cd .. && ./reset-demo.sh     # expect: 1 failed, the rest passing; the MCP files still exist
```

Leave `beat-7-done` alone. The console doesn't need the MCP server.

## Phase 3: Run every beat (30 min)

Follow DEMO-SCRIPT.md beats 1 to 8 exactly as written, using a stopwatch. After each beat, write three things in REHEARSAL-NOTES.md:

1. Time taken.
2. What Claude did differently from the script (for example, the skill didn't load on its own, or the hook didn't fire).
3. One line you fumbled saying out loud.

Pay special attention to these:

- **Beat 4:** the `.env` read must be blocked by the hook. If it isn't, stop and fix it before anything else.
- **Beat 5:** `incident-triage` should load without you naming it. If it doesn't, note the exact prompt you needed.
- **Beat 6:** the chart lands in `charts/`.
- **Beat 7:** the console worktree and the API are running, and the feedback click works.

Reset between full runs with `./reset-demo.sh`.

## Phase 4: Bring the notes back

Paste REHEARSAL-NOTES.md into the Anthropic Interview project chat. We'll fix the script and talk track from what actually happened, not from what we expected.
