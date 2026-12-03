# Book 6. Nameless terms

**Prerequisite:** [Named lambda terms](../chapters/03-functions.md). **Next:** [Build the evaluator](07-interpreter.md).

## Contexts and indices

A de Bruijn index counts enclosing binders outward, starting at zero. Keep the nearest name at the front of the context. Under λx.λy, the context is [y, x], so y is 0 and x is 1. A free variable can be represented by putting it in the initial context: with initial context [f], λx.f x becomes λ.(1 0). An index outside the context is not well-scoped.

| Named term | Nameless form | What the indices mean |
| --- | --- | --- |
| λx.x | λ.0 | The nearest binder |
| λa.λb.a b | λ.λ.(1 0) | The outer binder, then the inner one |
| λx.λx.x | λ.λ.0 | Shadowing selects the inner binder |

**Why:** Alpha-equivalent terms, such as λx.x and λz.z, have the same representation in the same external context. **When:** Use indices in a small compiler or proof kernel when you want structural equality and don't want to generate fresh names. Keep source names separately for diagnostics. Unlike de Bruijn levels, indices are relative to the point of use.

![Nested binding regions for x and y](../images/nameless-scope.svg)

## Shifting and substitution

Moving a term across a binder changes indices that refer outside the moved fragment, not indices belonging to binders inside it. A shift carries a cutoff c. At a variable i, leave i below c unchanged; otherwise add the shift amount. Descending under λ increments c. For example, shift λ.(0 1) up by one: 0 remains bound inside the fragment; 1 becomes 2 because its binder is one slot farther away.

To substitute s for index j, walk the target with a depth d that starts at zero. A variable matches when its index is j+d. Shift s up by d before inserting it. This keeps a variable free in s from accidentally pointing at one of the d intervening binders.

**Why:** Dropping either the cutoff or the lift changes what names mean. **When:** Check these cases first if an interpreter works on identities but fails on nested functions or open terms.

## Removing a binder during beta reduction

For (λ.body) arg, first shift arg up by one to install it in the scope that still contains the parameter. Substitute it for index 0 in body, then shift the result down by one to remove the parameter slot. Consider (λx.λy.x) z in an outer context [z]:

~~~text
(λ.λ.1) 0
body under parameter: λ.1
lift arg:             0 → 1
substitute at depth 1: λ.1 → λ.2
remove parameter:     λ.2 → λ.1
~~~

The result λ.1 still refers to z, not the new nearest binder. This is a statement about contracting an open redex, not a claim that a weak call-by-value evaluator treats a free variable as a value. A closed-input evaluator may never expose this case directly; unit-test the substitution function on open fragments.

## Exam practice

1. Encode λx.λy.λz.(x z)(y z).
2. Shift λ.(0 (1 2)) up by one at cutoff zero.
3. In outer context [z], reduce (λx.z) (λu.u) and explain the final index.

**Answers:** 1. λ.λ.λ.((2 0) (1 0)). 2. λ.(0 (2 3)). 3. The body is index 1 in context [x,z]. No substitution occurs, and removing the x slot turns it into index 0.
