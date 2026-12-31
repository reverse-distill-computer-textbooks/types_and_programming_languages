# Book 26. Bounded quantification

Subsumption lets a function accept richer records but **forgets** what was extra: `f = λr:{a:Nat}. r` returns `{a:Nat}` even when given `{a, b}`. Parametric polymorphism remembers the type but then knows nothing about it, so `r.a` is illegal. **Bounded quantification** combines them: `λX<:{a:Nat}. λx:X. …`. After this chapter you should be able to write and check bounded generics.

## 26.1 Motivation

~~~python
from dataclasses import dataclass, replace
from typing import TypeVar

@dataclass(frozen=True)
class HasA: a: int
@dataclass(frozen=True)
class HasAB(HasA): b: str = "kept"

R = TypeVar("R", bound=HasA)

def bump(r: R) -> R:                 # may use .a, and returns the SAME type
    return replace(r, a=r.a + 1)

out = bump(HasAB(1))
assert (out.a, out.b) == (2, "kept")
~~~

With `def bump(r: HasA) -> HasA`, a checker rejects `bump(HasAB(1)).b`. This is Java's `<T extends C>` and Rust's trait bounds (in spirit). The calculus is called **F<:** ("F-sub").

## 26.2 Definitions

### Bounded and unbounded quantification

`∀X<:T. S` quantifies over subtypes of T. Unbounded `∀X. S` is `∀X<:Top. S`.

### Scoping

The context records `X<:T`; T may mention only variables bound **earlier**.

### Subtyping

Variables are subtypes of their bounds: `X<:T ∈ Γ` gives `Γ ⊢ X <: T`. Two rules compare quantified types:

~~~text
kernel F<:   Γ, X<:U ⊢ S2 <: T2            gives  ∀X<:U. S2 <: ∀X<:U. T2
full F<:     T1 <: S1   Γ, X<:T1 ⊢ S2 <: T2   gives  ∀X<:S1. S2 <: ∀X<:T1. T2
~~~

Kernel requires equal bounds; full treats the bound contravariantly, like a parameter. Full is more expressive and, as Chapter 28 shows, undecidable.

### Typing

~~~text
Γ, X<:T1 ⊢ t : T2                 Γ ⊢ t : ∀X<:T11. T12     Γ ⊢ T2 <: T11
------------------------          --------------------------------------
Γ ⊢ λX<:T1. t : ∀X<:T1. T2        Γ ⊢ t [T2] : [X ↦ T2] T12
~~~

## 26.3 Examples

### Encoding records

Records can be built from pairs ending in `Top`: a longer chain is then a subtype of a shorter one, giving width subtyping without a record primitive.

### Church encodings with subtyping

In F, `CBool = ∀X. X → X → X`. With bounds one can say which branch a value must return:

~~~text
SBool = ∀X<:Top. ∀T<:X. ∀F<:X. T → F → X
STrue = ∀X<:Top. ∀T<:X. ∀F<:X. T → F → T      (STrue  <: SBool)
SFalse= ∀X<:Top. ∀T<:X. ∀F<:X. T → F → F      (SFalse <: SBool)
~~~

`tru` and `fls` get distinct types, both subtypes of the boolean type: a small form of singleton types. The same trick splits numerals into zero and positive.

## 26.4 Safety

Preservation needs **type substitution preserves typing and subtyping**: if `Γ, X<:Q ⊢ t : T` and `P <: Q`, then substituting P for X gives a typed term. **Narrowing**, replacing a bound by a smaller one, preserves derivations. Inversion lemmas for arrows and quantifiers then give preservation; canonical forms give progress.

**Note** that only the bound's operations are available inside the body, even though the argument may have more. And there is no rule from `{a: Nat}` to X: `λX<:{a:Nat}. λx:X. {a = 0}` cannot be given type X, since the caller's X may have other fields.

~~~python
def subtype(s, t, bounds):
    """Kernel F<: fragment.  Types: "Top", ("var", X), ("rec", {..}), ("all", X, bound, body)."""
    if t == "Top" or s == t:
        return True
    match s, t:
        case ("var", x), _:
            return subtype(bounds[x], t, bounds)         # promote the variable to its bound
        case ("rec", fs), ("rec", ft):
            return all(l in fs and subtype(fs[l], ft[l], bounds) for l in ft)
        case ("all", x, u1, b1), ("all", y, u2, b2) if x == y and u1 == u2:
            return subtype(b1, b2, {**bounds, x: u1})
    return False

bounds = {"X": ("rec", {"a": "Nat"})}
assert subtype(("var", "X"), ("rec", {"a": "Nat"}), bounds)
assert not subtype(("rec", {"a": "Nat"}), ("var", "X"), bounds)
~~~

## 26.5 Bounded existential types

`{∃X<:T, S}`: a hidden type known to be a subtype of T. A **partially abstract** type: clients may use it as a T but cannot manufacture one. Used for objects whose representation is partly public, and it is what Java's `List<? extends Number>` expresses.

## 26.6 Notes

The system comes from work on typing objects (Cardelli and Wegner, 1985). **When to add a bound:** the body needs an operation **and** the caller needs its own type back. If only the former, a plain supertype parameter is simpler.

### Experiments to run with your AI

1. *"Return a fresh `HasA(0)` from `bump` and run mypy."* **Predict first** the message.
2. *"Write Java's `max` over `Comparable` with the right bound, then with a too-weak one."* Predict which call fails.
3. *"Show a use of `? extends` where adding to the list is rejected."* Predict why from 26.5.

## Exam practice and answers

1. What type does the identity on records lose without bounds?
2. Is `∀X<:{a:Nat}. X → X <: ∀X<:{a:Nat,b:Nat}. X → X` in full F<:? In kernel?
3. Why can the body not return `{a = 0}` at type X?

**Answers:** 1. All fields beyond those in the parameter type. 2. Full: yes (the second bound is smaller). Kernel: no, bounds differ. 3. X is an unknown subtype that may require more fields.

**Questions to ask when reviewing AI-written bounded generics:** Is the bound needed? Does the function return the type variable or widen to the bound? Is a cast used to manufacture a T?
