# 9. Type inference, constraints and let polymorphism

## 1. Constraint generation

Introduce a fresh type variable for each unknown type. For application f x with result α, generate the equation type(f) = type(x) → α. Other syntax produces equations dictated by its typing rules.

**Why:** Explicit annotations become repetitive. **When:** Infer local types when the rules are decidable and diagnostics remain understandable.

## 2. Unification

Unification solves equations between finite type expressions. It replaces variables consistently, decomposes matching constructors and rejects different constructors. An occurs check rejects α = α→Int in finite-tree unification.

~~~python
def apply(t, s):
    if isinstance(t, str) and t.startswith("?"):
        return apply(s[t], s) if t in s else t
    if isinstance(t, tuple):
        return tuple(apply(x, s) for x in t)
    return t

def occurs(v, t):
    return v == t or (isinstance(t, tuple) and any(occurs(v,x) for x in t))

def unify(a, b, s):
    a, b = apply(a,s), apply(b,s)
    if a == b:
        return
    if isinstance(a,str) and a.startswith("?"):
        if occurs(a,b): raise TypeError("occurs check")
        s[a] = b
    elif isinstance(b,str) and b.startswith("?"):
        unify(b,a,s)
    elif isinstance(a,tuple) and isinstance(b,tuple) and len(a)==len(b):
        for x,y in zip(a,b): unify(x,y,s)
    else:
        raise TypeError("mismatch")

s = {}
unify(("->","?a","?a"), ("->","Int","?b"), s)
assert apply("?b", s) == "Int"
~~~

This representation uses tuples for constructors and strings beginning with ? for variables. It is a unifier, not a complete language inferencer.

## 3. Generalization and instantiation

Hindley–Milner generalizes eligible type variables not free in the environment at let bindings. Each use of a generalized binding gets fresh variables.

~~~ocaml
let id x = x
let pair = (id 3, id true)
~~~

The binding id has scheme ∀α.α→α, but each application has a separate monomorphic instance. In the presence of mutable references, unrestricted generalization can permit reading a cell at a different type from the one used to write it; ML-family value restrictions address this risk.

**Why:** One reusable function should not require separate implementations for each type. **When:** Let inference handle local generic bindings; annotate public contracts.

## Exam practice

Infer λf.λx.f x. Explain why λx.x x fails ordinary finite simple type inference. **Answers:** (α→β)→α→β; it induces α = α→β, which fails the occurs check.
