# Book 15. Safe substitution across types

## Subsumption: use a smaller type at a larger interface

If Γ ⊢ t : S and S <: T, then Γ ⊢ t : T. The rule does not evaluate t or convert its representation; it grants permission to use fewer capabilities. For example, a function asking for a readable record {x: Nat} can accept {x = 3, label = true}. Equality of types would reject that call; a generic parameter would instead preserve the precise argument type for reuse in the result. **Why:** Interface compatibility is not the same as identical representations. **When:** Use subtyping when the caller may forget information; use a type parameter when the caller must get that information back.

## Generate the subtype relation

Start with reflexivity and transitivity. For immutable records, width permits forgetting fields, depth permits relaxing individual field types, and permutation ignores the order of distinct field labels. For arrows, reverse the domain comparison and preserve the codomain comparison. If Dog <: Animal, a function Animal → Dog may stand in for Dog → Animal: it accepts every Dog the client passes and returns something the client knows how to use. The converse would let the client supply a Cat. Derive the arrow direction from what flows across the boundary rather than memorizing arrows.

~~~text
T_in <: S_in    S_out <: T_out
--------------------------------
S_in → S_out <: T_in → T_out
~~~

## Recover safety in the presence of subsumption

A typing derivation can now end in subsumption, so an inversion proof must peel off that last rule and compose its comparisons. If a lambda has been assigned A → B, inversion tells us its actual annotation is at least as permissive as A and its actual body type is no wider than B. That is enough for the substitution step in preservation. For projection, inversion and record subtyping ensure that any label demanded by the wider type exists in the actual record. Progress then uses canonical forms for arrows and records; it cannot simply assume that the last rule was the matching introduction rule.

## Top and bottom

Every type is below Top. It forgets all operations not shared by all values of the calculus. Bot is below every type. In a calculus where Bot has no closed values, a Bot expression cannot produce an ordinary value; a raising or nonreturning expression is a common motivation. Top is not dynamically checked “any,” and Bot is not Unit: Unit has a value.

## Interactions: references, records and conditionals

Read-only sources can be covariant; write-only sinks can be contravariant. A shared readable and writable Ref Dog cannot also be a Ref Animal: writing a Cat through the latter view would break the former. A conditional can be typed at any common supertype of its branches; the most informative such type, when it exists, is their join. A join of immutable record types retains only shared fields, with each field’s type widened as needed.

## An alternative reading: explicit coercions

A compiler can elaborate a subtype proof into a conversion. A record coercion might project fields into a new layout; an arrow coercion wraps a function, adapting an argument before the call and its result afterward. Do not confuse this semantics with the earlier no-runtime-work subsumption rule. When multiple proofs give different conversions, the implementation needs coherence: alternative typing derivations should not observably change program behavior.

## Intersections and unions

S ∧ T offers both interfaces, while S ∨ T promises only that the value is one of the alternatives. A union can safely be used as either interface only after establishing which member it is, or by using an operation available on both. Intersections help describe overloaded behavior; unions help describe alternatives without prematurely widening to Top. These connectives are optional extensions, not extra rules silently assumed for the record fragment.

## Exam practice

1. Does {a: Nat, b: Bool} <: {b: Top} hold? **Answer:** Yes. Keep b, widen Bool to Top, and forget a.
2. Which is a subtype of Cat → Animal: Animal → Cat or Cat → Top? **Answer:** The former. The latter forgets too much about results.
3. Give a one-line reason Bot and Top cannot be interchanged. **Answer:** Top admits all values but supports almost no operations; Bot admits no values and can be used at any expected type.
