# FinTechCo Claude Code demo kit

All data, names, credentials and incidents are synthetic.

This repo has two parts:

| Ref | Contents |
| --- | --- |
| `main` (tag `demo-start`) | The demo repo Claude Code works in: payments scoring service, console, tests, `CLAUDE.md`, hook, skill |
| `beat-7-done` | Finished Rule impact feature, used by the console worktree in beat 7 |
| `kit` (this branch) | Presenter material: script, walkthrough, build guide, rehearsal notes, `reset-demo.sh`. Kept off `main` so Claude can't read the answer key during the demo |

## Setup

```bash
git clone -b kit https://github.com/jhelfand/CodingInterview ~/fintechco/demo-kit
cd ~/fintechco/demo-kit && ./setup.sh      # clones main into fintechco-demo/, restores logs + fake .env
cd fintechco-demo                          # expect: 1 failed, 24 passed
```

For the live run, follow `CLICK-PATH.md`. To build and rehearse, follow `BUILD-WITH-CLAUDE-CODE.md` from Phase 0 (skip the unzip line) and `DEMO-SCRIPT.md`.
