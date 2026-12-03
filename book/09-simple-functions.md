# Book 9. Function types and the simply typed calculus

## 9.1 Read a function type as a contract

Add variables, annotated lambdas, and application. The arrow `A → B` describes a function consuming an `A` and producing a `B`. It associates to the right, so `A → B → C` is `A → (B → C)`; application associates to the left. Currying makes a two-input operation into a function that returns another function.

The term `λb:Bool. λn:Nat. if b then n else 0` has type `Bool → Nat → Nat`. Applying only the Boolean produces a reusable `Nat → Nat` function. Keeping closure and result types distinct prevents confusing higher-order terms with ordinary values of the codomain.

## 9.2 Maintain a local typing context

A judgment `Γ ⊢ t : T` means the term has type `T` under the assumptions in `Γ`. Looking up a variable uses its nearest binding. To check `λx:A. t`, temporarily extend the context with `x:A`, find the body type `B`, and build `A → B`. To check `f a`, first infer `f : A → B`, then require `a : A`; assign `B`.

~~~text
f : Nat→Bool, x : Nat ⊢ f : Nat→Bool
f : Nat→Bool, x : Nat ⊢ x : Nat
----------------------------------- application
f : Nat→Bool, x : Nat ⊢ f x : Bool
----------------------------------- abstraction
f : Nat→Bool ⊢ λx:Nat. f x : Nat→Bool
~~~

Notice the distinction between application in the source and use of the application *rule* in the proof tree.

## 9.3 Preserve types through substitution

A substitution lemma connects typing and evaluation: if `Γ,x:A ⊢ t:B` and `Γ ⊢ v:A`, then `Γ ⊢ [x↦v]t:B`, with capture avoided. Induct on the derivation for `t`; when crossing an unrelated binder, rename if necessary and use weakening to type `v` under the extended context. The beta step `(λx:A.t) v → [x↦v]t` now preserves the result type.

Progress is stated for closed terms. In an application, if the closed function and argument are both values, canonical forms guarantee the function at arrow type is a lambda. Open `f true` is typable given `f : Bool → Bool` but may not step, because no substitution or environment supplies `f`. For the annotated, syntax-directed calculus with no subtyping, a term has at most one type in a fixed context: inspect the outer rule and use uniqueness inductively on its subterms.

## 9.4 Follow the proposition/program correspondence

Under Curry–Howard, a term of type `P → Q` is constructive evidence for implication: if given evidence for `P`, it constructs evidence for `Q`. Application corresponds to implication elimination, and abstraction discharging a local assumption corresponds to implication introduction. For example, `λp:P. p` witnesses `P → P`; `λf:P→Q. λg:Q→R. λp:P. g (f p)` witnesses composition. The analogy relies on a suitable well-behaved calculus: a language where every result can simply diverge does not produce usable proofs merely by typechecking.

## 9.5 Erase annotations without erasing the question of typability

Erasure removes lambda annotations, not binders or applications. Both `λx:Bool.x` and `λx:Nat.x` erase to `λx.x`. Conversely, not every untyped term has a simply typed elaboration. In `λx.x x`, the same `x` would need to have both the input type and an arrow whose domain is that input type; the equation `A = A → B` has no solution among finite simple types.

## 9.6 Choose explicit vs. assignment style

A Church-style syntax puts the parameter type in the lambda; a Curry-style presentation assigns types to unannotated terms. This distinction is not a claim about whether the two languages use the same runtime strategy. The same erased program can have multiple possible typings without undermining uniqueness for fixed annotated syntax.

**Why:** Annotations separate runtime behavior from the proof obligations that control which programs are admitted. **When:** Start with an annotated core for a checker and metatheory; use inference at the surface when annotations are verbose. Elaborate back into a small core rather than coupling inference to evaluation.

## Exam practice

1. Find the type of `λf:Nat→Bool. λn:Nat. f (succ n)`.
2. Where does closedness matter in progress for the application case?
3. Can two distinct Church-style terms erase to the same untyped term yet have different types?

**Answers:** 1. `(Nat→Bool) → Nat → Bool`. 2. A well-typed open subterm such as a free function variable may be stuck and is not a lambda. 3. Yes: the Boolean and natural-number identity terms illustrate it.
