"""A caller that already knows the intent can skip the routing prompt."""
import argparse
from pathlib import Path

SKILLS = {"organize": "sams-tree", "progress": "sams-status"}
DETAIL = {"organize": "branches.md", "progress": "evidence.md"}
DEPTHS = ("full", "core", "detail")


def route(intent, inline=False, depth="full"):
    skill = SKILLS[intent]
    if depth not in DEPTHS:
        raise ValueError("Unknown depth")
    if depth == "full":
        folder = Path("examples") / "skills" / skill
        if not inline:
            return f"Read {folder.as_posix()}/SKILL.md and follow its tree format."
        sources = ["SKILL.md", "references/tree-format.md"]
    else:
        folder = Path("examples") / "route-supplied-notes"
        sources = [f"{intent}.md"]
        if depth == "detail":
            sources.append(DETAIL[intent])
        if not inline:
            return "Read " + " and ".join((folder / name).as_posix() for name in sources) + "."

    root = Path(__file__).resolve().parent.parent / folder
    return "\n\n".join(f"## {name}\n\n{(root / name).read_text(encoding='utf-8').strip()}"
                       for name in sources)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intent", choices=SKILLS)
    parser.add_argument("--inline", action="store_true", help="print selected instructions in full")
    parser.add_argument("--depth", choices=DEPTHS, default="full",
                        help="original skill (default), short core, or core with extra guidance")
    args = parser.parse_args()
    print(route(args.intent, args.inline, args.depth))
