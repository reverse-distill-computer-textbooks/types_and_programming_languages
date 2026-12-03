# Book 25. Implementing explicit System F

An explicitly typed System F checker is small enough to build by hand. The difficult part is preserving meaning as types and terms cross binders, not guessing polymorphic types from unannotated code.

## Number the type binders

In this note, use separate de Bruijn namespaces: term indices count only lambda binders, and type indices count only universal-type and type-abstraction binders. For example, in `∀.∀. 1 → 0`, the domain refers to the outer type and the codomain to the inner one. At the term level, `Λ. λ:0. 0` uses a type index in the lambda annotation and a term index in its body. These are different zeros.

**Why:** Alpha-equivalent types become structurally equal with no fresh-name search. **When:** Prefer separate namespaces in a teaching implementation; a single mixed context also works, but its index operations must account for both binder kinds. Keep names or source locations separately for diagnostics.

## Lift and substitute through binders

A type shift by d increments indices at or beyond a cutoff c. Entering a universal increments c, so a local variable stays local. To instantiate a quantified body, lift the argument before inserting it, lift it again as needed under nested binders, and lower the result when the quantifier is removed. For example, in a context where the free type A is index 0, instantiating `∀X.∀Y. X → Y` with A yields `∀Y. A → Y`, represented as `∀. 1 → 0`, not `∀. 0 → 0`.

Type substitution in a term visits lambda annotations and explicit type arguments as well as subterms. A lambda does not increase type depth; a type abstraction does. Conversely, substituting an open term beneath a type abstraction must lift its free **type** references even if no new term lambda intervenes. Using one generic «increment at every binder» walk with separate namespaces is a capture bug.

## Represent syntax without erasing it too early

Represent types with `TVar(index)`, `Arrow(from, to)`, and `All(body)`. Represent terms with `Var(index)`, `Lam(type, body)`, `App(fn, arg)`, `TyLam(body)`, and `TyApp(term, type)`. Term lambda annotations remain available until checking is done. Keep a type-context depth for scope checking and a nearest-first term context storing previously checked types.

When checking inside a `TyLam`, shift the type of each inherited term-context entry by one. For example, in `ΛA. λx:A. ΛB. x`, the type of x under B is A, now represented by 1. Forgetting to rebase that stored type would give x the wrong type B.

## Evaluate only the redex your language promises

With weak call-by-value, evaluate a term application's operator, then its operand; contract an application of a lambda to a value using capture-avoiding term substitution. A type application evaluates its operator to a type abstraction and substitutes the given type into the body. Type arguments do not execute. Lambdas and type abstractions are values; do not evaluate under either in this evaluator.

~~~text
(ΛA. λx:A. x)[Bool] true
→ (λx:Bool. x) true
→ true
~~~

An erasing compiler can drop types after checking. If extending the language with effects or nontermination, specify whether type abstractions delay computation and verify that the chosen erasure preserves the observable behavior; dropping a binder is not by itself an evaluation-order proof.

## Synthesize types from explicit syntax

~~~text
synth(Γ, Λ.body)   = All(synth(lift_types(Γ), body))
synth(Γ, r [U])    = instantiate(body, U) if synth(Γ, r) = All(body)
synth(Γ, λ:A.body) = Arrow(A, synth(Γ extended with A, body))
synth(Γ, r s)      = B if synth(Γ, r) = Arrow(A, B) and synth(Γ, s) = A
~~~

The pseudocode omits index bounds and well-formedness checks: reject free indices, and verify every annotation and supplied type in the current type context. In ordinary System F there is no subtyping, so canonical nameless syntax permits structural equality. Applications do not insert missing type abstractions or applications. Decidability of this annotated checker says nothing about inference for erased System F.

## Try the checker and evaluator

Run `python examples/systemf.py` from the repository root. The [Python implementation](../examples/systemf.py) represents both kinds of indices separately and fuses substitution with removal of the bound slot. The public evaluator checks a closed term first, then takes call-by-value steps. Direct tests of the substitution helpers additionally exercise open fragments: the replacement can cross both kinds of binder while its own binders remain local. Checks include impredicative instantiation, reduction of term and type applications, and rejection of ill-typed input. The module builds syntax trees directly; it does not parse source, reduce under binders, infer missing annotations, or implement bounded subtyping.

## Exam practice

1. Encode the type of `ΛA. λx:A. ΛB. x`. **Answer:** `∀. 0 → (∀. 1)`; the result of the inner abstraction still refers to A.
2. Should an application of a polymorphic identity to a boolean without a type argument typecheck? **Answer:** Not in this explicit syntax; the operator synthesizes an All, not an Arrow. Supply `[Bool]`.
3. Which cutoff moves under a term lambda? **Answer:** Its term cutoff moves. Its type cutoff does not; types appearing in the annotation must still be traversed for type substitution.
