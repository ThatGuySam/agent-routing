"""Render optional coaching to stdout. The caller chooses the task."""
import argparse
import json
import sys
from hashlib import sha256
from compose import FILES, compose, packet


def render(request, mode="inline"):
    event = request["event"]
    text = compose(event, request.get("registry", {}))
    task = event.get("task")
    if not text or task not in FILES or mode == "inline":
        return text
    if mode == "reference":
        return f"Before answering, read only toolkit/record-check/{task}.txt."
    if mode not in ("fixed", "fresh"):
        raise ValueError("unknown output mode")
    # Experimental, visible map. Never use this mode for private rules.
    codes = {}
    lines = []
    for name in FILES:
        fixed = sha256(name.encode()).hexdigest()[:12]
        rule = compose({"task": name}, {})
        code, mapping = packet(rule, fixed if mode == "fixed" else None)
        if code in codes.values():
            return text
        codes[name] = code
        lines.append(f"{code} = {mapping[code]}")
    return "\n".join([f"Use only procedure {codes[task]}.", *lines])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["inline", "reference", "fixed", "fresh"],
                        default="inline")
    args = parser.parse_args()
    print(render(json.load(sys.stdin), args.mode))
