---
name: incident-triage
description: FinTechCo's standard process for triaging a production incident on the payments scoring service. Use when asked to investigate an alert, latency spike, error spike or outage.
---

# Incident triage (SRE runbook)

Follow these steps in order, every time.

1. **Scope the impact.** From `logs/latency.log`, find when the metric left its normal range, how far it moved (p50 and p99), and whether it's still happening.
2. **Find what changed.** List deploys in the log near the start time, and run `git log --since` for the hour before. Name the most likely commit.
3. **Confirm the cause.** Read the diff of that commit and explain, in one or two sentences, why it would produce this symptom.
4. **Propose the fix.** Smallest safe change, with a test that would have caught it. Do not merge; open it for review.
5. **Write it up.** Add an entry to `RUNBOOK.md` with: start time, impact, root cause, fix, and one prevention step.

Keep the summary to the user under 10 lines: impact, cause, fix, next step.
