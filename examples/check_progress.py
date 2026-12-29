"""Route and check one group from trusted item states. No inference or file writes."""
from dataclasses import dataclass
from typing import Optional

from examples.route import route

STATES = frozenset({"not-started", "in-progress", "done"})


@dataclass(frozen=True)
class GroupCheck:
    expected: str
    matches: Optional[bool]
    depth: str

    def guidance(self):
        return route("progress", inline=True, depth=self.depth)


def check_group(children, *, collapsed=False, review_evidence=False, draft=None):
    """Each child is a nonempty set of possible states under the same finish line.

    Include hidden items. Assume independent possibilities. All equal states
    carry through, and any mixture counts as in progress. A partial group is
    insufficient. The caller must know its membership before using this check.
    """
    if not isinstance(children, (list, tuple)) or not children:
        raise ValueError("Supply a nonempty list or tuple of child state sets")
    if type(collapsed) is not bool or type(review_evidence) is not bool:
        raise ValueError("Use booleans for collapsed and review_evidence")

    outcomes = set()
    detail = collapsed or review_evidence
    for choices in children:
        if not isinstance(choices, (set, frozenset)) or not choices or not choices <= STATES:
            raise ValueError("Each child needs a nonempty set of allowed states")
        detail |= len(choices) > 1
        # Keep at most three possibilities, regardless of group size.
        if not outcomes:
            outcomes = set(choices)
        else:
            outcomes = {a if a == b else "in-progress" for a in outcomes for b in choices}

    expected = next(iter(outcomes)) if len(outcomes) == 1 else "needs-info"
    matches = None if draft is None else draft == expected
    depth = "detail" if detail or matches is False else "core"
    return GroupCheck(expected, matches, depth)


if __name__ == "__main__":
    # Fictional release checklist. All children count, including hidden work.
    for items in ([{"done"}, {"done"}], [{"done"}, STATES],
                  [{"done"}, {"in-progress"}, STATES]):
        print(check_group(items, draft="done"))
