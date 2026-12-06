# Payments scoring runbook

Incident write-ups, newest first.

## 2026-12-11 — /score p99 latency (ScoreLatencyP99High)

- **Start:** 14:05 ET, one minute after deploy of payments-scoring 1.8.3 (commit `9f4b8e6`) at 14:04. First page 14:06. Still elevated at the end of the log (14:59).
- **Impact:** p99 went from ~120 ms to ~440–520 ms (alert threshold 300 ms). p50 went from ~38 ms to ~90 ms. RPS stayed flat. Error rate had occasional one-minute spikes to ~0.33% (baseline ≤0.05%), most likely timeouts.
- **Root cause:** `9f4b8e6` (COMP-311) moved `sanctions.lookup()` inside the per-rule loop in `rules/engine.py`. That turned one paid ~10 ms vendor call per payment into one per rule (5×), and it breaks the team rule "never call the sanctions service more than once per payment". The extra calls don't add anything to an audit trail, because the per-rule ctx is thrown away.
- **Fix:** Screen once per payment and pass the same result to every rule (branch `fix/score-latency-sanctions-once`). Regression test `test_sanctions_screened_once_per_payment` asserts exactly one lookup per payment.
- **Prevention:** Add a CI latency budget on `evaluate()`/`score()` that counts calls to external services (sanctions = 1 per payment), so fan-out like this fails before deploy.
