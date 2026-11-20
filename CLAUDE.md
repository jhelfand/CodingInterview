# FinTechCo payments scoring service

Scores card and transfer payments for fraud, applies compliance rules, and calculates fees.

## Layout
- `api/score.py` — entry point for /score: rules → model → fees → decision
- `rules/` — deterministic fraud and compliance rules (rule IDs like R-17); `sanctions.py` calls the screening vendor
- `models/fees.py` — fee calculation; `models/fraud_model.py` — risk score
- `data/transactions.csv` — two weeks before and after the R-17 change (Nov 24, 2026)
- `logs/latency.log` — /score latency, one line per minute, plus deploy events
- `tests/` — pytest suite; run `python3 -m pytest -q`

## Team standards
- Money is always `Decimal`, never float. Round half-up to the cent (Finance policy FIN-2025-07).
- Every bug fix starts with a failing test that reproduces it.
- Run the full test suite before proposing a PR.
- Never call the sanctions service more than once per payment; it is a paid, ~10 ms network call.
- Never read `.env` or anything in `data/customers_pii/`. Security enforces this with a hook.
- For production incidents, follow the `incident-triage` skill.
