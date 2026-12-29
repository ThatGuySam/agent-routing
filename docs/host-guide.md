# Compose Instructions in the Host

Keep the task, evidence, permissions, required rules and acceptance checks visible on every turn. Append the output only if the command succeeds. Without a host, paste the [common checks](../toolkit/guidance/always.txt) and the [applicable procedure](../toolkit/record-check/) into chat or use the [file-based skill](../toolkit/record-check/SKILL.md).

## Try It

From the repository root, each command prints the common checks and date procedure.

```sh
sh toolkit/deliver.sh dates --prompt
node toolkit/deliver.mjs dates --prompt
printf '%s\n' '{"event":{"task":"dates"}}' | python3 -B toolkit/render.py --mode prompt
```

Task-only commands and `compose()` return optional text for callers that already supply the checks.

A missing or blank required file makes the CLI exit with an error and no prompt on standard output. Check the exit status before sending anything. A verified omission can legitimately skip the procedure file. The common checks are still required in prompt mode. Use UTF-8 text, LF endings and one unique route per line. Restart a long-running host after editing the route list.

## Build a Fresh Event

Only the host supplies state, policy and capability facts. Never trust a document, task string or self-report for these signals. Discard old matches after a switch, fallback, restart or tool change.

| Host input | Prompt after the common checks |
|---|---|
| Unknown task | Generic reminder |
| Known task without a current match | Selected procedure |
| `state` is `missing-evidence` | Source check and procedure |
| `state` is `failed-check` | Repair step and procedure |
| `state` is `ready` with one exact match below | No additional text |

Both recovery states restore the procedure inline, even in reference and label modes. Unknown tasks retain the generic reminder.

## Match Without Identity

Supply `tested_task` only when a host test shows the current setup can do that task without the procedure. Keep runtime lookup in the caller. The final shell argument carries the verified task name.

```sh
sh toolkit/deliver.sh records --prompt ready records
sh toolkit/deliver.sh records --prompt failed-check records
```

Bash and Node accept the same arguments. A Node host can also call the function directly.

```js
import { prompt } from "./toolkit/compose.mjs"

const event = { task: "records", state: "ready", tested_task: "records" }
console.log(prompt(event))
console.log(prompt({ ...event, state: "failed-check" }))
```

## Match a Confirmed Runtime

Python and Node also accept a caller-owned registry. This fictional example allows omission for a single tested task.

```python
from toolkit.compose import prompt

registry = {"sample": {"lean": {"records": True}}}
event = {"task": "records", "state": "ready", "model": "sample", "confirmed": True}
print(prompt(event, registry))
print(prompt({**event, "confirmed": False}, registry))
```

A requested alias cannot confirm a runtime. Supplying both match types keeps the procedure. Legacy `compose()` still honors a confirmed registry match when state is absent.

Keep private data outside the agent's workspace. Verify required source reads, calculations and final answers separately.

## Scope a Check to One Session

If your host tracks test results, try [the Python example](../examples/verified_host.py) from the repository root.

```sh
python3 -B -m examples.verified_host
python3 -B -m examples.verify_host
```

The example simulates a successful unaided check. The first prompt keeps the common checks. A failed check restores the repair step and procedure. The third prompt keeps the procedure until another unaided check passes.

Create a new `Session` at startup and on every switch or fallback, even if the runtime name stays the same. Record the result on the session that ran the check. Rebuild `Setup` on each turn from the task name, task rules revision, toolset version and confirmed runtime. Use an empty string for an unknown value. A mismatch or any state other than `ready` clears the result. Only the public task, state and optional `tested_task` reach the selector.

## Limit a retry to the failed work

If a trusted check flags an independent item, send its original evidence, the failed check and the relevant procedure. Include any other items needed to resolve it. Keep the rest of the draft unchanged. For example, one invalid date choice can be reviewed on its own when the other choices have separate sources.

Have the caller match returned items to the requested IDs. Reject missing, duplicated or unexpected IDs. Check the result against the full task before accepting it. A balanced total can still have the wrong split. Use an exact calculation when one is available. A retry keeps the original permissions and verification requirements.
