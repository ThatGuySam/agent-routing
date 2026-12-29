"""Optional in-memory example. Run python3 -B -m examples.verified_host."""
from dataclasses import dataclass

from toolkit.compose import RECOVERY, prompt, routes


@dataclass(frozen=True)
class Setup:
    task: str
    revision: str
    toolset: str
    confirmed_runtime: str


class Session:
    """Create a new session on startup and every switch or fallback."""

    def __init__(self):
        self._tested = None

    def record(self, setup, *, passed, unaided):
        """Only the host that ran the check can attest to its result."""
        self._tested = None
        fields = (setup.revision, setup.toolset, setup.confirmed_runtime)
        if (passed is True and unaided is True and setup.task in routes()
                and all(isinstance(value, str) and value.strip() for value in fields)):
            self._tested = setup

    def event(self, current, state=None):
        """Send only public route information to the selector."""
        event = {"task": current.task if current.task in routes() else ""}
        if state in ("ready", *RECOVERY):
            event["state"] = state
        if state == "ready" and current == self._tested:
            event["tested_task"] = current.task
        else:
            self._tested = None
        return event


if __name__ == "__main__":
    # Fictional host inputs. The task itself must include all required rules.
    session = Session()
    current = Setup("records", "rules-1", "tools-1", "runtime-1")
    session.record(current, passed=True, unaided=True)
    for heading, state in (("After an unaided pass", "ready"),
                           ("After a failed check", "failed-check"),
                           ("Ready again, awaiting a new check", "ready")):
        # The headings are for this demonstration. Send only the prompt.
        print(heading)
        print(prompt(session.event(current, state)), end="\n\n")
