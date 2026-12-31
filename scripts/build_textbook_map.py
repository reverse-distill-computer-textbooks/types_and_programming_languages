# /// script
# requires-python = ">=3.11"
# dependencies = ["pypdf"]
# ///
"""Regenerate data/textbooks.json from the notes and the local, ignored textbooks/.

Run: uv run scripts/build_textbook_map.py
Stores only PDF page numbers, never book text.
"""
import json
import re
from pathlib import Path

from pypdf import PdfReader
from textbook_map import plain, slug, write

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = [{"label": "1st edition, 2002 (PDF)", "type": "pdf", "file": "TAPL_1st_Ed_2002.pdf"}]

def read_book(path, last_sections):
    """{"5": first page of chapter 5, "5.2": first page of section 5.2}"""
    reader = PdfReader(path)
    pages = {}

    def walk(items):
        for item in items:
            if isinstance(item, list):
                walk(item)
                continue
            match = re.match(r"(?:Chapter (\d+):|(\d+\.\d+) (?!Exercise))", item.title)
            page = reader.get_destination_page_number(item)
            if match and page is not None and page >= 0:
                key = match[1] or match[2]
                # The appendix numbers its solutions like sections of chapters 1-32.
                pages.setdefault(key, page + 1)

    walk(reader.outline)
    # The outline leaves out most first sections (and 9.3-9.6 have no page): find the headings.
    for chapter, last in last_sections.items():
        start = pages[str(chapter)]
        end = pages.get(str(chapter + 1), start + 40)
        for section in range(1, last + 1):
            key = f"{chapter}.{section}"
            if key in pages:
                continue
            after = pages.get(f"{chapter}.{section - 1}", start)
            for page in range(after, end + 1):
                text = reader.pages[page - 1].extract_text()
                if re.search(rf"^\s*{re.escape(key)}\s+[A-Z]", text, re.M):
                    pages[key] = page
                    break
            else:
                raise SystemExit(f"section {key} not found")
    return pages


def main():
    notes = json.loads((ROOT / "book.json").read_text(encoding="utf-8"))
    planned = {}
    for entry in notes:
        number = entry["number"]
        md = (ROOT / entry["path"]).read_text(encoding="utf-8")
        md = re.sub(r"^(```|~~~).*?^\1", "", md, flags=re.M | re.S)
        # "## 13.4 Store typings" opens book section 13.4; other headings stay where they are.
        headings = []
        for heading in re.findall(r"^## (.+)$", md, re.M):
            found = re.match(rf"{number}\.(\d+) ", heading)
            headings.append((heading, int(found[1]) if found else None))
        planned[number] = headings

    last = {n: max((s for _, s in h if s), default=0) for n, h in planned.items()}
    pages = read_book(ROOT / "textbooks" / EDITIONS[0]["file"], last)

    sections = {}
    for number, headings in planned.items():
        entry = sections[f"book-{number:02d}"] = {"": [pages[str(number)]]}
        page = pages[str(number)]
        for heading, section in headings:
            if section:
                page = pages[f"{number}.{section}"]
            entry[slug(plain(heading))] = [page]

    # The 12-topic guide cuts across chapters: each page opens at the first chapter it serves.
    # Its last page is a supplement that the book does not cover.
    for topic, chapter in enumerate((1, 3, 5, 9, 11, 13, 15, 20, 22, 23, 26)):
        sections[str(topic)] = {"": [pages[str(chapter)]]}
    sections["11"] = {"": [None]}
    sections["syllabus"] = {"": [1]}  # the book's table of contents

    write(ROOT, EDITIONS, sections)


if __name__ == "__main__":
    main()
