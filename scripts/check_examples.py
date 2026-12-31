"""Run the ```python blocks of each book note, in order, in one namespace per note.

Run: uv run scripts/check_examples.py [chapter numbers...]
"""
import re
import sys
import traceback
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
wanted = {int(a) for a in sys.argv[1:]}
ran = failed = 0
for path in sorted((ROOT / "book").glob("*.md")):
    if wanted and int(path.name[:2]) not in wanted:
        continue
    module = types.ModuleType(f"note_{path.name[:2]}")
    sys.modules[module.__name__] = module  # dataclasses look their module up
    scope = module.__dict__
    blocks = re.findall(r"^(?:```|~~~)python\n(.*?)^(?:```|~~~)$", path.read_text(encoding="utf-8"), re.M | re.S)
    for i, code in enumerate(blocks, 1):
        ran += 1
        try:
            exec(compile(code, f"{path.name} block {i}", "exec"), scope)
        except Exception:
            failed += 1
            print(f"{path.name} block {i}:\n{traceback.format_exc(limit=-3)}")
print(f"{ran} Python blocks run, {failed} failed")
sys.exit(1 if failed else 0)
