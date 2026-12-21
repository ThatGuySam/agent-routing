"""Host-side selection. Send only the returned text to the agent."""
import json
from pathlib import Path
import re
import secrets
import sys

ROOT = Path(__file__).resolve().parent / "record-check"
FILES = tuple((ROOT.parent / "routes.txt").read_text(encoding="utf-8").splitlines())
if not FILES or len(set(FILES)) != len(FILES) or any(
    not re.fullmatch("[a-z0-9_-]+", name) for name in FILES
):
    raise ValueError("Use one unique route per line in routes.txt")


def compose(event, registry):
    task = event.get("task")
    if task not in FILES:
        return "Apply the stated rules and verify the answer against the supplied evidence."
    model = event.get("model")
    profile = registry.get(model, {}) if isinstance(model, str) else {}
    if event.get("confirmed") is True and profile.get("lean", {}).get(task) is True:
        return ""
    return (ROOT / (task + ".txt")).read_text(encoding="utf-8").strip()


def packet(text, fixed=None):
    """Use only if the interface needs a handle. Mapping lives for this call."""
    code = fixed or secrets.token_hex(6)
    return code, {code: text}


if __name__ == "__main__":
    request = json.load(sys.stdin)
    print(compose(request["event"], request.get("registry", {})))
