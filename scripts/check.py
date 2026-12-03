"""Validate both reading paths, reader routes, and local Markdown links."""
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

from build_syllabus import build

root = Path(__file__).resolve().parents[1]
for name, expected in build().items():
    assert (root / name).read_text(encoding="utf-8") == expected, f"Regenerate {name}"

topics = json.loads((root / "chapters.json").read_text(encoding="utf-8"))
book = json.loads((root / "book.json").read_text(encoding="utf-8"))
assert len(topics) == 12
assert [c["number"] for c in book] == list(range(1, 33))
all_paths = [c["path"] for c in [*topics, *book]]
assert len(set(all_paths)) == 44

# Verify document links with GitHub and the static reader's relative paths.
def check_links(path, md):
    md = re.sub(r"^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?^ {0,3}\1[ \t]*$", "", md, flags=re.M | re.S)
    md = re.sub(r"(`+).*?\1", "", md)
    for link in re.findall(r"\[[^\]\n]+\]\(([^\s)]+)\)", md):
        target = urlsplit(link)
        if not target.scheme and not target.netloc and target.path:
            dest = (path.parent / unquote(target.path)).resolve()
            assert root in dest.parents and dest.is_file(), (path, link)

def check_fences(path, md):
    active = None
    for line in md.splitlines():
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if not match:
            continue
        fence, rest = match.groups()
        if active is None:
            active = fence
        elif fence.startswith(active) and not rest.strip():
            active = None
    assert active is None, (path, "unclosed code fence")

for relative in all_paths:
    path = root / relative
    md = path.read_text(encoding="utf-8")
    assert md.startswith("# "), path
    assert re.search(r"^## .*\b(?:exam|exercises|practice|review)\b", md, re.I | re.M), path
    check_fences(path, md)
    check_links(path, md)

for relative in ["syllabus.md", "README.md"]:
    path = root / relative
    check_links(path, path.read_text(encoding="utf-8"))

reader = (root / "index.html").read_text(encoding="utf-8")
for resource in ("chapters.json", "book.json", "syllabus.md"):
    assert resource in reader, resource
print(f"Validated {len(book)} book notes and {len(topics)} topic notes")
