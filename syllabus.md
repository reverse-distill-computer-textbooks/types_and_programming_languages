# Read in textbook order

Read the 32 original chapter notes alongside Benjamin C. Pierce’s [2002 textbook](https://mitpress.ublish.com/book/types-and-programming-languages). Chapter numbers follow the [author’s table of contents](https://www.cis.upenn.edu/~bcpierce/tapl/contents.pdf). Title wording and examples are independent. The links labeled “Guide” point to the original topic-based route, not additional textbook chapters.

Each book note explains the motivating problem, when to use the concept, a worked example, and exam practice. For implementation chapters, the guide uses original examples and is not a port of the book’s ML software.

## Introduction and preliminaries

1. [What a type system buys you](book/01-why-types.md) · Also see [Guide 1](chapters/01-foundations.md)
2. [Mathematical tools for language proofs](book/02-mathematical-toolkit.md) · Also see [Guide 1](chapters/01-foundations.md)

## I. Untyped systems

3. [Evaluating Booleans and natural numbers](book/03-untyped-arithmetic.md) · Also see [Guide 2](chapters/02-evaluation.md)
4. [A small-step arithmetic interpreter](book/04-arithmetic-interpreter.md) · Also see [Guide 2](chapters/02-evaluation.md)
5. [Computing with untyped lambda terms](book/05-untyped-lambda.md) · Also see [Guide 2](chapters/02-evaluation.md), [Guide 3](chapters/03-functions.md)
6. [Nameless terms](book/06-nameless.md) · Also see [Guide 3](chapters/03-functions.md)
7. [Implementing a nameless lambda evaluator](book/07-interpreter.md)

## II. Simple types

8. [Making arithmetic type-safe](book/08-typed-arithmetic.md) · Also see [Guide 4](chapters/04-simple-types.md)
9. [Function types and the simply typed calculus](book/09-simple-functions.md) · Also see [Guide 4](chapters/04-simple-types.md)
10. [Turn simple typing rules into a checker](book/10-simple-typechecker.md) · Also see [Guide 4](chapters/04-simple-types.md)
11. [Extend the core without losing the rules](book/11-simple-extensions.md) · Also see [Guide 5](chapters/05-data.md), [Guide 8](chapters/08-recursion.md)
12. [Normalization for simple types](book/12-normalization.md) · Also see [Guide 3](chapters/03-functions.md), [Guide 8](chapters/08-recursion.md)
13. [Preserve types while the store changes](book/13-store-typing.md) · Also see [Guide 6](chapters/06-state.md)
14. [Type exceptional control flow](book/14-exception-flow.md) · Also see [Guide 6](chapters/06-state.md)

## III. Subtyping

15. [Safe substitution across types](book/15-subtyping.md) · Also see [Guide 7](chapters/07-subtyping.md)
16. [Making subtype checking executable](book/16-subtyping-metatheory.md) · Also see [Guide 7](chapters/07-subtyping.md)
17. [A structural subtype checker in code](book/17-subtyping-checker.md) · Also see [Guide 7](chapters/07-subtyping.md)
18. [Objects built from functions and private state](book/18-imperative-objects.md) · Also see [Guide 6](chapters/06-state.md), [Guide 7](chapters/07-subtyping.md)
19. [A small nominal model of Java](book/19-featherweight-java.md)

## IV. Recursive types

20. [Recursive types and unfolding](book/20-recursive-types.md) · Also see [Guide 8](chapters/08-recursion.md)
21. [Proving and checking recursive subtyping](book/21-recursive-comparison.md) · Also see [Guide 8](chapters/08-recursion.md)

## V. Polymorphism

22. [Reconstructing type information](book/22-reconstruction.md) · Also see [Guide 9](chapters/09-inference.md)
23. [Universal types and System F](book/23-universal-types.md) · Also see [Guide 10](chapters/10-polymorphism.md)
24. [Existential types and representation hiding](book/24-existential-types.md) · Also see [Guide 10](chapters/10-polymorphism.md)
25. [Implementing explicit System F](book/25-system-f-implementation.md)
26. [Polymorphism with upper bounds](book/26-bounded-quantification.md) · Also see [Guide 11](chapters/11-type-level.md)
27. [Sharing imperative method tables](book/27-imperative-objects-revisited.md)
28. [Checking bounded polymorphism](book/28-bounded-quantification-metatheory.md)

## VI. Higher-order systems

29. [Kinds and type constructors](book/29-kinds.md) · Also see [Guide 11](chapters/11-type-level.md)
30. [System F with type operators](book/30-higher-order-polymorphism.md) · Also see [Guide 11](chapters/11-type-level.md), [Guide 12](chapters/12-modern.md)
31. [Subtyping at higher kinds](book/31-higher-order-subtyping.md) · Also see [Guide 11](chapters/11-type-level.md)
32. [Immutable objects and self-returning methods](book/32-functional-objects.md)
