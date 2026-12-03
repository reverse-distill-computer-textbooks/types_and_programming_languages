# Book 16. Making subtype checking executable

## Replace transitivity search with syntax-directed comparison

The declarative rules state what counts, not how to decide it. A rule “find U such that S <: U and U <: T” requires guessing from an unbounded set. In the finite language of Top, arrows, and immutable records, decide a comparison by inspecting the two outer constructors:

~~~text
sub(S, Top)           = true
sub(A → B, C → D)     = sub(C, A) and sub(B, D)
sub({li: Si}, {lj:Tj}) = every target label lj exists in S
                         and sub(S[lj], Tj) holds
sub(S, T)             = false otherwise
~~~

For a grammar with rigid base types, add equality of matching base types. Bindings in this example do not include type variables or recursive types. Each recursive comparison works on proper subterms; a measure is the sum of the input type sizes. Soundness follows by induction on the algorithm's derivation. For completeness, first prove admissibility of reflexivity and transitivity for the syntax-directed rules. The transitivity case for arrows composes domains in reverse order; the record case composes by finding each demanded label in the intermediate record and then in the first record. Then induct on the declarative proof. **Why:** Transitivity belongs in a theorem, not a search loop. **When:** This strategy works in a finite structural fragment; recursive types and bounded quantifiers require separate termination arguments.

## Infer a minimal type before checking expectations

Do not add a nondeterministic “choose any supertype” case to inference. Infer the function and argument types once; for an application, inspect the function’s inferred arrow type and test the inferred argument against its domain. Return the inferred arrow codomain. A projection looks up the field in the inferred record. When a client provides an expected type, infer a type S then check S <: expected. The usefulness of this recipe rests on a minimal-typing result: the inferred type is below every type the declarative rules can assign in this fragment. Prove that by induction on inference alongside completeness for typable inputs; a wider record loses labels and a wider arrow cannot accept more arguments or promise a more precise result.

## Joins and meets

A join is the least common supertype; a meet is the greatest common subtype. For immutable records, the join keeps common labels and recursively joins their types. The meet keeps the union of labels and recursively meets the types of conflicting fields; in a fragment without Bot it can fail to exist. For arrows, the join uses the meet of domains and the join of codomains whenever that domain meet exists. For example, the join of {p: Nat, ok: Bool} and {p: Nat, id: Nat} is {p: Nat}. A conditional returning these two record shapes should retain access to p; immediately choosing Top would discard it.

## Bottom needs an explicit algorithmic case

If the inferred function expression has type Bot, the declarative system can assign it an arrow type even though its minimal type is not syntactically an arrow. Similarly, projection from an expression of type Bot can be typed by treating it as a record. The algorithm needs special cases that infer Bot for those eliminations; a strict application still checks that its argument is typable. This is not permission to overlook errors in arbitrary subexpressions. Consider a nonreturning callee and an unbound argument name: the declarative application rule still requires a derivation for both subterms.

## Exam practice

1. Why does collapsing all conditionals to Top fail minimal typing? **Answer:** Some branches share a smaller supertype, such as a record retaining a field, so Top is not below all assignable types.
2. Are {x: Nat, y: Bool} and {x: Top} a case for width only? **Answer:** No. Forget y by width and widen x by depth.
3. Why is Bot a special case of projection? **Answer:** It can be used as a record with the requested field even though its inferred type has no field map.
