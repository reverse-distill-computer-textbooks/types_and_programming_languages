# Book 26. Polymorphism with upper bounds

## Capture the operations you need without erasing the type

A formatter that takes and returns `{label:String}` can read the label but hides other fields in its result type. An unconstrained `∀X. X → X` can retain the caller's type but cannot inspect a label. A bound gives both: the inside of the function knows X supports the interface; the outside still knows the exact X selected by the caller.

**Why:** Bounded generics preserve concrete static information across a shared implementation. **When:** Add bounds for operations the implementation actually needs; if callers need only the interface afterward, ordinary subtyping may be simpler.

## Judgments, bounds and applications

Extend System F with a top type, subtyping, and the form `∀X<:U. T`. In Γ, the binding `X<:U` allows Γ ⊢ X <: U. It does not imply U <: X or X = U. Type abstraction `ΛX<:U. e` checks e under that binding. When e has type `∀X<:U. T`, an application `e[S]` requires Γ ⊢ S <: U and has type `T[S/X]`. A closed type well-formedness check prevents variables escaping scope; the bound U is checked in the outer Γ, not in the freshly bound X context.

A lambda still introduces a term assumption, and subsumption lets a term whose type is a subtype be used at its supertype. Subsumption is not a cast and does not perform a dynamic type test. For polymorphic subtyping, distinguish the **equal-bound Kernel** rule from the **contravariant-bound Full** rule; this difference is analyzed in the metatheory chapter.

## Example: preserve extra fields

Assume immutable records with width subtyping and strings as base values. The following is calculus notation, not TypeScript:

~~~text
inspect = ΛX<:{label:String}. λx:X.
            let _ = x.label in x
tagged = {label="throttle", seq=31}
inspect[{label:String, seq:Nat}] tagged
    : {label:String, seq:Nat}
~~~

The field selection is permitted by promoting X to its record bound when checking the projection. Returning x still has type X. If the implementation instead constructs `{label=x.label}`, it cannot return that record at X: the caller might have selected a type that requires seq.

## Why substitution is the safety hinge

Preservation for term beta reduction uses term substitution. For a type redex `(ΛX<:U. e)[S]`, checking established S <: U. The bounded type-substitution lemma transports a derivation under `X<:U` to one with S substituted through the term, its annotations and its type. The proof relies on all relevant type and subtype derivations remaining valid, not just on spelling substitution correctly. Narrowing is the companion principle: replacing an assumption `X<:U` by the stronger `X<:S` with S <: U preserves the relevant judgments. Transitivity and narrowing are central when reasoning about Full's quantified rule.

For closed well-typed terms of the pure calculus, progress uses canonical forms, including that a closed value at a universal type is a type abstraction. Preservation and progress are separate from termination of the compiler's subtype decision procedure.

## Hide a witness while advertising its capability

A bounded existential `∃X<:U. T` offers some hidden witness S with S <: U, plus a payload at `T[S/X]`. Upon opening the package, the client learns only X's bound and the payload typed with abstract X; the result of unpacking must not expose the local X as a free variable. For example, package a witness `{label:String, seq:Nat}` with a payload of type `{read: Unit → X}`. After opening, a client can read its label because X is bounded by `{label:String}`, but cannot read seq via the abstract interface. An unbounded existential could still provide label access via an explicit method, but the upper bound lets multiple operations reuse a shared contract. See the metatheory chapter before assuming that all forms of bounded existential subtyping preserve minimal typing.

## Exam practice

1. From `X<:{label:String}`, can `{label="x"}` be assigned type X? **Answer:** No. It meets the bound, but X can have additional requirements.
2. Why is an unchecked type argument unsound? **Answer:** The body may rely on the bound, such as projecting label. A witness without that field invalidates the substituted typing derivation.
3. Who chooses the concrete type in a universal versus an existential? **Answer:** The caller instantiates a universal; the package producer chooses an existential witness.
