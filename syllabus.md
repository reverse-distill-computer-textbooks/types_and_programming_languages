# Read in textbook order

Use this syllabus alongside Benjamin C. Pierce’s [2002 textbook](https://mitpress.ublish.com/book/types-and-programming-languages). Numbers follow the [author’s table of contents](https://www.cis.upenn.edu/~bcpierce/tapl/contents.pdf); topic labels are abbreviated. The original twelve guide units are still available.

**Core:** the main idea is covered, not every section. **Partial:** adjacent or introductory material only. **Missing:** no dedicated treatment. The chapter 6, 7 and 12 notes are original, and chapter 7 uses Python rather than ML.

## Introduction and preliminaries

### 1. Why types

**Core.** [Guide 1](chapters/01-foundations.md). Type-system goals and static vs. dynamic checks.

### 2. Mathematical foundations

**Partial.** [Guide 1](chapters/01-foundations.md). Structural and derivation induction; add relations, well-founded induction and proof drills.

## I. Untyped systems

### 3. Untyped arithmetic

**Partial.** [Guide 2](chapters/02-evaluation.md). Small-step arithmetic by analogy; add Pierce’s Boolean/numeric rules, values and stuck terms.

### 4. Arithmetic implementation

**Partial.** [Guide 2](chapters/02-evaluation.md). Python addition evaluator; add a full Boolean/numeric evaluator with tests.

### 5. Untyped λ-calculus

**Core.** [Guide 2](chapters/02-evaluation.md) · [Guide 3](chapters/03-functions.md). Untyped λ-calculus, capture avoidance, strategies and divergence.

### 6. Nameless terms

**Core.** [Book 6 notes](book/06-nameless.md) · [Guide 3](chapters/03-functions.md). Worked examples for contexts, shifting, substitution, and open beta reduction.

### 7. λ-calculus implementation

**Core.** [Book 7 notes](book/07-interpreter.md). Runnable Python call-by-value evaluator with tests; not a port of the book’s ML code.

## II. Simple types

### 8. Typed arithmetic

**Partial.** [Guide 4](chapters/04-simple-types.md). Bool, Int and conditionals; add the typed arithmetic calculus and its own safety argument.

### 9. Simply typed λ-calculus

**Core.** [Guide 4](chapters/04-simple-types.md). Simply typed λ-calculus, typing rules, canonical forms and safety.

### 10. Simple-type implementation

**Partial.** [Guide 4](chapters/04-simple-types.md). Python type checker exists; add a matching evaluator and end-to-end tests.

### 11. Core extensions

**Partial.** [Guide 5](chapters/05-data.md) · [Guide 8](chapters/08-recursion.md). Products, sums, unit and desugaring; add tuples, let/ascription, fix and list rules.

### 12. Normalization

**Core.** [Book 12 notes](book/12-normalization.md) · [Guide 3](chapters/03-functions.md). Logical-relations proof for weak call-by-value evaluation of a pure simply typed calculus.

### 13. References

**Partial.** [Guide 6](chapters/06-state.md). Store and aliasing covered; add formal store extension and preservation cases.

### 14. Exceptions

**Partial.** [Guide 6](chapters/06-state.md). Rust Result analogy; add raise/handle rules and propagation tests.

## III. Subtyping

### 15. Subtyping

**Core.** [Guide 7](chapters/07-subtyping.md). Structural record and function subtyping, with variance examples.

### 16. Subtyping metatheory

**Partial.** [Guide 7](chapters/07-subtyping.md). Algorithmic distinction only; prove safety and equivalence to the declarative rules.

### 17. Subtyping implementation

**Partial.** [Guide 7](chapters/07-subtyping.md). Width-only record predicate; implement full arrow/record subtyping and integrate the checker.

### 18. Imperative objects

**Partial.** [Guide 6](chapters/06-state.md) · [Guide 7](chapters/07-subtyping.md). State and dispatch separately; add a worked mutable-object encoding.

### 19. Featherweight Java

**Missing.** Add Featherweight Java: fields, methods, casts and reduction.

## IV. Recursive types

### 20. Recursive types

**Core.** [Guide 8](chapters/08-recursion.md). Recursive types, unfolding and iso- vs. equi-recursion.

### 21. Recursive-type metatheory

**Partial.** [Guide 8](chapters/08-recursion.md). Pair memoization and coinduction sketched; add regular-tree models and subtyping proofs.

## V. Polymorphism

### 22. Type reconstruction

**Core.** [Guide 9](chapters/09-inference.md). Constraints, unification, occurs check and let-polymorphism; no integrated inferencer.

### 23. Universal types

**Core.** [Guide 10](chapters/10-polymorphism.md). System F abstractions, type application and parametricity.

### 24. Existentials

**Core.** [Guide 10](chapters/10-polymorphism.md). Existential packaging and representation hiding; formal pack/unpack drills would help.

### 25. System F implementation

**Missing.** Implement a System F checker/evaluator, including type-variable shifting and substitution.

### 26. Bounded quantification

**Partial.** [Guide 11](chapters/11-type-level.md). Bounded-generic intuition; add F<: rules, safety and bounded existentials.

### 27. Bounded imperative objects

**Missing.** Revisit imperative objects using bounded polymorphism in a worked encoding.

### 28. Bounded-quantification metatheory

**Missing.** Add Kernel vs. Full F<:, decidability and algorithmic subtyping.

## VI. Higher-order systems

### 29. Kinds and type operators

**Core.** [Guide 11](chapters/11-type-level.md). Kinds, type operators and well-kinded application.

### 30. Higher-order polymorphism

**Partial.** [Guide 11](chapters/11-type-level.md) · [Guide 12](chapters/12-modern.md). Type operators and dependent-type preview; add the Fω calculus and type-level conversion.

### 31. Higher-order subtyping

**Partial.** [Guide 11](chapters/11-type-level.md). Combination is mentioned only; add higher-order subtyping rules and worked derivations.

### 32. Functional objects

**Missing.** Add a purely functional object encoding with self types and functional update.
