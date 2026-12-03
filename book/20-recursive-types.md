# Book 20. Recursive types and unfolding

## Describing values of unbounded depth

A fixed product describes a fixed number of slots, not an arbitrarily long chain. A recursive type names the whole chain from inside its own description. Write μX.T for the type whose body is T and whose recursive occurrences are named X. For example, Chain = μX.(Unit + (Int × X)). Its outer sum distinguishes an empty chain from one integer paired with another chain. The binder X belongs to the type language; it does not instruct a program to run repeatedly.

Other examples include trees, mutually recursive syntax categories, and objects whose methods return a value with the same interface. Recursion need not always occur positively: μX.(X → Bool) puts X to the left of an arrow. Such a type can be admitted in a calculus with general recursive types, but is not the declaration of an inductive datatype in a total proof language. For D = μX.(X → Bool), the function d = λx:D. (unfold x) x has type D → Bool. The well-typed term d (fold d) reduces back to itself in an iso-recursive calculus. Type safety here does not imply termination.

**Why:** Recursive types impose an interface at every depth without an infinite type expression. **When:** Use a recursive type when nodes contain values of the same shape; use recursive functions when the computation itself needs repetition.

## One layer at a time

The unfolding of R = μX.T is T[X := R], using capture-avoiding type substitution. For Chain it is Unit + (Int × Chain). In an *iso-recursive* presentation, R and its unfolding remain distinct types. Given u of the unfolded type, fold converts u to R; unfold converts an R back. Their cancellation rule is unfold (fold v) → v for values v. A case expression on a Chain must unfold its scrutinee before seeing a sum.

~~~text
Typed pseudocode:

empty          = fold (inl unit)       : Chain
cons 9 empty   = fold (inr (9, empty)) : Chain
unfold empty  → inl unit              : Unit + (Int × Chain)
~~~

In an *equi-recursive* presentation, R and T[X := R] are definitionally equal. A type checker may compare their unfolded shapes without explicit conversions in the source. This is an equality in the type system, not a claim that the concrete representation uses no indirection or that a compiler has to build infinite trees. Equi-recursion simplifies source operations but adds work to type comparison. Iso-recursion makes conversion points explicit and keeps this equality distinction visible.

## Comparing recursive interfaces

Suppose R = μX.{head: Int, next: X} and S = μY.{next: Y}. Under structural equi-recursive record subtyping, every exposed R layer has the next field that S requires. The same comparison recurs at next, so a proof can use a consistent cycle. If S also required head: Bool, the finite mismatch at head would defeat the proof even though next revisits the pair.

For immutable records, check the fields required by the target and recurse covariantly on their types. For function arguments, reverse the comparison. Recursive type constructors are not automatically covariant: the local constructor rules determine which direction is appropriate. The comparison should expose the constructors and inspect all obligations before declaring a cycle successful.

## Exam practice

1. Write the one-step unfolding of μX.(Bool × (Unit + X)).
2. If v : Unit + (Int × Chain), why is fold v needed in only one presentation?
3. Why does a Bool head requirement in S break the example proof?

**Answers:** 1. Bool × (Unit + μX.(Bool × (Unit + X))). 2. Iso-recursive typing distinguishes the two types and needs the conversion; equi-recursive typing identifies them. 3. A subtype must satisfy all required fields. A successful circular next obligation does not discharge head.
