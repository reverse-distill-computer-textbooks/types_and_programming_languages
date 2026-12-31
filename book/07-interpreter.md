# Book 7. Implementing a nameless lambda evaluator

This chapter turns Chapter 6 into a working program. The mathematics is settled; the engineering questions are how to represent terms, how to keep the three index operations from drifting apart, and how to make evaluation stop when it should. The complete [runnable module](../examples/nameless.py) is small enough to review in one sitting, and its [tests](../tests/test_nameless.py) state what it must do.

## 7.1 Terms and contexts

~~~python
from dataclasses import dataclass

@dataclass(frozen=True)
class Var:
    index: int
    size: int          # length of the context where the variable occurs

@dataclass(frozen=True)
class Lam:
    hint: str          # only for printing
    body: object

@dataclass(frozen=True)
class App:
    fn: object
    arg: object
~~~

Two fields are engineering, not mathematics. `size` is a self-check: every variable records how many bindings should surround it, so a forgotten shift shows up as an inconsistency at print time instead of a silently wrong program. `hint` keeps the source name so output is readable. The printer must still pick a fresh variant when the hint would capture:

~~~python
def show(t, names=()):
    match t:
        case Var(index, size):
            if size != len(names):
                return "[bad index]"
            return names[index]
        case Lam(hint, body):
            name = hint
            while name in names:
                name += "'"
            return f"(λ{name}. {show(body, (name, *names))})"
        case App(f, a):
            return f"({show(f, names)} {show(a, names)})"

assert show(Lam("x", Lam("x", Var(1, 2)))) == "(λx. (λx'. x))"
~~~

## 7.2 Shifting and substitution

Shifting, substitution and (later) type substitution share one traversal: walk the tree, count binders, do something at each variable. Writing that walk once means the binder-counting can only be wrong in one place.

~~~python
def walk(t, on_var, depth=0):
    match t:
        case Var():
            return on_var(t, depth)
        case Lam(hint, body):
            return Lam(hint, walk(body, on_var, depth + 1))
        case App(f, a):
            return App(walk(f, on_var, depth), walk(a, on_var, depth))

def shift(t, d, cutoff=0):
    def on_var(v, depth):
        moved = v.index + d if v.index >= depth else v.index
        return Var(moved, v.size + d)
    return walk(t, on_var, cutoff)

def substitute(t, j, s):
    def on_var(v, depth):
        return shift(s, depth) if v.index == j + depth else v
    return walk(t, on_var)

def beta(body, value):
    return shift(substitute(body, 0, shift(value, 1)), -1)
~~~

Compare with Chapter 6: here `s` is shifted once, by the whole depth, at the point of use, instead of by one at every binder. The results are equal and the second traversal of `s` happens only where it is needed.

## 7.3 Evaluation

~~~python
class NoRule(Exception):
    pass

def step(t):
    match t:
        case App(Lam(_, body), Lam() as v):
            return beta(body, v)
        case App(Lam() as f, a):
            return App(f, step(a))
        case App(f, a):
            return App(step(f), a)
    raise NoRule

def evaluate(t, fuel=1000):
    for _ in range(fuel):
        try:
            t = step(t)
        except NoRule:
            return t
    raise TimeoutError("fuel exhausted: termination unknown")

identity = Lam("x", Var(0, 1))
const = Lam("x", Lam("y", Var(1, 2)))
assert evaluate(App(App(const, identity), Lam("z", Var(0, 1)))) == identity

delta = Lam("x", App(Var(0, 1), Var(0, 1)))
try:
    evaluate(App(delta, delta), fuel=20)
except TimeoutError:
    pass
else:
    raise AssertionError("omega should not finish")
~~~

A lambda is a value even when its body contains a redex; evaluation does not go under binders. A free variable in function position leaves a term that is neither a value nor able to step: with only closed input this cannot happen.

The **fuel** limit is a testing device. Running out says nothing about whether the program terminates.

### What this evaluator costs, and the alternative

Substitution copies the argument into every occurrence and traverses the body on each call. Real interpreters instead evaluate under an **environment** and build **closures**, pairing a lambda's body with the values its free indices refer to:

~~~python
def run(t, env=()):
    match t:
        case Var(index):
            return env[index]
        case Lam(_, body):
            return (body, env)                 # closure
        case App(f, a):
            body, saved = run(f, env)
            return run(body, (run(a, env), *saved))

body, env = run(App(App(const, identity), identity))
assert body == identity.body and env == ()
~~~

No shifting at all, and no copying. The price is that the result is not a term: to print it you must substitute the environment back in. **When to use which:** substitution to mirror the semantics and test a specification; closures to run programs.

## 7.4 Notes

The book's ML version and this one make the same choices. The thing to carry forward is the single traversal parameterized by what happens at a variable; Chapter 25 reuses it for types.

### Experiments to run with your AI

1. *"Introduce an off-by-one in `shift`'s cutoff and see whether `show` reports `[bad index]`."* **Predict first** which kind of mistake the `size` field catches and which it cannot.
2. *"Change `step` to normalize under lambdas. Which existing test fails?"* Predict it from the test names.
3. *"Time `evaluate` against `run` on Church-numeral multiplication of 30 by 30."* Predict the ratio.

## Exam practice and answers

1. Why keep a `hint` if indices already identify variables?
2. Why does `shift` also change `size`?
3. Under call by value, what happens to `(λx. λy. y) omega`?
4. In the closure evaluator, why must the closure capture `env` rather than use the environment at the call site?

**Answers:** 1. For printing and diagnostics only; equality and evaluation must ignore it, so compare terms with hints normalized when names differ. 2. The term now lives in a longer or shorter context, and the check would otherwise fail on correct programs. 3. It never reaches beta for the outer function: the argument is stepped forever. 4. Otherwise variables would resolve to whatever is bound where the function is called, which is dynamic scoping.

**Questions to ask when reviewing an AI-written evaluator:** Is there one traversal or three hand-written ones? Is scoping lexical? Is the step limit reported differently from a stuck term? Does recursion depth in the host language bound program size?
