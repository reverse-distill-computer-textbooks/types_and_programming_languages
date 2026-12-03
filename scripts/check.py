"""Validate the topic manifest, syllabus, and local Markdown links."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parents[1]
chapters = json.loads((root / "chapters.json").read_text())
assert len(chapters) == 12
assert len({c["path"] for c in chapters}) == len(chapters)
book = sorted((root / "book").glob("*.md"))
assert [p.name.split("-", 1)[0] for p in book] == ["06", "07", "12"]
syllabus = (root / "syllabus.md").read_text(encoding="utf-8")
assert list(map(int, re.findall(r"^### (\d+)\.", syllabus, re.M))) == list(range(1, 33))
assert len(re.findall(r"^\*\*(Core|Partial|Missing)\.\*\*", syllabus, re.M)) == 32

for path in [*(root / c["path"] for c in chapters), *book, root / "syllabus.md"]:
    md = path.read_text(encoding="utf-8")
    assert md.startswith("# "), path
    assert sum(line.startswith("~~~") for line in md.splitlines()) % 2 == 0, path
    if path.name != "syllabus.md":
        assert "**Why:**" in md and "**When:**" in md and "Exam practice" in md, path
    for link in re.findall(r"\[[^\]\n]+\]\(([^\s)]+)\)", md):
        target = urlsplit(link)
        if not target.scheme and not target.netloc and target.path:
            assert (path.parent / target.path).is_file(), (path, link)
for note in book:
    assert f"]({note.relative_to(root).as_posix()})" in syllabus, note

assert (root / "index.html").is_file()
print(f"Validated {len(chapters)} topic chapters, {len(book)} book notes, and 32 syllabus entries")
