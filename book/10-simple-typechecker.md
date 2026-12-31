# Book 10. Implementing the simply typed checker

A type checker for λ→ is a recursive function with one case per typing rule. The interesting decisions are representation (contexts, types) and error reporting. After this chapter you should be able to review a checker and judge whether it implements the rules it claims.

## 10.1 Contexts

With nameless terms (Chapter 6), the context is a list: index i refers to the i-th nearest binding.

~~~python
from dataclasses import dataclass

@dataclass(frozen=True)
class Bool:
    def __str__(self): return "Bool"

@dataclass(frozen=True)
class Arrow:
    domain: object
    codomain: object
    def __str__(self):
        left = f"({self.domain})" if isinstance(self.domain, Arrow) else str(self.domain)
        return f"{left} → {self.codomain}"

EMPTY = ()

def bind(ctx, name, ty):
    return ((name, ty), *ctx)          # a new context; the old one is untouched

def lookup(ctx, index):
    if not 0 <= index < len(ctx):
        raise TypeError(f"unbound variable index {index}")
    return ctx[index][1]
~~~

A persistent (never mutated) context makes scoping automatic. A production compiler uses a hash map with an undo stack, which is faster for large scopes and is where scoping bugs tend to appear.

## 10.2 Terms and types

Types get their own datatype, separate from terms; in this calculus a term can contain a type (an annotation) but a type never contains a term.

~~~python
@dataclass(frozen=True)
class Var: index: int
@dataclass(frozen=True)
class Lam: name: str; ty: object; body: object
@dataclass(frozen=True)
class App: fn: object; arg: object
@dataclass(frozen=True)
class Lit: value: bool
@dataclass(frozen=True)
class If: cond: object; then: object; orelse: object
~~~

Type equality is structural: two arrow types are equal when both parts are. Dataclass `==` does that here. It stops being enough once types have names that can be defined (Chapter 20), bound variables (Chapter 23) or computation (Chapter 29); route every comparison through one function so it can grow.

~~~python
def same(a, b):
    return a == b

assert str(Arrow(Arrow(Bool(), Bool()), Bool())) == "(Bool → Bool) → Bool"
~~~

## 10.3 Typechecking

~~~python
class CheckError(TypeError):
    pass

def type_of(t, ctx=EMPTY):
    match t:
        case Var(i):
            return lookup(ctx, i)
        case Lam(name, ty, body):
            return Arrow(ty, type_of(body, bind(ctx, name, ty)))
        case App(fn, arg):
            f, a = type_of(fn, ctx), type_of(arg, ctx)
            if not isinstance(f, Arrow):
                raise CheckError(f"cannot apply a value of type {f}")
            if not same(f.domain, a):
                raise CheckError(f"argument has type {a}, expected {f.domain}")
            return f.codomain
        case Lit():
            return Bool()
        case If(c, a, b):
            if not same(type_of(c, ctx), Bool()):
                raise CheckError("guard is not a Bool")
            result, other = type_of(a, ctx), type_of(b, ctx)
            if not same(result, other):
                raise CheckError(f"branches have types {result} and {other}")
            return result
    raise CheckError(f"unknown term {t!r}")

B = Bool()
negate = Lam("b", B, If(Var(0), Lit(False), Lit(True)))
assert type_of(negate) == Arrow(B, B)
assert type_of(App(negate, Lit(True))) == B
for bad, message in [(App(Lit(True), Lit(True)), "cannot apply"),
                     (App(negate, negate), "expected Bool"),
                     (If(Lit(True), Lit(True), negate), "branches"),
                     (Var(0), "unbound")]:
    try:
        type_of(bad)
    except TypeError as error:
        assert message in str(error), error
    else:
        raise AssertionError(bad)
~~~

The last case of `type_of` matters: without it a new term form silently returns `None`.

**Termination** of the checker is obvious: every recursive call is on a smaller term. **Cost** is linear in the term, apart from type comparisons; with large types, hash-consing (sharing identical types) makes comparison constant time.

### Error quality

The checker above reports the first error and gives no location. Real checkers attach source positions to nodes, continue after an error by assigning a special "error" type that is compatible with everything (to avoid cascades), and say which side the expectation came from. **Trade-off:** synthesizing every type bottom-up, as here, is simple; **bidirectional** checking also pushes expected types downward, which lets lambdas omit annotations where the context determines them and yields better messages.

### Experiments to run with your AI

1. *"Make this checker bidirectional: add `check(term, expected)` and allow unannotated lambdas in argument position."* **Predict first** which of the four bad programs gets a different message.
2. *"Fuzz the checker: generate random terms, and for every one it accepts, evaluate it and confirm it never gets stuck."* Predict what fraction of random terms are well typed at depth 4.
3. *"Delete the branch-equality test and let the fuzzer find the bug."* Predict how many terms it needs.

## Exam practice and answers

1. Why does `bind` return a new tuple?
2. Where would you check that an annotation is meaningful, if the language had user-defined type names?
3. Why is an "error type" useful after a failure?
4. What goes wrong if `App` compares `f.codomain` with the argument type?

**Answers:** 1. So sibling subterms cannot see each other's bindings. 2. In the `Lam` case, before extending the context, against a context of declared type names. 3. It stops one mistake from producing a chain of follow-on errors. 4. It accepts functions applied to values of their result type, which can get stuck, and rejects correct calls whenever domain and codomain differ.

**Questions to ask when reviewing AI-written checkers:** Is there a fallthrough case? Which function decides type equality, and is it the only one? Do errors carry positions?
