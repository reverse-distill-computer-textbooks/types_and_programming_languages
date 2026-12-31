# Book 22. Type reconstruction

Writing every annotation is tedious, and ML, Haskell, Rust and TypeScript let you leave many out. **Type reconstruction** finds them: introduce unknowns, collect equations from the program, solve them by unification. After this chapter you should be able to infer a type by hand, explain principal types, and say why `let` is special.

## 22.1 Type variables and substitutions

A type may contain **variables** X. A **substitution** σ maps variables to types, applied to all occurrences at once: with σ = [X ↦ Bool], σ(X → X) = Bool → Bool. Composition `σ∘γ` applies γ then σ. Typing is stable under substitution: if `Γ ⊢ t : T` then `σΓ ⊢ σt : σT`.

## 22.2 Two views of type variables

For a term with variables, ask:

1. Is it well typed for **all** substitutions? Then it is polymorphic: `λx:X. x` (Chapter 23).
2. Is there **some** substitution making it well typed? `λf:Y. λa:X. f (f a)` needs Y = X → X. That is reconstruction.

The same letter means "any type, chosen by the caller" in the first and "a type the compiler must discover" in the second. Confusing them causes real errors: an inferred signature can be less general than intended.

## 22.3 Constraint-based typing

Instead of checking immediately, record what **must** hold. Each rule synthesizes a type and a set of equations.

~~~text
x      : Γ(x), no constraints
λx. t  : X → T,  with x:X for a fresh X
t1 t2  : X (fresh),  adding  T1 = T2 → X
if     : T2,  adding  T1 = Bool, T2 = T3
~~~

~~~python
import itertools

# Types: "Bool", "Nat", ("var", n), ("->", a, b).
def arrow(a, b): return ("->", a, b)

def constraints(t, ctx, fresh, out):
    match t:
        case ("var", x): return ctx[x]
        case ("lam", x, body):
            a = ("var", next(fresh))
            return arrow(a, constraints(body, {**ctx, x: a}, fresh, out))
        case ("app", f, a):
            ft = constraints(f, ctx, fresh, out)
            at = constraints(a, ctx, fresh, out)
            result = ("var", next(fresh))
            out.append((ft, arrow(at, result)))
            return result
        case ("zero",): return "Nat"
        case ("true",): return "Bool"
        case ("if", c, a, b):
            ct = constraints(c, ctx, fresh, out)
            at = constraints(a, ctx, fresh, out)
            bt = constraints(b, ctx, fresh, out)
            out += [(ct, "Bool"), (at, bt)]
            return at
~~~

Separating generation from solving keeps the typing rules readable and lets error messages be tuned by the order constraints are solved in.

## 22.4 Unification

Solve equations by repeatedly taking one:

- identical sides: drop it;
- variable = type: if the variable occurs inside the type, **fail** (the **occurs check**); otherwise substitute everywhere;
- arrow = arrow: equate domains and codomains;
- otherwise fail: a type error.

~~~python
def apply(sub, t):
    match t:
        case ("var", n): return apply(sub, sub[n]) if n in sub else t
        case ("->", a, b): return arrow(apply(sub, a), apply(sub, b))
    return t

def occurs(n, t):
    return t == ("var", n) or (t[0] == "->" and (occurs(n, t[1]) or occurs(n, t[2])))

def unify(equations, sub=None):
    sub = dict(sub or {})
    work = list(equations)
    while work:
        a, b = work.pop()
        a, b = apply(sub, a), apply(sub, b)
        if a == b:
            continue
        if a[0] == "var" or b[0] == "var":
            (_, n), other = (a, b) if a[0] == "var" else (b, a)
            if occurs(n, other):
                raise TypeError("occurs check: infinite type")
            sub[n] = other
        elif a[0] == b[0] == "->":
            work += [(a[1], b[1]), (a[2], b[2])]
        else:
            raise TypeError(f"cannot unify {a} with {b}")
    return sub

def infer(term, ctx=None):
    out, fresh = [], itertools.count()
    ty = constraints(term, ctx or {}, fresh, out)
    return apply(unify(out), ty)

identity = ("lam", "x", ("var", "x"))
assert infer(identity) == arrow(("var", 0), ("var", 0))
assert infer(("app", identity, ("zero",))) == "Nat"
try:
    infer(("lam", "x", ("app", ("var", "x"), ("var", "x"))))
except TypeError as error:
    assert "occurs" in str(error)
else:
    raise AssertionError("self-application must fail")
~~~

Unification returns the **most general unifier**: every other solution is a further substitution of it. It terminates because each step removes a variable or shrinks the equations. Without the occurs check it would build a cyclic type and may loop (or, deliberately, give equi-recursive types).

## 22.5 Principal types

The solution for a term is its **principal type**: all its other types are instances. This is what makes inference predictable, and it allows checking parts independently. Richer features (subtyping, overloading, higher-rank polymorphism) tend to lose principality, which is why they require annotations.

## 22.6 Implicit type annotations

A surface language lets you write `λx. t`. The elaborator treats it as `λx:X. t` with a fresh X, or, better, the constraint rule invents the variable itself (as `constraints` does). The difference shows under duplication: a macro that copies an unannotated lambda gets an independent variable in each copy only with the second approach.

## 22.7 Let-polymorphism

With the rules above, `let id = λx. x in (id 0, id true)` fails: one variable must be both Nat and Bool. **Let-polymorphism** (Hindley–Milner) fixes it: after inferring the bound term, **generalize** the variables that do not appear in the context into a **type scheme** ∀X. X → X, and **instantiate** it with fresh variables at each use.

~~~python
def variables(t):
    if t[0] == "var": return {t[1]}
    return variables(t[1]) | variables(t[2]) if t[0] == "->" else set()

def instantiate(scheme, fresh):
    bound, ty = scheme
    return apply({n: ("var", next(fresh)) for n in bound}, ty)

fresh = itertools.count(100)
scheme = ({0}, arrow(("var", 0), ("var", 0)))       # forall X0. X0 -> X0
first, second = instantiate(scheme, fresh), instantiate(scheme, fresh)
assert unify([(first, arrow("Nat", "Nat")), (second, arrow("Bool", "Bool"))])
~~~

Why `let` and not `λ`? The bound definition is visible and fully inferred before its uses; a lambda's argument is unknown, so its type must be a single one (generalizing it needs System F, where inference is undecidable).

**Variables still mentioned in Γ must not be generalized**: they are fixed by the surrounding code.

**The value restriction.** With references, `let r = ref (λx. x)` must not become `∀X. Ref (X→X)`: one could store a Nat function and apply it to a Bool. ML generalizes only when the bound term is a syntactic **value**. It rejects a few safe programs; the workaround is to eta-expand.

**Cost:** almost linear in practice, but exponential in the worst case (nested lets doubling the type size).

## 22.8 Notes

Robinson gave unification (1965); Milner and Damas the let discipline. **When to annotate anyway:** public interfaces (stable, documented, better errors), and wherever inference would choose something less or more general than you mean.

### Experiments to run with your AI

1. *"In OCaml, what does `let r = ref []` print as its type, and why?"* **Predict first.**
2. *"Remove the occurs check and unify `X = X → X`."* Predict what the program does.
3. *"Write nested lets that make the inferred type exponentially large."* Predict the size at depth 5.

## Exam practice and answers

1. Infer the type of `λf. λx. f (f x)`.
2. Why does `(λf. (f 0, f true)) (λx. x)` fail while the `let` version succeeds?
3. What is a most general unifier of `X → Y` and `Nat → Z`?
4. When is generalizing a variable unsound?

**Answers:** 1. `(X → X) → X → X`. 2. A lambda-bound f has one type; let-bound schemes are instantiated per use. 3. `[X ↦ Nat, Y ↦ Z]` (or `Z ↦ Y`). 4. When it occurs in the context, or when the bound term is not a value in a language with mutable state.

**Questions to ask when reviewing inferred code:** Is the inferred signature the one intended? Did a variable silently become `Any` or a concrete type? Should this public function be annotated?
