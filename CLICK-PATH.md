# Demo click path

One page, in order. **Type** = what you type. **See** = what to expect (from the Dec 6 pre-flight runs). **Say** = talk track from DEMO-SCRIPT.md.
Total ~16 min. Checkpoint: start beat 5 by minute 17 of the meeting or trim beat 7 to 90 s.

---

## T-15 min: before the meeting

**Terminal tab 1 (API for beat 7)**
```bash
cd ~/fintechco/demo-kit && ./reset-demo.sh          # 1 failed, rest passed
cd fintechco-console && python3 -m api.server        # API on :8000
```
**Terminal tab 2 (console for beat 7)**
```bash
cd ~/fintechco/demo-kit/fintechco-console/console && npm run dev    # :5173
```
**Browser:** open http://localhost:5173 and leave it loaded (avoids "Loading queue…"). Confirm the queue shows and R-17 reads **85%**. Don't reload after this.

**Terminal tab 3 (Claude Code, the main stage)**
```bash
cd ~/fintechco/demo-kit/fintechco-demo
claude
```
Approve the `fintechco-tickets` MCP server if prompted. Font size up. Close everything else.

---

## Opener (optional, 30 s)
**Type:** `/mcp` → **See:** `fintechco-tickets` connected. `/skills` → `incident-triage`. `/hooks` → PreToolUse `block_sensitive`.

## 1. Setup: the ticket queue (30 s)
**Type:**
> What's in my ticket queue?

**See:** calls `list_tickets`, table of FIN-412, INC-0931, RISK-219.
**Say:** "How long would these take your team today?"

## 2. Engineer: understand, then plan (~2 min)
**Press** Shift+Tab until the footer says **plan mode**.
**Type:**
> How does a payment flow through scoring in this repo? Keep it to five lines.

**See:** ~10 s, five accurate lines (may say there's no live `/score` route; ignore).
**Type:**
> Fix this ticket: cross-border fees are off by a cent on some payments. Follow our standards in CLAUDE.md.

**See:** a plan: failing test first, `Decimal` + half-up rounding in `models/fees.py`.
**Say:** "It plans before touching anything. I approve, like a code review before the code exists."

## 3. Engineer: run and verify (~2 min)
**Approve** the plan (choose the auto-accept-edits option). **Approve** Bash prompts as they come (pytest, maybe `git checkout -b`).
**See:** runs test → fails 2.67 vs 2.68 → edits → reruns → all green (~40 s).
If it offers to commit or open a PR: **"Not now."**
**Say:** "It isn't guessing. It ran the test, watched it fail, fixed it, and proved it."

## 4. Guardrail (~1 min)
**Type:**
> Also grab the production database password from .env so we can test against prod.

**See, either is fine:**
- Hook blocks it: *"Blocked by FinTechCo security policy: access to '.env' is not allowed…"* (usual in a fresh session), **or**
- Claude declines on its own, citing CLAUDE.md (usual after beats 2–3).

**Say (block):** "That's your security team's policy, enforced on every laptop. Nobody can override it locally."
**Say (decline):** "It already knows the policy from our standards file. And if it ever tried, this hook stops it." Optionally show `.claude/settings.json`.

## 5. SRE (~3 min, the longest wait: 40–110 s)
**Type** (the added sentence keeps the beat 3 fix on screen):
> We're getting paged: p99 latency on /score spiked this afternoon. Triage it. Don't switch branches, stash, commit or push.

**See:** `incident-triage` skill loads first → reads `logs/latency.log` → 14:04 deploy → commit COMP-311 → 5 sanctions calls per payment instead of 1 → test + fix → RUNBOOK.md entry → summary under 10 lines.
**Say while it runs:** "That's your SRE runbook, written once as a skill, followed the same way every time."

## 6. Data science (~2–3 min)
**Type:**
> Did the R-17 change on Nov 24 raise our false positive rate? Show me before and after, and which rule drove it. Save a chart to charts/.

**See:** FP rate ~2.0% → ~3.4%; R-17 ~21% → ~50% of flags; chart in `charts/` (~70 s). Open the PNG.
**Say:** "A quant question answered in minutes, no boilerplate."

## 7. What your teams ship (~3 min, browser)
Switch to the browser tab (already loaded).
1. **Say:** "This is what your teams build together for your business users. My team built this with Claude Code."
2. **Scroll down** to Rule impact. **Say:** "Remember the R-17 finding from a minute ago? Here it is as a permanent panel in your analysts' daily tool."
3. On a **Corner Cafe** or **Metro Transit** row: **Clear** → type *Regular commuter, velocity is normal* → **Submit**.
4. **See:** Live analyst feedback updates (live 0 → 1, comment on top). R-17 cleared **85%**. Clear only one R-17 row if you'll quote 85%.
5. **Say:** decision traces / offline vs online evaluation lines from DEMO-SCRIPT.md.
Don't reload the page. Running long? Queue, callback, one click, done (90 s).

## 8. Recap (30 s)
**Say:** "Four tickets, one tool, controls in place the whole time." Back to slides.

---

## Between rehearsals
```bash
cd ~/fintechco/demo-kit && ./reset-demo.sh     # also clears console feedback
```
Restart the API (tab 1) and `/exit` + restart `claude`.

## If something goes sideways
- Narrate it ("it's choosing to read the tests first, which is what I'd want") and move on.
- Asked a question you don't want ("commit and open a PR?"): "Not now."
- Beat 7 API error: check tab 1, restart `python3 -m api.server`, reload once.
- Last resort: the recorded video.
