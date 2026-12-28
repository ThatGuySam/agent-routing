"""Offline delivery checks. Run with python3 -B toolkit/verify.py."""
import json
import subprocess
import sys
from compose import FILES, ROOT, compose, packet, prompt
from render import MODES, render

if not __debug__:
    raise SystemExit("Run without Python optimization so checks remain active.")

TOOLKIT = ROOT.parent
HOSTS = (("sh", "deliver.sh"), ("bash", "deliver.sh"), ("node", "deliver.mjs"))


def read(path):
    return path.read_text(encoding="utf-8").strip()


always = read(TOOLKIT / "guidance/always.txt")
unknown = read(TOOLKIT / "guidance/unknown.txt")
missing = read(TOOLKIT / "guidance/missing-evidence.txt")
failed = read(TOOLKIT / "guidance/failed-check.txt")
rules = {task: read(ROOT / (task + ".txt")) for task in FILES}
assert always in read(ROOT / "SKILL.md")
assert all((always, unknown, missing, failed, *rules.values()))


def check_cli(task, expected, *options):
    event = {"task": task}
    commands = [[host, str(TOOLKIT / script), task, *options] for host, script in HOSTS]
    if options:
        event.update(zip(("state", "tested_task"), options[1:]))
        commands.append([sys.executable, "-B", str(TOOLKIT / "render.py"), "--mode", "prompt"])
    else:
        commands.append([sys.executable, "-B", str(TOOLKIT / "compose.py")])
    for command in commands:
        result = subprocess.check_output(command, cwd=TOOLKIT.parent, text=True,
                                         input=json.dumps({"event": event}))
        assert result == expected + "\n", command


for task in (*FILES, "", "missing", "../x", "dates\nrecords", "--prompt", "--help"):
    rule = rules.get(task, unknown)
    check_cli(task, rule)
    check_cli(task, always + "\n" + rule, "--prompt")
    check_cli(task, always if task in FILES else always + "\n" + unknown,
              "--prompt", "ready", task)

records = rules["records"]
normal = always + "\n" + records
for state, reminder in (("missing-evidence", missing), ("failed-check", failed)):
    check_cli("records", always + "\n" + reminder + "\n" + records, "--prompt", state, "records")
check_cli("records", normal, "--prompt", "ready", "dates")
check_cli("records", normal, "--prompt", "../always", "records")
for host, script in HOSTS:
    for args in (["--unknown"], ["--prompt", "ready", "records", "extra"]):
        result = subprocess.run([host, TOOLKIT / script, "records", *args], capture_output=True)
        assert result.returncode and not result.stdout
for script in ("compose.py", "render.py"):
    for raw in ("{", "[]", '{"registry":{"sample":{}}}'):
        result = subprocess.run([sys.executable, "-B", TOOLKIT / script], input=raw,
                                capture_output=True, text=True)
        assert result.returncode and not result.stdout and "sample" not in result.stderr
print("Task and prompt delivery agree across Python, Node, sh and Bash.")

# Use the same long-lived host for consecutive requests. Every answer must match
# public text exactly, including after switching tasks or losing confirmation.
registry = {"sample": {"lean": {"records": True}}}
runtime = dict(task="records", state="ready", model="sample", confirmed=True)
tested = dict(task="records", state="ready", tested_task="records")
cases = []


def check(event, expected, policy=registry):
    request = dict(event=event, registry=policy)
    assert prompt(event, policy) == render(request, "prompt") == expected, event
    cases.append((request, expected))


check(runtime, always)
check(dict(runtime, model="other"), normal)
check(dict(runtime, task="dates"), always + "\n" + rules["dates"])
check(dict(runtime, tested_task="records"), normal)
check({k: v for k, v in runtime.items() if k != "state"}, normal)
check(tested, always)
check(dict(tested, task="dates"), always + "\n" + rules["dates"])
check(dict(task="records", tested_task="records"), normal)
check(dict(task="records", state="ready"), normal)
for value in (None, False, 1, "true", [], {}):
    check(dict(runtime, confirmed=value), normal)
    check(dict(runtime, state=value), normal)
    check(dict(tested, tested_task=value), normal)
    check(runtime, normal, {"sample": {"lean": {"records": value}}})
    check(runtime, normal, {"sample": {"lean": value}})
    check(runtime, normal, {"sample": value})
    check(runtime, normal, value)
    check(value, always + "\n" + unknown)
    check(dict(tested, task=value, tested_task=value), always + "\n" + unknown)
for state, reminder in (("missing-evidence", missing), ("failed-check", failed)):
    for source in (runtime, tested):
        event = dict(source, state=state)
        recovery = reminder + "\n" + records
        check(event, always + "\n" + recovery)
        for mode in ("inline", "reference", "fixed", "fresh"):
            assert render(dict(event=event, registry=registry), mode) == recovery
    check(dict(task="../x", state=state), always + "\n" + reminder + "\n" + unknown)
check(runtime, always)
subprocess.run(["node", "--input-type=module", "-e", """
import { strictEqual } from "node:assert"
import { readFileSync } from "node:fs"
import { prompt } from "./compose.mjs"
for (const [{event, registry}, expected] of JSON.parse(readFileSync(0, "utf8"))) {
  strictEqual(prompt(event, registry), expected)
}
"""], cwd=TOOLKIT, input=json.dumps(cases), text=True, check=True)
print("Runtime, anonymous capability, recovery and malformed input checks passed.")

# Recover from a missing mapping by recomputing, never by guessing.
text = compose({"task": "inventory"})
old, _ = packet(text)
new, current = packet(compose({"task": "inventory"}))
assert old not in current and current[new] == text
assert packet(text, "4682aa") == packet(text, "4682aa")
for task in FILES:
    req = {"event": {"model": "synthetic-profile-X", "task": task}}
    direct = render(req)
    assert direct == rules[task]
    assert render(req, "reference").endswith("record-check/" + task + ".txt.")
    assert render(req, "fixed") == render(req, "fixed")
    assert render(req, "fresh") != render(req, "fresh")
    for mode in ("fixed", "fresh"):
        result = render(req, mode)
        assert "synthetic-profile-X" not in result
        line, *pairs = result.splitlines()
        selector = line.split()[-1].rstrip(".")
        mapping = dict(pair.split(" = ", 1) for pair in pairs)
        assert len(mapping) == len(FILES) and mapping[selector] == direct
legacy = dict(task="records", model="sample", confirmed=True)
for mode in MODES:
    assert render(dict(event=legacy, registry=registry), mode) == (normal if mode == "prompt" else "")
    assert render({"event": {"task": "../x"}}, mode) == (
        always + "\n" + unknown if mode == "prompt" else unknown)
print("All render modes, restart and fixed-handle checks passed.")
