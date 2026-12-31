# Types and Programming Languages — independent study guide

Original university-level revision materials on programming language theory, inspired by the subject of Benjamin C. Pierce's *Types and Programming Languages* (MIT Press, 2002). Not an official edition, reconstruction, or exhaustive textbook substitute.

## Read

- [GitHub Pages reader](https://reverse-distill-computer-textbooks.github.io/types_and_programming_languages/) (requires Pages deployment)
- [Textbook-order syllabus](syllabus.md): one dedicated note for each of the 32 textbook chapters, with cross-references to the original guide. The reader opens to the syllabus and lists the same 32 chapters in its sidebar. Expand **Original 12-topic guide** for the older reading path. In GitHub, start with the linked syllabus file.
- Markdown chapters below. Each has explanations, why/when guidance, examples and review questions.

1. [What types guarantee](chapters/01-foundations.md)
2. [Operational semantics and interpreters](chapters/02-evaluation.md)
3. [Lambda calculus, binding and substitution](chapters/03-functions.md)
4. [Constructing a type checker and proving safety](chapters/04-simple-types.md)
5. [Algebraic data, products, sums and pattern matching](chapters/05-data.md)
6. [State, references, effects and failure](chapters/06-state.md)
7. [Subtyping, variance and object interfaces](chapters/07-subtyping.md)
8. [Recursive types and recursive programs](chapters/08-recursion.md)
9. [Type inference, constraints and let polymorphism](chapters/09-inference.md)
10. [Universal types and abstraction boundaries](chapters/10-polymorphism.md)
11. [Bounds, kinds and type-level functions](chapters/11-type-level.md)
12. [Supplement: modern type systems in practice](chapters/12-modern.md)

## Original textbook beside the notes

With your own copy of the book, the local reader has a **Show original** button that opens the matching page and follows the section you are reading. Put (or link) `TAPL_1st_Ed_2002.pdf` in `textbooks/`, which git ignores, and serve the repository over HTTP. No book file is part of this repository. After changing a note's `##` headings, run `uv run scripts/build_textbook_map.py`; a heading that starts with a section number (`## 13.4 …`) opens that section.

## The 32 book notes

Written for a student taking a course with the book: each section number follows the book, the emphasis is on why a feature exists and when to use it, and every chapter ends with experiments to run with an AI assistant and exam practice with answers. The notes were written by AI and are not yet human reviewed. Run their Python examples with `uv run scripts/check_examples.py`.

## Study workflow

Work through foundations, evaluation and binding first; then simple type checking and the safety argument. Implement small extensions and test both accepted and rejected terms. Review later material on variance, inference, polymorphism and kinds. Code fences are independent illustrations (Python 3.10+, stable Rust, OCaml, Haskell and TypeScript where labeled). They are not all standalone executable programs; formal rules are plain-text notation. Formal traces and pseudocode are labeled separately from runnable examples; the implementation examples use original teaching code.

## Local reader

From repository root run `python -m http.server 8000`, then visit http://localhost:8000/. The browser fetches Markdown files and uses version-pinned CDN libraries for Markdown rendering, sanitization and syntax highlighting. Internet access is needed for these libraries. Search covers all 32 book notes, the topic guide, and the syllabus. Direct links use URL fragments (for example, `#3` for the original fourth topic unit, `#syllabus` for the textbook view, and `#book-07` for the interpreter notes).

## Publish

Repository Settings → Pages → Build and deployment → Deploy from a branch → main → / (root) → Save. The reader requires no build process. Publishing settings must be configured in GitHub if not already enabled.

## Edition history and sources

- [MIT Press, Types and Programming Languages (2002)](https://mitpress.mit.edu/9780262162098/types-and-programming-languages/)
- [MIT Press, Advanced Topics in Types and Programming Languages](https://mitpress.mit.edu/9780262552677/advanced-topics-in-types-and-programming-languages/) — separate companion, originally 2005.
- [Software Foundations](https://softwarefoundations.cis.upenn.edu/) — further mechanized practice.

No verified revised edition of TAPL or removed chapters was found. The supplementary chapter covers complementary modern ideas, not fabricated edition changes. The original textbook remains the reference for its precise chapter and section sequence, exercises and proofs.

Existing repository license retained; it does not license the original textbook.

## Validate the repository

Run `python scripts/build_syllabus.py` after renaming or retitling a chapter file, then `python scripts/check.py` to verify both reading paths, the generated syllabus, and local Markdown links. Run `python -m unittest discover -s tests -v` to test the nameless evaluator, or `python examples/nameless.py` to run its sample. Run `python examples/systemf.py` for the explicit System F checker and evaluator checks. Other illustrative examples are not part of the unit test suite.
