#!/usr/bin/env bash
# Recreate the demo-kit layout from this repo:
#   demo-kit/               <- this checkout (kit branch): docs, reset-demo.sh
#   demo-kit/fintechco-demo <- the demo repo (main, beat-7-done, tag demo-start)
# Also restores the files the demo needs that git ignores: logs/latency.log and a fake .env.
set -euo pipefail
cd "$(dirname "$0")"
REPO_URL="$(git remote get-url origin)"
if [ ! -d fintechco-demo/.git ]; then
  git clone "$REPO_URL" fintechco-demo
fi
cd fintechco-demo
git fetch -q origin 'refs/tags/*:refs/tags/*' '+refs/heads/beat-7-done:refs/heads/beat-7-done' 2>/dev/null || git fetch -q --tags origin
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
python3 -m pytest -q 2>/dev/null | tail -1 || echo "Install pytest: python3 -m pip install pytest pandas matplotlib"
