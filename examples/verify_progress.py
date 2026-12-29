"""Offline controls for the optional group check. Run as a module."""
from itertools import combinations, product

from examples.check_progress import STATES, check_group
from examples.route import route

if not __debug__:
    raise SystemExit("Run without Python optimization so checks remain active.")


def exhaustive(children):
    results = set()
    for assignment in product(*children):
        results.add(assignment[0] if len(set(assignment)) == 1 else "in-progress")
    return next(iter(results)) if len(results) == 1 else "needs-info"


sets = [set(c) for n in range(1, 4) for c in combinations(sorted(STATES), n)]
tested = 0
for size in range(1, 5):
    for group in product(sets, repeat=size):
        result = check_group(group)
        assert result.expected == exhaustive(group)
        assert result.matches is None
        assert result.depth == ("detail" if any(len(s) > 1 for s in group) else "core")
        assert check_group(group, draft=result.expected).matches is True
        tested += 1

complete = [{"done"}, {"done"}]
assert check_group(complete, draft="done").guidance() == route("progress", True, "core")
assert check_group([{"done"}, STATES]).expected == "needs-info"
assert check_group([{"in-progress"}, STATES]).expected == "in-progress"
assert check_group([{"done"}, {"not-started"}, STATES]).expected == "in-progress"
assert check_group(complete, draft="needs-info").matches is False
for change in (dict(collapsed=True), dict(review_evidence=True), dict(draft="needs-info")):
    assert check_group(complete, **change).guidance() == route("progress", True, "detail")

for bad in (None, [], [set()], ["done"], [{"unknown"}], [{"done"}, {"DONE"}]):
    try:
        check_group(bad)
    except ValueError:
        continue
    raise AssertionError(bad)
for bad in (dict(collapsed=0), dict(review_evidence="yes")):
    try:
        check_group(complete, **bad)
    except ValueError:
        continue
    raise AssertionError(bad)

print(f"Checked {tested} possible groups against exhaustive assignment, plus routing and input checks.")
