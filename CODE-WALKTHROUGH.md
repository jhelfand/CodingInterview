# FinTechCo demo: code walkthrough

Read this until you could rebuild the repo from memory. Every file, every connection, and why each piece exists. All data is synthetic.

## 1. The big picture

```
 Browser (localhost:5173)
   │  GET /, /src/main.ts ...           ┌──────────────────────────────────────────┐
   ▼                                    │ console/  (TypeScript, Vite dev server)  │
 Vite dev server  ──── serves ──────────│  index.html → src/main.ts → src/format.ts │
   │                                    └──────────────────────────────────────────┘
   │  /api/*  is proxied (vite.config.ts)
   ▼
 Python API (localhost:8000)  api/server.py   ThreadingHTTPServer, JSON only
   │
   ├─ /api/health     → {"status": "ok"}
   ├─ /api/feedback/summary (GET) + /api/feedback (POST) → api/feedback.py
   │                    decision traces: seed (data/feedback_seed.jsonl) + live (runtime/feedback.jsonl)
   ├─ /api/queue      → review_queue(): for each payment in api/sample_queue.py
   │                       └─ api/score.py: score(payment)
   │                            ├─ rules/engine.py: evaluate()   → rule IDs (R-01…R-17)
   │                            │     └─ rules/sanctions.py: lookup()  (simulated 10 ms network call)
   │                            ├─ models/fraud_model.py: model_score()  → risk 0–1
   │                            └─ models/fees.py: total_fee()          → Decimal fee
   └─ /api/rule-impact (built live in beat 7; finished on branch beat-7-done)
                       → analytics/rule_impact.py → pandas over data/transactions.csv
```

Two processes, two ports. The browser only ever talks to Vite (5173). Vite forwards anything starting with `/api` to Python (8000). That proxy is why the front end can call `fetch("/api/queue")` with no CORS setup.

## 2. One request, end to end (`GET /api/queue`)

1. Browser loads `console/index.html`, which loads `src/main.ts` as an ES module. Vite compiles TypeScript on the fly.
2. `main.ts` runs `load()`: `fetch("/api/queue")`.
3. Vite's proxy (`vite.config.ts`) forwards it to `http://127.0.0.1:8000/api/queue`.
4. `api/server.py` `Handler.do_GET` strips any query string, looks the path up in the `ROUTES` dict, and calls `review_queue()`.
5. `review_queue()` loops over the 8 `Payment` objects in `api/sample_queue.py` and calls `score(p)` on each.
6. `score()` (in `api/score.py`) runs the pipeline:
   - `evaluate(payment)` in `rules/engine.py` returns the list of triggered rule IDs.
   - `model_score(payment, triggered)` returns a risk score: base 0.05, plus amount, cross-border, high-risk merchant code, plus 0.1 per triggered rule, capped at 1.0.
   - Decision: `decline` if R-01 (sanctions) fired, else `review` if risk ≥ 0.7, else `approve`.
   - `total_fee(amount, cross_border)` adds the domestic fee and, if cross-border, the cross-border fee.
7. `review_queue()` adds display fields (amount, counterparty, cross_border) and sorts by risk, highest first.
8. `_send()` serializes to JSON with Content-Type and Content-Length headers.
9. Back in the browser, `renderStats()` and `renderRows()` build the HTML. Anything from the API passes through `esc()` first, so a malicious counterparty name can't inject HTML.
10. Clear/Escalate open an inline comment box (one delegated click listener on the table body). Submit validates the comment in the browser (`validateComment`), then POSTs `{payment_id, action, comment}` to `/api/feedback`.
11. `api/feedback.py` `record()` validates again on the server (action, required comment, 500-char limit, known payment), re-scores the payment so the model's decision and rules come from the server rather than the browser, adds a UTC timestamp, and appends one JSON line to `runtime/feedback.jsonl`: a decision trace.
12. The console reloads `/api/feedback/summary`: total traces, live count, agreement rate (analyst cleared an "approve" or escalated a "review/decline"), clear rate per rule, latest comments (live first).

## 3. File by file

### Python core
| File | What it does | What to know |
| --- | --- | --- |
| `api/score.py` | `Payment` dataclass and `score()` pipeline | The single place a decision is made. Rules run before the model; R-01 overrides everything. |
| `rules/engine.py` | Five rules as small functions in a `RULES` dict; `evaluate()` runs them | Each rule takes `(payment, ctx)`. `ctx` carries shared lookups (the sanctions result) so rules don't each call the network. The regression commit breaks exactly that. |
| `rules/sanctions.py` | Sanctions screening client | `time.sleep(0.01)` stands in for a paid ~10 ms vendor call. The blocked list is two fake names. |
| `models/fraud_model.py` | Transparent risk score | Deliberately simple and explainable; a stand-in for their real ML model. |
| `models/fees.py` | Domestic and cross-border fees | Domestic is correct (`Decimal`, half-up). Cross-border has the planted bug: float math plus `int()` truncation. |
| `api/server.py` | Standard-library HTTP server | No framework, so nothing to install. `ROUTES` maps paths to functions. In production this would be FastAPI or similar behind their gateway. |
| `api/feedback.py` | Decision traces and the summary | Server-side validation and re-scoring; JSON Lines storage; agreement and per-rule clear rates. Production: a database table feeding the risk team's monitoring. |
| `api/sample_queue.py` | 8 payments in the review queue | Chosen so every rule and decision type appears, and so four rows are low-risk payments flagged only by R-17. |
| `analytics/rule_impact.py` (beat-7-done) | False positives per rule before/after Nov 24 | Uses legitimate payments only; rates per 1,000 so both periods compare fairly. |

### TypeScript console
| File | What it does | What to know |
| --- | --- | --- |
| `console/index.html` | Page shell | Loads `/src/main.ts` as a module; `#stats`, `#rows`, `#extra` are the mount points. |
| `console/src/format.ts` | Pure helpers and the `QueueRow` type | No DOM access, so they're easy to unit test. `riskBand` thresholds (0.7 / 0.4) match the API's review threshold. |
| `console/src/feedback.ts` | Comment validation, POST, feedback panel | `validateComment` is unit tested; the panel escapes every value. |
| `console/src/main.ts` | Fetches and renders | `esc()` for safety, error state if the API is down, delegated click handler. |
| `console/src/ruleImpact.ts` (beat-7-done) | Renders the panel | Bars are HTML `div`s with % widths scaled to the largest value; R-17 highlighted as the changed rule. |
| `console/vite.config.ts` | Dev server + `/api` proxy | The only connection between the two halves. |
| `console/package.json` | Pinned tool versions | Vite 6.4.6, Vitest 3.2.7, TypeScript 5.9. `npm test` runs Vitest; `npm run typecheck` runs `tsc`. |

### Data and logs
| File | What it is |
| --- | --- |
| `data/transactions.csv` | 42,000 synthetic payments, Nov 10 to Dec 7, from `scripts/generate_data.py` (seeded, so it regenerates identically). Columns: id, date, amount, merchant code, cross-border, velocity, flagged, triggered rule, confirmed fraud. |
| `logs/latency.log` | One line per minute on Dec 11, 13:00–14:59: rps, p50, p99, error rate; a deploy event at 14:04 naming the regression commit; pages at 14:06, 14:20, 14:45. Ignored by git so resets don't touch it. |

### Tests
| Suite | Count | Note |
| --- | --- | --- |
| `tests/test_fees.py` | 9 | One fails on purpose: `test_cross_border_fee_rounding` |
| `tests/test_rules.py` | 8 | Each rule plus decline/approve |
| `tests/test_server.py` | 3 | Sorting, sanctions decline, health |
| `tests/test_feedback.py` | 5 | Comment required, bad action rejected, server ignores the browser's model claim, summary counts live entries, R-17 mostly cleared |
| `tests/test_rule_impact.py` (beat-7-done) | 3 | Rate rises; R-17 drives it; every rule reported |
| `console/tests/*.test.ts` | 6 (+1 on beat-7-done) | Format helpers; comment validation; `deltaLabel` |

## 4. The planted issues, and how they connect

| Issue | Where | Root cause | Correct fix |
| --- | --- | --- | --- |
| Fee off by a cent | `models/fees.py` `cross_border_fee` | `float(107.00) * 0.025` then `int(fee*100)` truncates 267.5 to 267 cents | `(Decimal(str(amount)) * CROSS_BORDER_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` |
| Latency spike | `rules/engine.py` (commit "COMP-311", Dec 11 13:58) | Sanctions lookup moved inside the per-rule loop: 5 network calls per payment instead of 1 | Screen once per payment; if audit needs it, log the one result against each rule decision |
| False positives up | Commit "R-17: tighten velocity threshold" (Nov 24) | Threshold 12 → 8 flags many legitimate high-velocity customers | A finding, not a code bug: the decision belongs to the risk team |

They tie together on screen: the R-17-only rows in the console's queue are the false-positive problem from beat 6, and the console's queue loads slowly (about 0.9 s) because of the latency regression from beat 5.

## 5. The Claude Code layer

| File | Role | How it works |
| --- | --- | --- |
| `CLAUDE.md` | Team standards | Claude Code reads it at session start: layout, money in `Decimal`, test-first fixes, never read secrets, use the triage skill. |
| `.claude/settings.json` | Project permissions + hook registration | `permissions.deny` blocks reading `.env` and the PII folder. `hooks.PreToolUse` runs our script before Read/Edit/Write/Bash/Grep/Glob calls. |
| `.claude/hooks/block_sensitive.py` | The guardrail | Receives the pending tool call as JSON on stdin; if the tool input mentions `.env` or `customers_pii`, prints a reason to stderr and exits 2, which blocks the call and shows Claude the reason. Exit 0 allows it. |
| `.claude/skills/incident-triage/SKILL.md` | Repeatable SRE process | Frontmatter `name` + `description` tell Claude when to load it; the body is the 5-step runbook. |
| `managed-settings.example.json` | What security pushes org-wide | Illustrative. Real managed settings come from the admin console, MDM or a system file, and override project settings. |

Two layers worth explaining: project settings live in the repo and anyone can edit them; managed settings are pushed by security and can't be overridden. The demo uses project settings because it's one laptop; say so if asked.

## 6. Git, branches and reset

```
2623609  Nov 20  initial service (R-17 threshold 12)
159d85d  Nov 24  R-17 threshold 12 → 8
11789b1  Dec 8   transactions extract
c1f136f  Dec 9   analyst console + review-queue API
654ad79  Dec 10  analyst feedback loop (decision traces)
9f4b8e6  Dec 11  COMP-311 regression           ← main, tag demo-start
b249d62          rule impact feature            ← branch beat-7-done
```

`reset-demo.sh` checks out `main`, hard-resets to `demo-start`, removes untracked files and live feedback (`runtime/`), and keeps ignored ones (`.env`, logs, `node_modules`). Restart the API after a reset or a branch switch.

## 7. Demo versus production at FinTechCo

| In the demo | In production |
| --- | --- |
| CSV and log files on disk | Data warehouse and observability platform, reached through scoped MCP servers |
| Standard-library HTTP server | FastAPI or similar behind their API gateway with auth |
| Vite dev server | Built static assets behind their CDN |
| Project `.claude/settings.json` | Managed settings pushed by security |
| Simulated sanctions call | Real screening vendor |
| Synthetic queue | Live case-management system |

## 8. Two kinds of traces, and the evaluation loop

- Agent traces: Claude Code's telemetry (sessions, tool calls) about how the software was built and changed. The CTO's audit trail.
- Decision traces: the product's record of each model decision plus the analyst's action and reason (`api/feedback.py`).
- Offline evaluation: the rule impact backtest on historical labeled data. Online evaluation: analyst feedback, tracked live. Improvement: the risk and ML teams retune through model governance. Models never retrain themselves from clicks.

## 9. Why not Supabase for the demo

It would work, but it adds risk without adding a point the execs care about: a network dependency during a live demo, credentials to manage, and a "where does that data live?" question from a security-focused CTO. Local, synthetic data is the honest, safe choice for a prospect meeting.

If you want it later, the change is small: replace `sample_queue.py` and the CSV reads with queries through `supabase-py`, with the URL and key in `.env`. That also makes a good talking point: the app reads credentials from the environment at runtime, and the hook stops Claude from ever reading them.

## 10. Questions they may ask about the code

| Question | Answer |
| --- | --- |
| Why a standard-library server? | Zero dependencies for a demo. Production would use a framework behind a gateway. |
| How does the front end reach the API? | Vite's dev proxy forwards `/api` to port 8000, so there's no CORS. In production, the gateway routes it. |
| Is the HTML safe from injection? | Yes: API values go through `esc()` before entering HTML. |
| Why `Decimal`? | Floats can't represent cents exactly; money needs exact decimal arithmetic and a stated rounding rule. |
| How would you test the latency fix? | Assert `sanctions.lookup` is called once per payment (mock it and count calls), plus a latency budget test in CI. |
| Why per 1,000 in the rule impact panel? | The two periods have different volumes; a rate compares fairly. |
| Why re-score on the server when feedback arrives? | Never trust the browser for the model's decision; the trace must reflect what the system actually decided. |
| Could the hook be bypassed? | A project hook can be edited by a developer; that's why real enforcement uses managed settings and `allowManagedHooksOnly`. |

## 11. Self-test

Explain each without notes:
- [ ] The two ports and the proxy
- [ ] The five steps inside `score()`
- [ ] Why `ctx` exists in the rules engine, and how the regression breaks it
- [ ] The exact cause of the 1-cent bug
- [ ] How the hook decides to block, and the two exit codes
- [ ] What `demo-start` and `beat-7-done` are, and how to recover mid-demo
- [ ] What happens, step by step, when an analyst clicks Escalate
- [ ] Agent traces vs decision traces; offline vs online evaluation
- [ ] Three differences between this demo and production
