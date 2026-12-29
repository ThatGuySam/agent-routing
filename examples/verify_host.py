"""Offline checks. Run python3 -B -m examples.verify_host from the repository root."""
from dataclasses import replace
import json
import subprocess
import sys

from examples.verified_host import Session, Setup
from toolkit.compose import ROOT, prompt

if not __debug__:
    raise SystemExit("Run without Python optimization so checks remain active.")

toolkit = ROOT.parent
guidance = toolkit / "guidance"


def read(path):
    return path.read_text(encoding="utf-8").strip()


always = read(guidance / "always.txt")
records = read(ROOT / "records.txt")
full = always + "\n" + records
current = Setup("records", "rules-1", "tools-1", "runtime-1")
ready = {"task": "records", "state": "ready"}


def check(event, public, expected):
    assert event == public
    assert prompt(event) == expected
    args = [event["task"], "--prompt"]
    args += [event[key] for key in ("state", "tested_task") if key in event]
    for command in (["sh", toolkit / "deliver.sh", *args],
                    ["node", toolkit / "deliver.mjs", *args],
                    [sys.executable, "-B", toolkit / "render.py", "--mode", "prompt"]):
        result = subprocess.check_output(command, text=True, input=json.dumps({"event": event}))
        assert result == expected + "\n", command


def tested():
    session = Session()
    session.record(current, passed=True, unaided=True)
    return session


session = tested()
for _ in range(2):
    check(session.event(current, "ready"), dict(ready, tested_task="records"), always)
# A restart, switch or fallback starts empty, even with identical labels.
check(Session().event(current, "ready"), ready, full)

for field in ("revision", "toolset", "confirmed_runtime"):
    session = tested()
    changed = replace(current, **{field: getattr(current, field).upper()})
    check(session.event(changed, "ready"), ready, full)
    assert session.event(current, "ready") == ready
    for value in (None, "", " ", 1, []):
        incomplete = replace(current, **{field: value})
        session.record(incomplete, passed=True, unaided=True)
        assert session.event(incomplete, "ready") == ready

check(tested().event(replace(current, task="dates"), "ready"),
      dict(ready, task="dates"), always + "\n" + read(ROOT / "dates.txt"))
check(tested().event(replace(current, task="../unknown"), "ready"),
      dict(ready, task=""), always + "\n" + read(guidance / "unknown.txt"))

for value in (False, 1, "true", None):
    for passed, unaided in ((value, True), (True, value)):
        session = tested()
        session.record(current, passed=passed, unaided=unaided)
        assert session.event(current, "ready") == ready

for state in (None, "invalid", "missing-evidence", "failed-check"):
    session = tested()
    public = {"task": "records"}
    expected = full
    if state in ("missing-evidence", "failed-check"):
        public["state"] = state
        expected = "\n".join((always, read(guidance / (state + ".txt")), records))
    check(session.event(current, state), public, expected)
    assert session.event(current, "ready") == ready

print("Session checks passed across Python, Node and sh.")
