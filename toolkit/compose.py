"""Host-side selection. Send only the returned text to the agent."""
from functools import cache
import json
from pathlib import Path
import re
import secrets
import sys

ROOT = Path(__file__).resolve().parent / "record-check"
RECOVERY = ("missing-evidence", "failed-check")


def _read(path):
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        raise ValueError(f"Cannot read {path.relative_to(ROOT.parent)}") from None
    if not text.strip():
        raise ValueError(f"Empty file: {path.relative_to(ROOT.parent)}")
    return text


@cache
def routes():
    names = tuple(_read(ROOT.parent / "routes.txt").splitlines())
    if len(set(names)) != len(names) or any(
        not re.fullmatch("[a-z0-9_-]+", name) for name in names
    ):
        raise ValueError("Use one unique route per line in routes.txt")
    return names


def __getattr__(name):
    # Preserve the original public tuple without requiring disk I/O at import.
    if name == "FILES":
        return routes()
    raise AttributeError(name)


def _guidance(name):
    return _read(ROOT.parent / "guidance" / (name + ".txt")).strip()


def _mapping(value):
    return value if isinstance(value, dict) else {}


def _can_omit(event, registry):
    """Only the caller can attest to a current match for this task."""
    task = event.get("task")
    if "tested_task" in event:
        return ("model" not in event and "confirmed" not in event
                and event.get("state") == "ready" and event["tested_task"] == task)
    model = event.get("model")
    if not isinstance(model, str) or not model.strip() or event.get("confirmed") is not True:
        return False
    profile = _mapping(_mapping(registry).get(model))
    return _mapping(profile.get("lean")).get(task) is True


def compose(event, registry=None):
    """Optional instructions only. The caller supplies all mandatory rules."""
    event = _mapping(event)
    task = event.get("task")
    state = event.get("state", "ready")
    if task not in routes():
        rule = _guidance("unknown")
    elif state == "ready" and _can_omit(event, registry):
        return ""
    else:
        rule = _read(ROOT / (task + ".txt")).strip()
    if state in RECOVERY:
        return _guidance(state) + "\n" + rule
    return rule


def prompt(event, registry=None):
    """Keep the common checks even when optional instructions are omitted."""
    # The older compose() API allows runtime matches without a task state.
    current = registry if _mapping(event).get("state") == "ready" else None
    return "\n".join(filter(None, (_guidance("always"), compose(event, current))))


def packet(text, fixed=None):
    """Use only if the interface needs a handle. Mapping lives for this call."""
    code = fixed or secrets.token_hex(6)
    return code, {code: text}


def read_request():
    try:
        request = json.load(sys.stdin)
    except ValueError:
        raise SystemExit("Expected JSON on standard input.") from None
    if not isinstance(request, dict) or "event" not in request:
        raise SystemExit("Expected a JSON object with an event field.")
    return request


if __name__ == "__main__":
    request = read_request()
    try:
        print(compose(request["event"], request.get("registry", {})))
    except ValueError as error:
        raise SystemExit(str(error)) from None
