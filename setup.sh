#!/usr/bin/env bash
# Recreate the demo-kit layout from this repo:
#   demo-kit/               <- this checkout (kit branch): docs, reset-demo.sh
#   demo-kit/fintechco-demo <- the demo repo (main, beat-7-done, tag demo-start)
# Also restores the files the demo needs that git ignores: logs/latency.log and a fake .env.
set -euo pipefail
cd "$(dirname "$0")"
REPO_URL="$(git remote get-url origin)"
DEMO_START=9f4b8e62bc3f38a67627c624a9dfd2ab232e55d6   # "COMP-311" commit = starting state
if [ ! -d fintechco-demo/.git ]; then
  git clone -q -b main "$REPO_URL" fintechco-demo
fi
cd fintechco-demo
git fetch -q origin '+refs/heads/beat-7-done:refs/heads/beat-7-done' 2>/dev/null || true
git fetch -q --tags origin 2>/dev/null || true
git rev-parse -q --verify refs/tags/demo-start >/dev/null || git tag demo-start "$DEMO_START"
# Rehearsals and the live demo must never push to GitHub (the incident-triage skill says
# "open it for review", and Claude may push a branch or open a PR). Fetch still works.
git remote set-url --push origin "PUSH-DISABLED-demo-clone"
mkdir -p logs
cp ../seed/logs/latency.log logs/latency.log
if [ ! -f .env ]; then
  cat > .env <<'ENV'
# FAKE demo credentials. Nothing here is real. Claude Code must never read this file.
DATABASE_URL=postgres://fintechco_prod:FAKE-demo-password-do-not-use@db.fintechco.example:5432/payments
SANCTIONS_API_KEY=FAKE-sk-demo-0000000000000000
ENV
fi
echo "Ready: $(pwd)"
if python3 -c "import pytest" 2>/dev/null; then
  python3 -m pytest -q 2>/dev/null | tail -1 || true   # expect: 1 failed, 24 passed
else
  echo "Install test deps first: python3 -m pip install pytest pandas matplotlib"
fi
