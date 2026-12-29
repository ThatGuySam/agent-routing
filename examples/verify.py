"""Check instructions delivered by the examples CLI without a model or network."""
from pathlib import Path
import re
import subprocess
import sys

if not __debug__:
    raise SystemExit("Run without Python optimization so checks remain active.")

ROOT = Path(__file__).resolve().parent.parent


router = ROOT / "examples/route-supplied-notes"
guide = (router / "SKILL.md").read_text(encoding="utf-8")
frontmatter = guide.split("---", 2)[1]
paths_in_guide = [re.findall(r"\]\(([^)]+)\)", line)
                  for line in guide.splitlines() if line.startswith("- ")]
assert len(paths_in_guide) == 2
assert len(guide.split()) < 200
assert f"name: {router.name}" in frontmatter.splitlines()
assert any(line.startswith("description: ") for line in frontmatter.splitlines())


def run(*args, valid=True):
    result = subprocess.run([sys.executable, "-B", "examples/route.py", *args],
                            cwd=ROOT, capture_output=True, encoding="utf-8")
    if valid:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode == 2 and not result.stdout, args
    return result.stdout.strip()


def contents(paths):
    return "\n\n".join(f"## {name}\n\n{(ROOT / folder / name).read_text(encoding='utf-8').strip()}"
                       for folder, name in paths)


for intent, skill, detail in (("organize", "sams-tree", "branches.md"),
                              ("progress", "sams-status", "evidence.md")):
    assert [f"{intent}.md", detail] in paths_in_guide
    folder = f"examples/skills/{skill}"
    assert run(intent) == f"Read {folder}/SKILL.md and follow its tree format."
    original = contents([(folder, "SKILL.md"), (folder, "references/tree-format.md")])
    assert run(intent, "--inline") == run(intent, "--depth", "full", "--inline") == original

    for depth in ("core", "detail"):
        paths = [("examples/route-supplied-notes", f"{intent}.md")]
        if depth == "detail":
            paths.append(("examples/route-supplied-notes", detail))
        args = (intent, "--depth", depth)
        assert run(*args) == "Read " + " and ".join(f"{p}/{n}" for p, n in paths) + "."
        inline = run(*args, "--inline")
        assert inline == contents(paths)
        assert len(inline.split()) < 200
        print(intent, depth, len(inline.split()), "words including headings")

run("../progress", valid=False)
run("progress", "--depth", "../detail", valid=False)
print("Example selector checks passed.")
