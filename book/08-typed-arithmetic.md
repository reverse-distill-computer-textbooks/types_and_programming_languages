# Book 8. Making arithmetic type-safe

The untyped Boolean/natural-number evaluator can get stuck: `pred false` has no rule and is not a value. Static typing gives us a check before we run the term, and a theorem relating the check to evaluation. The skill here is proving safety for a specific rule set, not merely recognizing bad examples.

## 8.1 Two sorts of results

The language has types `Bool` and `Nat`. Values are `true`, `false`, and numerals `0`, `succ 0`, `succ (succ 0)`, etc. The term `succ (if true then 0 else 0)` has type `Nat` but is not yet a numeral. Distinguish the grammar of all terms from the grammar of values; types classify both unfinished computations and their results.

Typing and evaluation have different inputs and outputs: typing relates a term to a type; evaluation relates a term to its next term. For instance, checking `if false then succ false else 0` fails even though this particular run would never execute the bad branch. The syntax-directed system trades path sensitivity for a simple compositional rule.

## 8.2 Constructing a typing derivation

The leaf rules assign Booleans to `Bool` and zero to `Nat`. Both `succ` and `pred` require and return `Nat`; `iszero` requires `Nat` and returns `Bool`. A conditional requires a Boolean guard and equally typed branches. Its result has that shared type.

~~~text
⊢ succ 0 : Nat
------------------- T-IsZero
⊢ iszero (succ 0) : Bool    ⊢ 0 : Nat    ⊢ succ 0 : Nat
------------------------------------------------------ T-If
⊢ if iszero (succ 0) then 0 else succ 0 : Nat
~~~

This is a derivation skeleton: fill the missing zero and successor subtrees rather than treating a conclusion as its own justification. In a checker, each outer constructor determines the rule, so those subtrees become recursive checks. No variable context is needed yet.

## 8.3 From a checker to a safety theorem

**Canonical forms:** A well-typed value of type `Bool` must be one of the two Boolean constants; a well-typed value of type `Nat` must be a numeral. Prove this by examining the possible value shapes and their last typing rules. The hypothesis says *value*: it would be false if applied to arbitrary well-typed terms.

**Progress:** A well-typed term is a value or has a next step. Induct on the typing derivation. Consider `pred t`: if `t` steps, lift the step through `pred`. Otherwise `t` is a value by induction and a numeral by canonical forms, so either the zero rule or successor rule applies. The conditional case similarly uses canonical Boolean forms to select a branch.

**Preservation:** If `⊢ t : T` and `t → t′`, then `⊢ t′ : T`. Induct on the evaluation derivation. If `pred (succ n) → n`, inversion of typing means `n : Nat`. If only the argument steps, use the induction hypothesis to reapply the original outer typing rule. For a selected branch, inversion gives that branch exactly the conditional's result type.

Induct on the length of a run to reestablish the type after every step, then apply progress to exclude stuck states. This argument does not prove termination; this chapter's tiny language happens to terminate for a separate reason.

**Why:** Types eliminate a class of stuck states independently of test inputs. **When:** For a new construct, check canonical forms, progress and preservation together. A well-typed expression can still diverge in a language with recursion, and this theorem makes no claim about arbitrary business invariants.

## Exam practice

1. What type does `if iszero 0 then false else iszero (pred 0)` receive? What does it evaluate to?
2. Why can't a preservation proof demonstrate that `pred false` is rejected?
3. Add the evaluation rule `pred 0 → false` without changing the typing rules. Which theorem breaks directly?

**Answers:** 1. Both branches are Boolean, so `Bool`; the guard is true and the result is false. 2. Preservation assumes a typing derivation; the ill-typed term is outside its domain. A derivation fails because the only predecessor typing rule requires `Nat`. 3. Preservation: the input has type `Nat` and the reduct has only type `Bool`.
