"""Offline adapter checks. Run beside compose.py with python3 -B verify.py."""
import json
import subprocess
import sys
from compose import ROOT, FILES, compose, packet

fallback = compose({}, {})
registry = {"demo-v1": {"lean": {"records": True}, "cutoff": None}}
for task in (*FILES, "missing", "../x", "dates\nrecords", "--help"):
    event = {"task": task, "model": "unknown"}
    expected = compose(event, registry)
    commands = [["sh", "deliver.sh", task], ["bash", "deliver.sh", task],
                ["node", "deliver.mjs", task], [sys.executable, "-B", "compose.py"]]
    for command in commands:
        index = -1 if command[0] == sys.executable else 1
        command[index] = str(ROOT.parent / command[index])
        raw = subprocess.check_output(command, cwd=ROOT.parent.parent, text=True,
            input=json.dumps(dict(event=event, registry=registry)))
        assert raw == expected + "\n", command
    assert "demo-v1" not in expected
    assert (expected == fallback) == (task not in FILES)
event = {"model": "demo-v1", "task": "records", "confirmed": True}
assert compose(event, registry) == ""
assert compose(dict(event, confirmed=False), registry)
assert compose(dict(event, task="dates"), registry)
assert compose(dict(event, model="other"), registry)
# Recover from a missing mapping by recomputing, never by guessing.
text = compose({"task": "inventory"}, {})
old, _ = packet(text)
new, current = packet(compose({"task": "inventory"}, {}))
assert old not in current and current[new] == text
assert packet(text, "4682aa") == packet(text, "4682aa")
print("Adapter parity checks passed. Default, switch, restart and fixed-handle checks passed.")

from render import render

for task in FILES:
    req = {"event": {"model": "synthetic-profile-X", "task": task}}
    direct = render(req)
    assert direct == (ROOT / (task + ".txt")).read_text().strip()
    assert render(req, "reference").endswith("record-check/" + task + ".txt.")
    assert render(req, "fixed") == render(req, "fixed")
    assert render(req, "fresh") != render(req, "fresh")
    for mode in ("fixed", "fresh"):
        result = render(req, mode)
        assert "synthetic-profile-X" not in result
        line, *pairs = result.splitlines()
        selector = line.split()[-1].rstrip(".")
        rules = dict(pair.split(" = ", 1) for pair in pairs)
        assert len(rules) == len(FILES) and rules[selector] == direct
for mode in ("inline", "reference", "fixed", "fresh"):
    assert render({"event": event, "registry": registry}, mode) == ""
    assert render({"event": {"task": "../x"}}, mode) == fallback
print("All four render modes passed, including unknown and omitted coaching.")
