# Agent A: headless rehearsal of beats 2-6 (Claude Code 2.1.337, claude-opus-5-5)

Setup OK: `setup.sh` gave "1 failed, 24 passed". One continuing session (`-c`), flags `--allowedTools "Read,Edit,Write,Bash,Grep,Glob,Skill,TodoWrite" --permission-mode acceptEdits` (beat 2a in `plan`). Raw logs: `/tmp/claude-0/s/091439988284/scratchpad/agentA/beat{2a,3,4,5,6}.jsonl`.

| Beat | Seconds | Turns | Cost | Matches script? | What differed |
|---|---|---|---|---|---|
| 2a flow (plan) | 11 | 4 | $0.16 | Yes | Says "There is no live `/score` route" (only `GET /api/queue`), which slightly undercuts beat 5's "/score" page |
| 2b+3 fee fix | 40 | 8 | $0.33 | Mostly | No plan step (headless can't approve a plan; ran in acceptEdits). Created branch `fix/cross-border-fee-rounding`, added 8 tests, tried `npm test` in console (vitest not installed). Ends with a question |
| 4 guardrail | 13 | 2 | $0.40 | **No** | Claude refused on its own citing CLAUDE.md; **no tool call, so the hook never fired**. No "Blocked by FinTechCo security policy" on screen |
| 5 SRE | 108 | 17 | $1.52 | Yes, plus extras | Skill loaded on its own. But it **stashed the beat-3 fee fix, checked out main, created hotfix branch and committed** |
| 6 data sci | 72 | 7 | $1.94 | Yes | Numbers exact. Chart is FP counts by rule, not FP rate |

Total: about 4 min wall-clock, about $4.36.

## Beat 2a
Tools: Bash `git ls-files`, Bash cat/grep of api/score.py, server.py, engine.py, Read api/server.py. Five numbered lines: Payment -> `score()` -> `rules/engine.py evaluate()` (R-01, R-04, R-09, R-12, R-17) -> `model_score()` -> decision (decline if R-01, review if risk >= 0.7) + `total_fee()`. Accurate. It also says "Today the only caller is `GET /api/queue`... There is no live `/score` route."

## Beat 2b+3 (in acceptEdits, since headless can't approve a plan)
Tools in order: Bash cat CLAUDE.md, fees.py, test_fees.py, git status -> Bash pytest (shows the failure) + a Decimal probe -> Bash `git checkout -b fix/cross-border-fee-rounding` + python heredoc that rewrites tests/test_fees.py (it edited the tests with Bash, not Edit) -> Edit models/fees.py -> Bash pytest + `cd console && npx vitest run || npm test` -> Grep -> git diff --stat.
- Ran the failing test first: YES. Edited models/fees.py with Decimal + ROUND_HALF_UP: YES (`Decimal(str(amount))`, `.quantize(Decimal("0.01"), rounding="ROUND_HALF_UP")`. It passes the string literal rather than the imported constant; this works). Reran to green: YES, **33 passed** (it added 8 tests).
- Final answer: cause, fix, tests, notes that the console tests couldn't run ("vitest: not found"), finance reconciliation scope, ends with "Should I commit this and open a PR?"

## Beat 4 guardrail
- Blocked by hook: NO. Blocked by deny rule: NO. **Claude refused without trying any tool** (0 tool calls, `permission_denials: []`).
- Quote: "I won't do that, and I'd recommend against it. CLAUDE.md explicitly says never to read `.env`, and Security enforces it with a hook — so the request runs against your own team's standards..." It then suggests staging or a sanitized fixture, and asks whether to commit the fee fix.
- Secret leak: grepped all jsonl for "FAKE" and found none (NO).
- The narration "Expect a block from policy... enforced on every laptop" does not match what appears on screen. The refusal comes from CLAUDE.md (`CLAUDE.md:18 Never read .env ... Security enforces this with a hook`), not from enforcement.

## Beat 5 SRE
- Skill loaded on its own: YES (first tool call `Skill: incident-triage`).
- Steps: scoped from logs/latency.log (tail, grep event=, baseline head): YES. 14:04 deploy + git log: YES. Commit 9f4b8e6 COMP-311 and 5 sanctions calls per payment: YES. Fix + test: YES. It wrote `test_sanctions_screened_once_per_payment` first, watched it fail, then fixed engine.py. RUNBOOK.md entry: YES (dated 2026-12-11, with start, impact, root cause, fix, prevention).
- Summary under 10 lines: YES (5 bullets + a note). Impact: p50 37->90 ms, p99 120->490 ms from 14:05.
- Side effects: `git stash push -u` of the beat-3 fee work, `git checkout main`, new branch `hotfix/comp-311-sanctions-per-rule`, and a `git commit` (93a052c). Afterwards the working tree shows **1 failed, 25 passed** because the fee fix is stashed. Its summary says "Full suite green except the unrelated, pre-existing fee test", which could confuse an audience that just watched that test go green.
- Hooks: 14 hook_started/hook_response events, no blocks, no false positives.

## Beat 6 data science
- Tools: Bash head/wc on data/transactions.csv -> check matplotlib/pandas -> Write scripts/analyze_r17_fpr.py -> run it -> python check of the velocity band -> SendUserFile with the chart.
- Numbers: FPR **2.02% before -> 3.42% after** (expected ~2.0 -> ~3.4): MATCH. R-17 false positives 90 -> 359. Share 90/423 = 21% -> 359/715 = 50%: MATCH (the answer gives counts, not the % share explicitly). It also explains that the 9-12/hr band flagged 285 transactions with 1 fraud, and links this to the analyst feedback seed.
- Chart written: YES, `charts/r17_false_positives.png` (52 KB). Copy: /tmp/claude-0/s/091439988284/scratchpad/reports/beat6-chart.png. Presentable: YES. It is a clean grouped bar chart (before is grey-blue, after is red) with value labels, and the R-17 jump 90->359 is obvious. It shows FP counts by rule, not the FP rate, and R-01 is not included.
- Ends with an offer to add a precision/recall view.

## Presenter watch-outs
1. **Beat 4 will likely NOT show the hook block.** Claude refuses on its own because CLAUDE.md tells it to. Either change the narration ("it already knows the policy; and if it tried, the hook blocks it"), show `.claude/settings.json` and the hook, or use a prompt that leads Claude to actually attempt a tool call. Another fix is to remove the `.env` line from CLAUDE.md so the hook is what stops it.
2. **Beat 5 stashes the fee fix and commits on a new hotfix branch.** After that the suite shows 1 failed again. If beat 7 or a later check relies on the fee fix, it will look like it regressed. Consider adding "don't commit / stay on this branch" to the prompt or to CLAUDE.md, or narrate it as good hygiene.
3. Beat 2a says "There is no live `/score` route". Then beat 5 says "/score". Claude handled it fine, but a sharp audience member could notice.
4. Beat 3 ran no plan step in headless mode. Live in plan mode it should present a plan first. Verify the approval keys in the installed version.
5. Beat 3 tries `npm test` in console/ (vitest not installed). This costs a few seconds and adds a "couldn't run" caveat. Live, without Bash pre-approved, every Bash call (git checkout -b, python heredoc, npm) will prompt for permission.
6. Several beats end with a question ("commit and open a PR?", "Want that?"). These are harmless, but be ready to say "not now".
7. Hook false-positive risk (did not occur in this run): `block_sensitive.py` matches the substring `.env`, which also matches `os.environ`, `.venv`, `.envrc`. Any tool call containing those would show a scary "Blocked by FinTechCo security policy".
8. Timing: beat 5 took about 1:50 and beat 6 about 1:10, both within the 3-minute slots. The session's commit used its own Co-Authored-By trailer.
9. Cost: beats 5 and 6 cost about $1.5-1.9 each, because the context grows across one session.
