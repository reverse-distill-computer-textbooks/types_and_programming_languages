"""Check manifest, chapter links, headings and fences using the standard library."""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
chapters = json.loads((root / "chapters.json").read_text())
assert len(chapters) == 12
assert len({c["path"] for c in chapters}) == len(chapters)
for c in chapters:
    path = root / c["path"]
    md = path.read_text(encoding="utf-8")
    assert md.startswith("# ")
    assert "**Why:**" in md and "**When:**" in md
    assert "Exam practice" in md
    assert sum(line.startswith("~~~") for line in md.splitlines()) % 2 == 0
    import re
    for link in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", md):
        if "://" not in link:
            assert (path.parent / link).is_file(), link
assert (root / "index.html").is_file()
print(f"Validated {len(chapters)} chapters")
