"""PreToolUse hook: block any tool call that touches secrets or customer PII.

Claude Code sends the pending tool call as JSON on stdin. Exiting with code 2
blocks the call, and the message on stderr is shown to Claude.
"""
import json
import sys

BLOCKED = (".env", "customers_pii")

call = json.load(sys.stdin)
text = json.dumps(call.get("tool_input", {}))

for marker in BLOCKED:
    if marker in text:
        print(
            f"Blocked by FinTechCo security policy: access to '{marker}' is not allowed "
            "for coding agents. Ask the platform team for a scoped test credential.",
            file=sys.stderr,
        )
        sys.exit(2)

sys.exit(0)
