# Book 31. Higher-order subtyping

Chapter 26 bounded type variables; Chapter 30 quantified over operators. Objects typed with operators (Chapter 32) need both: subtyping **between operators**, so that a variable can be bounded by an interface **shape**. The system is **F<:ω**. After this chapter you should be able to compare two operators and apply the result.

## 31.1 Intuitions

An object interface can be written as an operator on the hidden representation:

~~~text
Counter      = λR. {get: R → Nat, inc: R → R}
ResetCounter = λR. {get: R → Nat, inc: R → R, reset: R → R}
~~~

`ResetCounter` should be a "subtype" of `Counter` although neither is a proper type. Define it **pointwise**: `S <: T` for operators if `S X <: T X` for every X.

~~~python
def counter(rep):
    return {"get": (rep, "Nat"), "inc": (rep, rep)}

def reset_counter(rep):
    return {**counter(rep), "reset": (rep, rep)}

def sub_record(s, t):
    return all(label in s and s[label] == t[label] for label in t)

assert all(sub_record(reset_counter(r), counter(r)) for r in ["Nat", "Bool", "X"])
assert not sub_record(counter("Nat"), reset_counter("Nat"))
~~~

Testing three representations is not a proof; the rule below checks once with an **unknown** X.

## 31.2 Definitions

~~~text
Γ, X::K1 ⊢ S2 <: T2            gives   λX::K1. S2 <: λX::K1. T2
Γ ⊢ F <: G                     gives   F U <: G U
S ≡ T                          gives   S <: T
X<:T ∈ Γ                       gives   X <: T
~~~

Note the second: application is monotone in the **operator**, not in the argument. From `F <: G` you may conclude `F U <: G U`, but from `S <: T` you may **not** conclude `F S <: F T`: F might use its argument contravariantly (`λX. X → Nat`). Tracking variance of operators (**polarity**) would allow it; this system does not.

A bound may now be an operator: `λF <: Counter. …`. `Top[K]` is the maximal element at each kind, defined pointwise.

## 31.3 Properties

The system combines the difficulties of both parents: subtyping must work **up to type equivalence**. The algorithm normalizes types (kinding guarantees termination), then applies syntax-directed rules; when the left side is a variable applied to arguments, `X U`, it **promotes** the head to its bound, normalizes `bound U`, and continues.

~~~python
def promote(t, bounds):
    """t is ("app", head_variable, argument); replace the head by its bound and reduce."""
    _, head, arg = t
    return bounds[head](arg)          # an operator bound is modeled as a Python function

bounds = {"F": reset_counter}
record = promote(("app", "F", "Nat"), bounds)
assert sub_record(record, counter("Nat"))
~~~

Safety holds. Using the kernel quantifier rule, subtyping and typing are decidable; with the full rule they are not, for the reason of Chapter 28.

## 31.4 Notes

The system was studied mainly to give encodings of objects precise types. **When the idea surfaces in practice:** "F-bounded" or higher-kinded bounds in Scala and some TypeScript patterns. **Caution:** check variance by hand; assuming operators are covariant is the common unsoundness.

### Experiments to run with your AI

1. *"Give an operator that is contravariant, one covariant and one invariant in its argument, in TypeScript."* **Predict first** which `strictFunctionTypes` affects.
2. *"Declare `interface Box<in out T>` in TypeScript and try each assignment."* Predict the results.
3. *"In Scala, bound a higher-kinded parameter by an interface operator."* Predict the error when a method is missing.

## Exam practice and answers

1. Is `λX. {a: X, b: X} <: λX. {a: X}`?
2. Given `S <: T`, is `F S <: F T` for every F?
3. What does promotion do with `X Nat` when `X <: λY. {v: Y}`?

**Answers:** 1. Yes: pointwise width subtyping. 2. No: consider `F = λX. X → Nat`, which reverses the direction. 3. Replace X by the bound, giving `(λY. {v: Y}) Nat`, which reduces to `{v: Nat}`.

**Questions to ask when reviewing code that relates generic containers:** What is the variance of each parameter? Is mutability making it invariant? Is a cast hiding a variance error?
