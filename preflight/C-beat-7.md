# Beat 7 pre-rehearsal: fraud-analyst console (beat-7-done worktree)

Workspace: `/tmp/claude-0/s/091439988284/scratchpad/agentC`. I did not change any repo code.

## Setup
- `setup.sh` passed. pytest in fintechco-demo: **1 failed, 24 passed** (the planted fee bug, as expected).
- **Path note:** `git worktree add ../fintechco-console` is run from `fintechco-demo/`, so the worktree lands at `demo-kit/fintechco-console`, not `$W/fintechco-console`. The task's `cd ../fintechco-console/console` works only because it runs from inside fintechco-demo.
- Worktree is at `b249d62` on beat-7-done ("Rule impact panel ...").
- `npm install`: OK, with audit advisories. `npm test`: **7 passed (3 files)**. DEMO-SCRIPT.md still says "expect 6 passed". That is right for main and out of date for beat-7-done.
- `python3 -m pytest -q` in the worktree: **1 failed, 27 passed**. The failure is `test_cross_border_fee_rounding`, the planted fee bug. beat-7-done adds rule-impact tests but does not fix the fee bug.
- Ports 8000 and 5173 were free. The API was on :8000 and Vite 6.4.6 on :5173.

## Step 1: Queue load time
- From navigation to the queue rows appearing: **905 ms** on a cold load. Four warm reloads took 829–864 ms. All three panels were rendered at 929 ms.
- `/api/queue` by itself takes **0.41 s** every time (5 curl runs, 0.405–0.409 s). `/api/rule-impact` takes about 0.06 s and `/api/feedback/summary` about 7 ms. The planted latency (one sanctions call per rule) shows clearly. The ~0.9 s in the walkthrough matches.
- Screenshot `beat7-1-queue.png`: 8 rows, stats 8 / 54% / 1 auto-declined. Clean and **presentable to executives**. ACME-SHELL-LTD is at the top with Decline in red. Corner Cafe and Metro Transit are the last two rows.
- **Watch-out:** at 1440x900 the first screen shows only the queue and the top of "Live analyst feedback". The **Rule impact panel is at the very bottom of the page, below the feedback panel**, so the callback needs a long scroll.

## Step 2: Rule impact panel
- The panel is present, titled "Rule impact: false positives". Text: "Legitimate payments flagged, per 1,000, two weeks before/after R-17 changed on 2026-11-24. Overall false positive rate **2.02% → 3.42%**" (matches the DEMO-SCRIPT figures of about 2.0% and 3.4%).
- Before → after per 1,000:

  | Rule | Before → after | Change |
  | --- | --- | --- |
  | R-04 | 5.2 → 5.3 | +0.1 |
  | R-09 | 4.6 → 6.2 | +1.6 |
  | R-12 | 6.1 → 5.5 | −0.6 |
  | **R-17** | **4.3 → 17.2** | **+12.9** |

- R-17 is highlighted: its row has class `changed`, the label is red, and its "after" bar is full width. The highlight is subtle (only the red label). The bar does the visual work.
- Screenshot `beat7-2-rule-impact.png`: presentable. A small nit: R-17's value text sits slightly left of the other rows because the number is wider.

## Step 3: Clear with a comment
- Corner Cafe (PAY-88230, R-17, Approve, 15%) → Clear → typed "Regular commuter, velocity is normal" → submit. The row cell changed to "Cleared · Regular commuter, velocity is normal".
- The feedback panel updated without a reload:

  | | Before | After |
  | --- | --- | --- |
  | Decisions logged | 52 | 53 |
  | Today, live | 0 | **1** |
  | Agree with model | 67% | 68% |
  | R-17 reviews | 26 | 27 |

  The new comment is at the top of "Latest comments" with a "live" tag.
- Screenshots `beat7-3-feedback.png` (full viewport) and `beat7-3-feedback-panel.png`: both presentable.

## Step 4: R-17 clear rate
- **85%** both before and after the first clear: 22/26 = 84.6% and 23/27 = 85.2%. Per-rule clear rates at baseline: R-04 12%, R-09 25%, R-12 40%, R-17 85%.
- **The number drifts with more clears.** After a second R-17 clear it is 24/28 = **86%**, which I saw after my edge-case tests. Clearing both Corner Cafe and Metro Transit in one run therefore shows 86%. One R-17 escalate drops it to 81%.

## Step 5: Edge cases
- **Empty or whitespace-only comment:** rejected in the browser with the inline message "Add a short reason before submitting." A direct POST to the API with an empty comment is also rejected (400 `{"error":"a comment is required"}`). Screenshot `beat7-5-empty-comment.png`.
- **Double-clicking submit:** only one trace was recorded (live count went 1→2, not 3). The button is disabled synchronously before the request.
- **Reloading the page:** feedback persists on the server (`runtime/feedback.jsonl`), so the counts, "live" count and comments survive. The queue rows go back to showing Clear/Escalate, and there is no per-row "already cleared" state. Clearing Corner Cafe again after a reload logs a duplicate trace.
- **API down, page already open, then submit:** the error shows within about 60 ms, but as raw JS text: "Failed to execute 'json' on 'Response': Unexpected end of JSON input". This is **not executive-friendly**. Screenshot `beat7-5-submit-api-down.png`. The cause is the Vite proxy returning a 500 with an empty body.
- **API down, fresh load:** a clean error state appears within about 0.85 s: "Couldn't load the queue. Is the API running? (API returned 500)", plus "Couldn't load feedback" and "Couldn't load rule impact" messages. This is acceptable as an error state. Screenshot `beat7-5-api-down.png`. The Vite terminal prints `http proxy error ... ECONNREFUSED`.
- **API restarted:** healthy again. The browser just needs a reload, with no Vite restart.
- **Side effect of my first API-down attempt:** I killed the wrong PID, so that submit actually succeeded and logged an extra "API-down test" R-17 trace for Metro Transit. I cleared it in step 7.

## Step 6: Browser console
- During the normal flow (steps 1–3): **no errors or warnings**, and no page errors.
- The only errors came from the deliberate tests:
  - one "Failed to load resource: 400" from my empty-comment API POST
  - four "Failed to load resource: 500" while the API was down
- The Vite log has no warnings.

## Step 7: Reset and persistence
- `bash demo-kit/reset-demo.sh` printed "Reset to demo-start ... 1 failed, 24 passed". It only touches `fintechco-demo/`; its `rm -rf charts runtime` runs there. The worktree stayed on beat-7-done and was not affected.
- **Live feedback DOES persist across a reset.** After the reset, `demo-kit/fintechco-console/runtime/feedback.jsonl` still had 3 lines. The summary read 55 total, 3 live, 69% agreement, and **R-17 86%** (24 cleared, 4 escalated).
- The docstring in `api/feedback.py` says runtime/ is "cleared by reset-demo.sh". That is true for fintechco-demo and false for the worktree the browser uses.
- **Fix (tested, no API restart needed):** `rm -rf demo-kit/fintechco-console/runtime`. The summary went straight back to 52 / 0 live / 67% / R-17 85%, because the summary re-reads the file on every request. The worktree was left in that clean state.
- All servers I started have been stopped.

## Screenshots (all in /tmp/claude-0/s/091439988284/scratchpad/reports/)
| File | Shows | Presentable to executives? |
| --- | --- | --- |
| `beat7-1-queue.png` | First screen | Yes |
| `beat7-1-queue-full.png` | Whole page | Yes |
| `beat7-2-rule-impact.png` | Rule impact panel | Yes |
| `beat7-3-feedback.png` | Viewport after the clear | Yes |
| `beat7-3-feedback-panel.png` | Feedback panel only | Yes |
| `beat7-5-empty-comment.png` | Empty-comment rejection | Fine |
| `beat7-5-submit-api-down.png` | Submit with API down | No: raw JSON parse error |
| `beat7-5-api-down.png` | Fresh load with API down | Acceptable error state, but avoid |

## Presenter watch-outs
1. **Clear live feedback between rehearsals.** reset-demo.sh does not do it. Run `rm -rf demo-kit/fintechco-console/runtime` (from fintechco-demo: `rm -rf ../fintechco-console/runtime`), then reload the browser. Otherwise "today, live" starts above 0 and R-17 drifts to 86% or more.
   - Better: add that line to reset-demo.sh. I did not, because the brief said not to modify the repo.
   - Note the "today, live" label counts every `source: live` entry, not just today's.
2. **Clear only ONE R-17 row** (Corner Cafe *or* Metro Transit) if you are going to say "85%". Two clears show 86%. Never Escalate an R-17 row on stage, because it drops to 81%.
3. **Plan the scroll for the callback.** The Rule impact panel is at the bottom of the page, below Live analyst feedback. Pre-scroll, or zoom the browser to about 80%, so the queue, feedback and rule impact fit with less scrolling.
4. **Don't reload after clearing.** Rows reset to Clear/Escalate even though the trace is saved, which invites a duplicate click and looks like the clear was lost.
5. **The first load takes about 0.9 s**, and the queue shows "Loading queue…" for that time. This is the planted latency. Load the tab before the beat so you don't sit on a spinner.
6. **Check the API before going on.** If it dies mid-demo, Submit shows an ugly raw "Failed to execute 'json'..." error. Have the API tab visible, and check that `curl localhost:8000/api/health` returns `ok` before the meeting. If it dies, restart `python3 -m api.server` from fintechco-console/ and reload the browser.
7. Empty comments are blocked with a clear message, and double-clicking submit is safe.
8. **"Tests passing" talking point:** the worktree shows 7 console tests passing (the script says 6), and pytest there shows 1 failed / 27 passed (the fee bug is still unfixed on beat-7-done). Don't claim "all green" from the worktree.
