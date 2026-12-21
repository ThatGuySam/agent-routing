"""A caller that already knows the intent can skip the routing prompt."""
import argparse
from pathlib import Path

SKILLS = {"organize": "sams-tree", "progress": "sams-status"}


def route(intent, inline=False):
    folder = Path("examples") / "skills" / SKILLS[intent]
    if not inline:
        return f"Read {folder.as_posix()}/SKILL.md and follow its tree format."
    root = Path(__file__).resolve().parent.parent / folder
    sources = ("SKILL.md", "references/tree-format.md")
    return "\n\n".join(f"## {name}\n\n{(root / name).read_text(encoding='utf-8').strip()}"
                       for name in sources)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("intent", choices=SKILLS)
    parser.add_argument("--inline", action="store_true", help="include the skill and its reference")
    args = parser.parse_args()
    print(route(args.intent, args.inline))
