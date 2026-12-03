"""Explicit System F synthesis and weak CBV, with separate index namespaces."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class TVar:
    index: int


@dataclass(frozen=True)
class Arrow:
    domain: Type
    codomain: Type


@dataclass(frozen=True)
class All:
    body: Type


Type = TVar | Arrow | All


@dataclass(frozen=True)
class Var:
    index: int


@dataclass(frozen=True)
class Lam:
    parameter: Type
    body: Term


@dataclass(frozen=True)
class App:
    fn: Term
    arg: Term


@dataclass(frozen=True)
class TyLam:
    body: Term


@dataclass(frozen=True)
class TyApp:
    fn: Term
    arg: Type


Term = Var | Lam | App | TyLam | TyApp


def map_type(ty: Type, variable: Callable[[int, int], Type],
             depth: int = 0) -> Type:
    """Apply variable(index, binder_depth) to every variable occurrence."""
    match ty:
        case TVar(index):
            return variable(index, depth)
        case Arrow(domain, codomain):
            return Arrow(map_type(domain, variable, depth),
                         map_type(codomain, variable, depth))
        case All(body):
            return All(map_type(body, variable, depth + 1))
    raise TypeError("unknown type constructor")


def shift(ty: Type, distance: int) -> Type:
    """Raise only variables external to ty's local binders."""
    if distance < 0:
        raise ValueError("shift only raises indices")
    return map_type(ty, lambda i, d: TVar(i + distance if i >= d else i))


def instantiate(body: Type, argument: Type, depth: int = 0) -> Type:
    """Replace the bound index and remove its slot in a fused traversal."""
    def variable(index: int, depth: int) -> Type:
        if index == depth:
            return shift(argument, depth)
        return TVar(index - 1 if index > depth else index)

    return map_type(body, variable, depth)


def check_scope(ty: Type, type_depth: int) -> None:
    def variable(index: int, depth: int) -> Type:
        if not 0 <= index < type_depth + depth:
            raise TypeError("unbound type index")
        return TVar(index)

    map_type(ty, variable)


def synth(term: Term, context: tuple[Type, ...] = (),
          type_depth: int = 0) -> Type:
    """Find an explicitly annotated term's type, or raise TypeError."""
    match term:
        case Var(index):
            if not 0 <= index < len(context):
                raise TypeError("unbound term index")
            return context[index]
        case Lam(parameter, body):
            check_scope(parameter, type_depth)
            return Arrow(parameter, synth(body, (parameter, *context), type_depth))
        case App(fn, arg):
            operator = synth(fn, context, type_depth)
            if not isinstance(operator, Arrow):
                raise TypeError("term application requires an arrow")
            if synth(arg, context, type_depth) != operator.domain:
                raise TypeError("argument type does not match arrow domain")
            return operator.codomain
        case TyLam(body):
            lifted = tuple(shift(ty, 1) for ty in context)
            return All(synth(body, lifted, type_depth + 1))
        case TyApp(fn, arg):
            check_scope(arg, type_depth)
            operator = synth(fn, context, type_depth)
            if not isinstance(operator, All):
                raise TypeError("type application requires a universal")
            return instantiate(operator.body, arg)
    raise TypeError("unknown term constructor")



def map_term(term: Term, on_var: Callable[[int, int, int], Term],
             on_type: Callable[[Type, int], Type],
             term_depth: int = 0, type_depth: int = 0) -> Term:
    def descend(child: Term, terms: int = term_depth,
                types: int = type_depth) -> Term:
        return map_term(child, on_var, on_type, terms, types)

    match term:
        case Var(index):
            return on_var(index, term_depth, type_depth)
        case Lam(parameter, body):
            return Lam(on_type(parameter, type_depth), descend(body, term_depth + 1))
        case App(fn, arg):
            return App(descend(fn), descend(arg))
        case TyLam(body):
            return TyLam(descend(body, types=type_depth + 1))
        case TyApp(fn, arg):
            return TyApp(descend(fn), on_type(arg, type_depth))
    raise TypeError("unknown term constructor")


def term_beta(body: Term, argument: Term) -> Term:
    """Substitute the argument and remove the parameter's term slot."""
    def variable(index: int, term_depth: int, type_depth: int) -> Term:
        if index != term_depth:
            return Var(index - 1 if index > term_depth else index)

        def lift_var(i: int, nested: int, _types: int) -> Term:
            return Var(i + term_depth if i >= nested else i)

        def lift_type(ty: Type, nested: int) -> Type:
            return map_type(ty, lambda i, d: TVar(i + type_depth if i >= d else i),
                            nested)

        return map_term(argument, lift_var, lift_type)

    return map_term(body, variable, lambda ty, _depth: ty)


def type_beta(body: Term, argument: Type) -> Term:
    """Substitute through annotations and explicit type arguments."""
    return map_term(body, lambda i, _terms, _types: Var(i),
                    lambda ty, depth: instantiate(ty, argument, depth))


def is_value(term: Term) -> bool:
    return isinstance(term, (Lam, TyLam))


def step(term: Term) -> Term:
    """Take one deterministic weak call-by-value step; reject stuck input."""
    match term:
        case App(fn, arg) if not is_value(fn):
            return App(step(fn), arg)
        case App(Lam(parameter, body), arg) if not is_value(arg):
            return App(Lam(parameter, body), step(arg))
        case App(Lam(_, body), arg):
            return term_beta(body, arg)
        case TyApp(fn, arg) if not is_value(fn):
            return TyApp(step(fn), arg)
        case TyApp(TyLam(body), arg):
            return type_beta(body, arg)
    raise ValueError("no CBV step: value or stuck term")


def evaluate(term: Term, fuel: int = 100) -> Term:
    """Typecheck and evaluate a closed term, using fuel only as a test guard."""
    synth(term)
    for remaining in range(fuel, -1, -1):
        if is_value(term):
            return term
        if remaining:
            term = step(term)
    raise TimeoutError("step budget exhausted")

def test() -> None:
    zero, one = TVar(0), TVar(1)
    identity = TyLam(Lam(zero, Var(0)))
    id_type = All(Arrow(zero, zero))
    assert synth(identity) == id_type
    # Impredicative instantiation: the explicit argument is itself universal.
    assert synth(App(TyApp(identity, id_type), identity)) == id_type
    # The type of x crosses a TyLam, while its term index stays unchanged.
    assert synth(TyLam(Lam(zero, TyLam(Var(0))))) == All(Arrow(zero, All(one)))
    assert instantiate(All(Arrow(one, zero)), zero) == All(Arrow(one, zero))
    assert instantiate(one, id_type) == zero
    assert evaluate(App(TyApp(identity, id_type), identity), fuel=2) == identity
    assert step(TyApp(identity, id_type)) == Lam(id_type, Var(0))
    # An open argument crosses both binder kinds, but its own term binder is local.
    arg = Lam(zero, Var(1))
    body = TyLam(Lam(zero, Var(1)))
    assert term_beta(body, arg) == TyLam(Lam(zero, Lam(one, Var(2))))
    assert term_beta(Lam(zero, Var(2)), arg) == Lam(zero, Var(1))
    # The argument's free type index must stay free under the inner type binder.
    assert type_beta(TyLam(Lam(one, Var(0))), zero) == TyLam(Lam(one, Var(0)))
    assert type_beta(TyApp(Var(0), one), id_type) == TyApp(Var(0), zero)
    assert evaluate(identity, fuel=0) == identity
    for term, diagnostic in [
        (Var(0), "unbound term index"),
        (Lam(zero, Var(0)), "unbound type index"),
        (App(identity, identity), "term application requires an arrow"),
        (TyApp(TyApp(identity, id_type), id_type),
         "type application requires a universal"),
        (App(TyApp(identity, id_type), TyLam(TyLam(Lam(one, Var(0))))),
         "argument type does not match arrow domain"),
    ]:
        try:
            synth(term)
        except TypeError as exc:
            assert str(exc) == diagnostic
        else:
            raise AssertionError(f"expected rejection of {term!r}")


if __name__ == "__main__":
    test()
    print("System F checker and evaluator: 17 checks passed.")
