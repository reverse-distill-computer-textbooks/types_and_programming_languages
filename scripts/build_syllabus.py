"""Build the reader manifest and GitHub-readable syllabus from book notes."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = {
    1: "Introduction and preliminaries",
    3: "I. Untyped systems",
    8: "II. Simple types",
    15: "III. Subtyping",
    20: "IV. Recursive types",
    22: "V. Polymorphism",
    29: "VI. Higher-order systems",
}
TOPICS = [
    (1,), (1,), (2,), (2,), (2, 3), (3,), (), (4,),
    (4,), (4,), (5, 8), (3, 8), (6,), (6,), (7,), (7,),
    (7,), (6, 7), (), (8,), (8,), (9,), (10,), (10,),
    (), (11,), (), (), (11,), (11, 12), (11,), (),
]
INTRO = """# Read in textbook order

Read the 32 original chapter notes alongside Benjamin C. Pierce’s [2002 textbook](https://mitpress.ublish.com/book/types-and-programming-languages). Chapter numbers follow the [author’s table of contents](https://www.cis.upenn.edu/~bcpierce/tapl/contents.pdf). Title wording and examples are independent. The links labeled “Guide” point to the original topic-based route, not additional textbook chapters.

Each book note explains the motivating problem, when to use the concept, a worked example, and exam practice. For implementation chapters, the guide uses original examples and is not a port of the book’s ML software.
"""


def build() -> dict[str, str]:
    paths = sorted((ROOT / "book").glob("*.md"))
    nums = [p.name.split("-", 1)[0] for p in paths]
    assert nums == [f"{n:02d}" for n in range(1, 33)], nums
    topics = json.loads((ROOT / "chapters.json").read_text(encoding="utf-8"))
    entries = []
    sections = [INTRO.rstrip()]
    for n, path in enumerate(paths, 1):
        head = path.read_text(encoding="utf-8").splitlines()[0]
        match = re.fullmatch(rf"# Book 0?{n}\s*[.:–—-]\s*(.+)", head)
        assert match, (path, head)
        title = match.group(1)
        relative = path.relative_to(ROOT).as_posix()
        entry = {"number": n, "title": title, "path": relative}
        if n in PARTS:
            entry["part"] = PARTS[n]
            sections += ["", f"## {PARTS[n]}", ""]
        entries.append(entry)
        extra = ", ".join(f"[Guide {i}]({topics[i-1]['path']})" for i in TOPICS[n-1])
        suffix = f" · Also see {extra}" if extra else ""
        sections.append(f"{n}. [{title}]({relative}){suffix}")
    return {
        "book.json": json.dumps(entries, indent=2, ensure_ascii=False) + "\n",
        "syllabus.md": "\n".join(sections) + "\n",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated files are stale")
    args = parser.parse_args()
    for name, content in build().items():
        path = ROOT / name
        if args.check:
            assert path.read_text(encoding="utf-8") == content, f"{name} must be rebuilt"
        else:
            path.write_text(content, encoding="utf-8")
