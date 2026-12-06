#!/usr/bin/env bash
# Reset the demo repo to its starting state before each rehearsal.
# Keeps ignored files (.env, logs) in place.
set -euo pipefail
cd "$(dirname "$0")/fintechco-demo"
git checkout -q main
git reset -q --hard demo-start
git clean -qfd
rm -rf charts runtime
# Beat 7 console worktree keeps its own live feedback; clear it too so R-17 reads 85% again.
rm -rf ../fintechco-console/runtime
echo "Reset to demo-start. Expect: 1 failed, 24 passed. Restart the API if it was running."
python3 -m pytest -q 2>/dev/null | tail -1 || true
