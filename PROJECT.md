# Agent Routing

- `Tease:` Select one procedure for a task.

- `Lede:` The public project distributes instructions and optional local adapters.

- `Why it matters:` The caller controls which facts enter the prompt.

- `Go deeper:` See the [guide](README.md) and [release log](docs/plans/2026-12-21-routing.md).

## Status

Active. The release log tracks verification and next steps.

## Architecture contract

The caller supplies the task. The route names in toolkit/routes.txt select trusted local text files under toolkit/record-check. Processes exit after printing the result. Git holds the durable sources. Recompute each response on demand. There is no service, installation step or database.

## Commands and effects

| Command | Effect |
|---|---|
| `sh toolkit/deliver.sh dates` | Read one example |
| `python3 -B toolkit/verify.py` | Run the offline checks with Python, Node, sh and Bash |
| `git diff --check` | Check changed files only |
| `git push origin main` | Publish reviewed changes to GitHub with owner authorization |

## Environments and publication

Public source only at ThatGuySam/agent-routing. No runtime deploy on push. Keep service credentials, private registries, evaluations and session logs outside this repository. Fix published source with a follow-up commit.
