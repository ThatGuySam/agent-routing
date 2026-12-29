# Agent Routing

Start with the task, the evidence you can use, your permissions and the checks you must pass. Add a procedure only where it helps. A question about publication dates can load the cutoff rule and skip inventory and signed records.

Try the [plain-text skill](toolkit/record-check/SKILL.md). If your app already knows the task, it can select the same instructions with shell, Node.js or Python. No model API, package installation or custom harness is required.

[Try two public skills on the same notes](examples/README.md). Ask for a feature tree, then ask what is done. The second request changes which skill the agent reads. A caller with structured item states can also [check a group and select the instruction depth](examples/README.md#check-a-group-when-the-host-knows-its-members).

## Try an example

From the repository root, give an agent that can read files this prompt.

> Read toolkit/record-check/SKILL.md first. Use its effective and publication date procedure to choose the latest eligible entry as of June 10. A took effect June 8 and was published June 9. B took effect June 9 and was published June 11. C took effect June 8 and was published June 8. Give the letter and explain the tie-break.

The agent should open only [dates.txt](toolkit/record-check/dates.txt) after the skill and choose **A**. B was published too late. A and C share an effective date, and A was published later. In a chat without files, paste [the common checks](toolkit/guidance/always.txt) and dates.txt beside the question.

For scripted use, run any one of these commands. Each prints the same common checks and date procedure.

```sh
sh toolkit/deliver.sh dates --prompt
node toolkit/deliver.mjs dates --prompt
printf '%s\n' '{"event":{"task":"dates"}}' | python3 -B toolkit/render.py --mode prompt
```

Append the output to the task. Keep sources, permissions, acceptance checks and required safeguards in the always-visible instructions.

## Add a route

1. Append a unique name such as `citations` to [routes.txt](toolkit/routes.txt). Use lowercase ASCII letters, digits, underscores and hyphens, one name per line with LF endings.
2. Create `toolkit/record-check/citations.txt` with a short procedure and one check. Keep each procedure on one line for the experimental label maps.
3. Add a condition to [SKILL.md](toolkit/record-check/SKILL.md), for example “If the answer quotes a source, read citations.txt.”
4. Run the checks below. Keep the sample routes for the bundled tests.

Unknown tasks get a generic verification reminder. The folder and route list must be trusted. Task input selects an allowed name and cannot supply an arbitrary path.

## Host selection

If the caller has evidence that this setup handles a task unaided, it can omit optional coaching. Keep that evidence outside the agent. Only omit coaching when the task already includes every eligibility, tie-break and output rule. The date example above needs dates.txt for its tie-break. This records example assumes a successful host test for the current task, tools and runtime.

```python
from toolkit.compose import prompt

event = {"task": "records", "state": "ready", "tested_task": "records"}
task = "Count IDs whose last signed size is at least 10. Ignore drafts. X signed 12, then signed 8. Y signed 10. Return the count."
print(task, prompt(event), sep="\n")  # Expected answer 1
print(prompt({**event, "state": "failed-check"}))  # Checks, repair step and procedure
```

Rebuild the event on every call. Drop the match after a switch, fallback or restart. Leave it out when uncertain. A task description or a model saying it can do the job cannot establish a match. The [host guide](docs/host-guide.md) covers Python, Node, shell, trusted registries and error recovery. Try `python3 -B -m examples.verified_host` to see how a [session](examples/verified_host.py) drops a match after a failed check.

When you already supply the required checks, pass one of these optional guidance modes to `python3 -B toolkit/render.py --mode MODE` using the JSON input from the date example.

| Mode | What enters the prompt |
|---|---|
| inline (default) | Selected procedure only |
| reference | One file instruction, relative to the repository root |
| fixed | All procedures with stable opaque labels and one selection |
| fresh | All procedures with randomized labels and one selection |

The last two modes expose all alternatives. A failed check or missing evidence brings recovery instructions inline. Labels grant no authority and provide no secrecy. Use inline mode for the smallest context. To keep rules private, run the selector outside the agent's accessible workspace.

## Test it

Run `python3 -B toolkit/verify.py` with Python 3.9+, Node.js 18+, sh and Bash available. The offline checks cover adapter agreement, invalid routes, model changes, lost handles and output modes. They make no inference calls. Run `python3 -B examples/verify.py` to check the supplied-note examples and `python3 -B -m examples.verify_host` for the session example. Test the agent's final answer separately from whether it loaded the right file.
