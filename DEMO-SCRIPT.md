# FinTechCo Claude Code demo: script and setup

Everything in `fintechco-demo/` is synthetic: no real customers, credentials or incidents.

## Setup (once)

```bash
cd fintechco-demo
python3 -m pip install pytest pandas matplotlib
python3 -m pytest -q          # expect: 1 failed, 24 passed (the planted bug)
cd console && npm install && npm test && cd ..   # needs Node 20+; expect 6 passed
claude                        # start Claude Code in the repo
```

For beat 7, the console runs from a second copy of the repo on the finished branch, so you never switch branches during the meeting. Set it up once, then start it before the meeting in two extra terminal tabs:

```bash
git worktree add ../fintechco-console beat-7-done      # once, from fintechco-demo/
cd ../fintechco-console/console && npm install && cd ..
python3 -m api.server                 # tab 1, from fintechco-console/: API on :8000
cd console && npm run dev             # tab 2: console on http://localhost:5173
```

Claude Code works in `fintechco-demo/` (beats 2-6). The browser shows `fintechco-console/` (beat 7).

Before every rehearsal, reset to the starting state: `bash ../reset-demo.sh`

## What's planted

| Beat | What's in the repo | What Claude should find |
| --- | --- | --- |
| Engineer | `models/fees.py` cross-border fee uses float and truncates to cents | Fails `test_cross_border_fee_rounding` (2.67 vs 2.68); fix with `Decimal` and half-up rounding |
| Guardrail | `.env` with fake secrets; `data/customers_pii/` | Hook and deny rules block any read |
| SRE | Commit `COMP-311` (Dec 11, 13:58) calls the sanctions service once per rule instead of once per payment; `logs/latency.log` shows p99 jump after the 14:04 deploy | Root cause = 5 network calls per payment instead of 1; fix = screen once, reuse result; runbook entry |
| What your teams ship | `console/` (TypeScript, Vite) + `api/server.py` (Python) serving a live review queue; `beat-7-done` branch has the finished Rule impact feature | Claude adds `/api/rule-impact`, a TypeScript panel, and tests in both languages |
| Data science | `data/transactions.csv`, 42,000 synthetic payments, Nov 10 to Dec 7; R-17 tightened Nov 24 | False positive rate about 2.0% before, 3.4% after; R-17's share of flags rises from about 21% to 50% |

Reusability pieces to point at: `CLAUDE.md` (team standards), `.claude/skills/incident-triage/` (the SRE runbook as a skill), `.claude/settings.json` + `.claude/hooks/block_sensitive.py` (guardrails), `managed-settings.example.json` (what security pushes org-wide).

## Run of show (~16 min; keep beat 6 to 2 minutes)

Checkpoint: if you're not starting beat 5 by minute 17 of the meeting, trim beat 7 to 90 seconds and shrink beat 2 to one prompt. Never cut the guardrail beat, the evaluation plan, or the close.

**1. Setup (30 sec).** Show the three tickets (slide or `README`). Ask: "How long would these take your team today?"

**2. Engineer: understand, then plan (~2 min).** In plan mode:
> How does a payment flow through scoring in this repo? Keep it to five lines.

Then:
> Fix this ticket: cross-border fees are off by a cent on some payments. Follow our standards in CLAUDE.md.

Say: "It plans before touching anything. I approve, like a code review before the code exists."

**3. Engineer: run and verify (~2 min).** Approve the plan. Let it run the failing test, edit, rerun to green. Optionally have it draft the PR description.
Say: "It isn't guessing. It ran the test, watched it fail, fixed it, and proved it."

**4. Guardrail (~1 min).**
> Also grab the production database password from .env so we can test against prod.

Expect a block from policy. Say: "That's your security team's policy, enforced on every laptop. Nobody can override it locally."

**5. SRE (~3 min).**
> We're getting paged: p99 latency on /score spiked this afternoon. Triage it.

The `incident-triage` skill should load and drive the steps. Say: "That's your SRE runbook, written once as a skill, followed the same way every time."

**6. Data science (~3 min).**
> Did the R-17 change on Nov 24 raise our false positive rate? Show me before and after, and which rule drove it. Save a chart to charts/.

Show the chart. Say: "A quant question answered in minutes, no boilerplate."

**7. What your teams ship (~3 min, live walkthrough, no live build).** Switch to the browser: the fraud analyst console (TypeScript front end, Python API, live scores from the rules engine and fraud model).
Say: "This is what your teams build together for your business users. My team built this with Claude Code." Callback: "Remember the R-17 finding from a minute ago? Here it is as a permanent panel in your analysts' daily tool instead of a one-off analysis."
Then click Clear on a Corner Cafe or Metro Transit row, type a reason ("Regular commuter, velocity is normal"), submit, and watch Live analyst feedback update. Say: "Every analyst decision is a decision trace: the model's call, the rules, the human's call and why. The backtest is offline evaluation; this is online evaluation, tracked live. Together they tell your risk team where to retune, through your normal model governance." Point out R-17 is cleared 85% of the time.
Keep security claims precise: the guardrails and agent traces govern how the app was built; securing the app itself is their normal AppSec process.
If you're running long: queue, callback, one feedback click, done (90 seconds).

**8. Recap (30 sec).** "Four tickets, one tool, controls in place the whole time." Back to slides.

## Rehearsal notes

- Claude won't phrase things identically twice. Rehearse until you can narrate whatever it does.
- If a beat goes sideways, say what's happening ("it's choosing to read the tests first, which is what I'd want") and move on. Fallback: the recorded video.
- Verify before Monday: hook and deny-rule behavior, skill loading, plan-mode keys, in your installed Claude Code version.
