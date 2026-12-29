"""Render the prompt or optional coaching to stdout. The caller chooses the task."""
import argparse
from hashlib import sha256

if __package__:
    from .compose import RECOVERY, compose, packet, prompt, read_request, routes
else:
    from compose import RECOVERY, compose, packet, prompt, read_request, routes

MODES = ("prompt", "inline", "reference", "fixed", "fresh")


def render(request, mode="inline"):
    if mode not in MODES:
        raise ValueError("unknown output mode")
    event = request["event"]
    registry = request.get("registry", {})
    if mode == "prompt":
        return prompt(event, registry)
    text = compose(event, registry)
    if not text or not isinstance(event, dict) or mode == "inline":
        return text
    task = event.get("task")
    if task not in routes() or event.get("state") in RECOVERY:
        return text
    if mode == "reference":
        return f"Before answering, read only toolkit/record-check/{task}.txt."
    # Experimental, visible map. Never use this mode for private rules.
    codes = {}
    lines = []
    for name in routes():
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
    parser.add_argument("--mode", choices=MODES, default="inline")
    args = parser.parse_args()
    try:
        print(render(read_request(), args.mode))
    except ValueError as error:
        raise SystemExit(str(error)) from None
