"""A small, weak call-by-value lambda calculus over de Bruijn indices."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Var:
    index: int

    def __post_init__(self) -> None:
        if self.index < 0:
            raise ValueError("negative de Bruijn index")


@dataclass(frozen=True)
class Lam:
    body: Term


@dataclass(frozen=True)
class App:
    fn: Term
    arg: Term


Term = Var | Lam | App


def shift(term: Term, delta: int, cutoff: int = 0) -> Term:
    """Move references to bindings outside the innermost cutoff binders."""
    match term:
        case Var(i):
            if i < cutoff:
                return term
            moved = i + delta
            if moved < cutoff:
                raise ValueError("shift would capture or remove a reference")
            return Var(moved)
        case Lam(body):
            return Lam(shift(body, delta, cutoff + 1))
        case App(fn, arg):
            return App(shift(fn, delta, cutoff), shift(arg, delta, cutoff))
    raise TypeError(term)


def substitute(term: Term, index: int, replacement: Term) -> Term:
    """Replace one index without removing its binder."""
    def walk(t: Term, depth: int) -> Term:
        match t:
            case Var(i):
                return shift(replacement, depth) if i == index + depth else t
            case Lam(body):
                return Lam(walk(body, depth + 1))
            case App(fn, arg):
                return App(walk(fn, depth), walk(arg, depth))
        raise TypeError(t)

    return walk(term, 0)


def beta(body: Term, arg: Term) -> Term:
    """Contract a redex, including open redexes in an enclosing context."""
    return shift(substitute(body, 0, shift(arg, 1)), -1)


def step(term: Term) -> Term | None:
    """Return one CBV step, or None for a value or a stuck open term."""
    match term:
        case App(Lam(body), Lam(_) as arg):
            return beta(body, arg)
        case App(Lam(_) as fn, arg):
            reduced = step(arg)
            return None if reduced is None else App(fn, reduced)
        case App(fn, arg):
            reduced = step(fn)
            return None if reduced is None else App(reduced, arg)
        case Lam(_) | Var(_):
            return None
    raise TypeError(term)


def evaluate(term: Term, fuel: int = 100) -> Lam:
    """Return a value, or raise on a stuck term or an exhausted step budget."""
    if fuel < 0:
        raise ValueError("negative fuel")
    for i in range(fuel + 1):
        if isinstance(term, Lam):
            return term
        if i == fuel:
            break
        next_term = step(term)
        if next_term is None:
            raise ValueError("stuck term")
        term = next_term
    raise TimeoutError("step budget exhausted; termination is unknown")


if __name__ == "__main__":
    identity = Lam(Var(0))
    constant = Lam(Lam(Var(1)))
    print(evaluate(App(App(constant, identity), Lam(Lam(Var(0))))))
