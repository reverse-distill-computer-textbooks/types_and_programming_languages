# Book 25. Implementing System F

A System F checker must manage **two** kinds of binders: term variables and type variables, and types now contain binders of their own. This chapter extends Chapter 7's machinery. The complete [module](../examples/systemf.py) keeps the two index spaces separate. After it you should be able to review shifting and substitution on types and spot the usual mistakes.

## 25.1 Nameless representation of types

Type variables become indices counting enclosing `∀` (and `λX.`) binders:

~~~text
∀X. X → X            ∀. 0 → 0
∀X. ∀Y. X → Y        ∀. ∀. 1 → 0
~~~

~~~python
from dataclasses import dataclass

@dataclass(frozen=True)
class TVar: index: int
@dataclass(frozen=True)
class Arrow: domain: object; codomain: object
@dataclass(frozen=True)
class All: body: object

assert All(Arrow(TVar(0), TVar(0))) == All(Arrow(TVar(0), TVar(0)))
~~~

Alpha-equivalent types are now equal values. The book's single context holds both term and type bindings; the module (and code here) uses two index spaces, so passing a `λX.` never renumbers term variables.

## 25.2 Type shifting and substitution

One traversal, parameterized by what to do at a variable:

~~~python
def map_type(t, on_var, depth=0):
    match t:
        case TVar(k): return on_var(k, depth)
        case Arrow(a, b): return Arrow(map_type(a, on_var, depth), map_type(b, on_var, depth))
        case All(body): return All(map_type(body, on_var, depth + 1))

def shift(t, by):
    return map_type(t, lambda k, d: TVar(k + by if k >= d else k))

def instantiate(body, argument):
    """[0 -> argument] body, removing the binder."""
    def on_var(k, depth):
        if k == depth: return shift(argument, depth)
        return TVar(k - 1 if k > depth else k)
    return map_type(body, on_var)

# (forall Y. X -> Y)[X := a free variable Z]  must not capture Z.
body = All(Arrow(TVar(1), TVar(0)))
assert instantiate(body, TVar(0)) == All(Arrow(TVar(1), TVar(0)))
~~~

## 25.3 Terms

~~~python
@dataclass(frozen=True)
class Var: index: int
@dataclass(frozen=True)
class Lam: ty: object; body: object
@dataclass(frozen=True)
class App: fn: object; arg: object
@dataclass(frozen=True)
class TyLam: body: object
@dataclass(frozen=True)
class TyApp: fn: object; ty: object
~~~

Types occur inside terms (annotations and type arguments), so substituting a type must visit the terms too. Keep type annotations in the syntax until after checking; erase for execution only if you keep the suspension (Chapter 23).

## 25.4 Evaluation

The new rules: `(λX. t) [T]` substitutes T through t's annotations; `t [T]` steps t first. Term beta substitutes a value, and as that value moves under `TyLam` binders its type indices must be shifted as well as its term indices. That two-dimensional shifting is where implementations break; the module's `term_beta` does both.

## 25.5 Typing

~~~python
def synth(t, ctx=(), types=0):
    """ctx[i] is the type of term variable i; `types` counts type binders in scope."""
    match t:
        case Var(i):
            return ctx[i]
        case Lam(ty, body):
            check_scope(ty, types)
            return Arrow(ty, synth(body, (ty, *ctx), types))
        case App(f, a):
            ft = synth(f, ctx, types)
            if not isinstance(ft, Arrow): raise TypeError("not a function")
            if synth(a, ctx, types) != ft.domain: raise TypeError("argument mismatch")
            return ft.codomain
        case TyLam(body):
            lifted = tuple(shift(ty, 1) for ty in ctx)      # one more binder around them
            return All(synth(body, lifted, types + 1))
        case TyApp(f, ty):
            check_scope(ty, types)
            ft = synth(f, ctx, types)
            if not isinstance(ft, All): raise TypeError("not polymorphic")
            return instantiate(ft.body, ty)

def check_scope(ty, types):
    def on_var(k, depth):
        if k >= types + depth: raise TypeError("unbound type variable")
        return TVar(k)
    map_type(ty, on_var)

identity = TyLam(Lam(TVar(0), Var(0)))
id_type = All(Arrow(TVar(0), TVar(0)))
assert synth(identity) == id_type
assert synth(App(TyApp(identity, id_type), identity)) == id_type
# x keeps its type when we pass under an inner type binder.
assert synth(TyLam(Lam(TVar(0), TyLam(Var(0))))) == All(Arrow(TVar(0), All(TVar(1))))
~~~

The `lifted` line is the one most often forgotten: without it, the last assertion reports the inner variable.

### Run the full module

~~~sh
python examples/systemf.py
~~~

It adds the evaluator and tests rejection cases with their messages.

### Experiments to run with your AI

1. *"Delete the context shift in `TyLam` and find a term that is now wrongly accepted."* **Predict first** its type.
2. *"Replace indices by names and reproduce a capture bug in type substitution."* Predict the smallest example.
3. *"Add existential pack and open to this checker."* Predict which shift the escape check needs.

## Exam practice and answers

1. Write `∀X. (∀Y. Y → X) → X` with indices.
2. Why are free type indices lowered in `instantiate`?
3. Why does `TyLam` shift the context?

**Answers:** 1. `∀. (∀. 0 → 1) → 0`. 2. The binder being eliminated disappears, so everything outside it is one level closer. 3. The types in the context were written outside the new binder; without shifting, their free indices would now refer to it.

**Questions to ask when reviewing AI-written polymorphic checkers:** Are type and term indices mixed? Is the argument of a type application checked for scope? Do equality checks ignore binder names?
