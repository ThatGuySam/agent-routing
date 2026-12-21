# Agent Routing

- `Tease:` Give an agent just the instructions the current task needs.

- `Lede:` Start with a [plain-text skill](toolkit/record-check/SKILL.md). If your app knows the task already, select the same instructions with shell, Node.js or Python. No model API, package install or custom harness required.

- `Why it matters:` A question about publication dates needs a cutoff rule. It can skip instructions about inventory and signed records. Your host can also omit optional guidance without telling the agent what model it is.

- `Go deeper:` [Try an example](#try-an-example) · [Add a route](#add-a-route) · [Host selection](#host-selection) · [Test it](#test-it)

## Try an example

For a file-reading agent, preserve the path of the [record-check folder](toolkit/record-check) and this prompt.

> Read toolkit/record-check/SKILL.md. Choose the latest eligible entry as of June 10. Both dates must be on or before June 10. Entry A took effect June 8 and was published June 9. Entry B took effect June 9 and was published June 11. Return the letter and your reason.

The agent should open only [dates.txt](toolkit/record-check/dates.txt) after the skill and choose **A**. B was published too late. In a chat without files, paste dates.txt beside the question.

For scripted use, run any one of these commands from the repository root. Each prints the same procedure to standard output.

```sh
sh toolkit/deliver.sh dates
node toolkit/deliver.mjs dates
printf '%s\n' '{"event":{"task":"dates"}}' | python3 -B toolkit/render.py
```

Append the output to the task. Keep sources, permissions, acceptance checks and required safeguards in the always-visible instructions.

## Add a route

1. Append a unique name such as `citations` to [routes.txt](toolkit/routes.txt). Use lowercase ASCII letters, digits, underscores and hyphens, one name per line with LF endings.
2. Create `toolkit/record-check/citations.txt` with a short procedure and one check. Keep each procedure on one line for the experimental label maps.
3. Add a condition to [SKILL.md](toolkit/record-check/SKILL.md), for example “If the answer quotes a source, read citations.txt.”
4. Run the checks below. Keep the sample routes for the bundled tests.

Unknown tasks get a generic verification reminder. The folder and route list must be trusted. Task input selects an allowed name and cannot supply an arbitrary path.

## Host selection

In Python, call the selector before sending a request. This fictional example assumes the caller has validated a specific model revision for one task.

```python
from toolkit.compose import compose

registry = {"example-v1": {"lean": {"records": True}}}
event = {"task": "records", "model": "example-v1", "confirmed": True}
extra = compose(event, registry)
assert extra == ""
assert compose({**event, "confirmed": False}, registry)
```

Only send the resulting text to the agent. Keep the registry and confirmation signal in trusted caller code. Recompute on each call, including model switches. Unknown models receive ordinary task guidance. The selector does no model detection. A model's self-report cannot establish a confirmed match.

For a host experiment, pass one of these modes to `python3 -B toolkit/render.py --mode MODE` using the JSON input above.

| Mode | What enters the prompt |
|---|---|
| inline (default) | Selected procedure only |
| reference | One file instruction, relative to the repository root |
| fixed | All procedures with stable opaque labels and one selection |
| fresh | All procedures with randomized labels and one selection |

The last two modes expose all alternatives. Labels grant no authority and provide no secrecy. Use inline mode for the smallest context. To keep rules private, run the selector outside the agent's accessible workspace.

## Test it

Run `python3 -B toolkit/verify.py` with Python 3.9+, Node.js 18+, sh and Bash available. The offline checks cover adapter agreement, invalid routes, model changes, lost handles and output modes. They make no inference calls. Test the agent's final answer separately from whether it loaded the right file.
