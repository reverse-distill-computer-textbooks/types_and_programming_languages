# Book 28. Metatheory of bounded quantification

To implement F<: we need algorithms for typing and subtyping. Type variables hide arrows behind bounds, and the two quantifier rules behave very differently: one decidable, the other not. After this chapter you should be able to run the algorithms on small inputs and explain what undecidability means for a compiler.

## 28.1 Exposure

To apply `f : X` where `X <: Nat → Nat`, the checker must find the arrow. **Exposure** (Γ ⊢ T ⇑ T′) promotes variables to their bounds until something else appears:

~~~python
def expose(t, bounds):
    while isinstance(t, tuple) and t[0] == "var":
        t = bounds[t[1]]
    return t

bounds = {"Y": ("->", "Nat", "Nat"), "X": ("var", "Y")}
assert expose(("var", "X"), bounds) == ("->", "Nat", "Nat")
~~~

It terminates because a bound mentions only earlier variables.

## 28.2 Minimal typing

The algorithm is Chapter 16's with exposure at each elimination:

~~~text
Γ ⊢ t1 : T1    Γ ⊢ T1 ⇑ (T11→T12)    Γ ⊢ t2 : T2    Γ ⊢ T2 <: T11   gives  t1 t2 : T12
~~~

It is sound, and complete in the sense that it finds a minimal type. A variable's own type stays X (not exposed) until an elimination forces it: exposing early would lose information the caller needs back.

## 28.3 Subtyping in kernel F<:

Algorithmic rules replace reflexivity and transitivity by:

~~~text
S <: Top                          X <: X
X<:U ∈ Γ,  Γ ⊢ U <: T   gives  X <: T                (transitivity only through a bound)
arrows as before
Γ, X<:U ⊢ S2 <: T2       gives  ∀X<:U. S2 <: ∀X<:U. T2
~~~

Termination: give each type a **weight** in its context, where a variable weighs one more than its bound. Every recursive call has smaller weight.

## 28.4 Subtyping in full F<:

Same, with the quantifier rule

~~~text
Γ ⊢ T1 <: S1     Γ, X<:T1 ⊢ S2 <: T2     gives   ∀X<:S1. S2 <: ∀X<:T1. T2
~~~

Note the body is checked under the **new, tighter** bound T1. The procedure is sound and complete: if a derivation exists it finds it.

~~~python
def subtype(s, t, bounds, fuel):
    """Types: "Top", ("var", X), ("->", a, b), ("all", X, bound, body)."""
    if fuel == 0:
        raise TimeoutError("gave up")
    if t == "Top" or s == t:
        return True
    match s, t:
        case ("var", x), _:
            return subtype(bounds[x], t, bounds, fuel - 1)
        case ("->", s1, s2), ("->", t1, t2):
            return subtype(t1, s1, bounds, fuel - 1) and subtype(s2, t2, bounds, fuel - 1)
        case ("all", x, u1, b1), ("all", y, u2, b2) if x == y:
            return (subtype(u2, u1, bounds, fuel - 1)
                    and subtype(b1, b2, {**bounds, x: u2}, fuel - 1))
    return False

nat = ("->", "Top", "Top")
wide, narrow = ("all", "X", "Top", "Top"), ("all", "X", nat, "Top")
assert subtype(wide, narrow, {}, 10) and not subtype(narrow, wide, {}, 10)
~~~

(This toy requires both binders to use the same name; a real checker uses indices.)

## 28.5 Undecidability of full F<:

But it may not **terminate**. Because rechecking under new bounds can produce a problem **larger** than the original, there is no decreasing weight. Ghelli gave a small judgment on which the algorithm loops forever with growing types; Pierce showed that subtyping for full F<: is **undecidable**, by reducing the halting problem of a counter-like machine to it. No better algorithm exists.

In practice such inputs are contrived. Real languages with similar power (Java generics with wildcards, Scala, C++ templates) are also undecidable in corners and use recursion limits, so "the checker gave up" is a possible answer. The `fuel` above is that limit. The design alternative is kernel F<: (or restrictions like it): slightly less expressive, always terminates.

## 28.6 Joins and meets

Kernel F<: has joins for all pairs and meets for pairs with a common subtype, computed as in Chapter 16 plus variable cases (the join of X with T is the join of X's bound with T unless one is already below the other). **Full F<: lacks them**: some pairs have several minimal upper bounds and no least one, so conditionals cannot get a best type.

## 28.7 Bounded existentials

Typing `let {X, x} = t1 in t2` needs a result type **without** X. The minimal type of t2 may mention X, and several unrelated X-free supertypes may exist. In kernel there is a least one, found by promoting X occurrences to their bound according to variance; in full F<: there may not be, so the programmer annotates.

## 28.8 Bounded quantification and the bottom type

Adding `Bot` creates odd equivalences: a variable bounded by Bot **is** Bot (`X<:Bot` gives X <: Bot and Bot <: X), so two syntactically different types are interchangeable, and algorithms need cases for it. Exposure of such a variable must yield Bot, which then accepts every elimination.

### Experiments to run with your AI

1. *"Give a Java generics program that makes `javac` report a stack overflow or recursion limit."* **Predict first** which wildcard direction causes it.
2. *"Run this toy `subtype` on random types and record the largest fuel used."* Predict how often large fuel appears by chance.
3. *"Implement the kernel weight function and assert it decreases."* Predict why it fails on the full rule.

## Exam practice and answers

1. Why does application need exposure but returning a variable not?
2. State the difference between the kernel and full quantifier rules.
3. What does undecidability imply for an implementation?
4. Under `X<:Bot`, is `X` a subtype of `Nat`?

**Answers:** 1. Application must see an arrow; returning x can keep the more precise X. 2. Kernel requires identical bounds; full allows the right-hand bound to be smaller. 3. It cannot be both complete and always terminating: restrict the language or accept a resource limit. 4. Yes: X <: Bot <: Nat.

**Questions to ask when reviewing type-level code an AI wrote:** Could checking recurse without bound? What limit reports it? Is a simpler bound enough?
