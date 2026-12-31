# Book 4. A small-step arithmetic interpreter

The book implements Chapter 3 in ML. The point is not the ML: it is the discipline of turning each rule into one piece of code, so that the program can be checked against the definition line by line. These notes use Python, with frozen dataclasses for ML's variants and `match` for its pattern matching. After this chapter you should be able to review an interpreter against its rules and name what the translation added or lost.

## 4.1 Syntax

An ML datatype declares a closed set of constructors, and the compiler warns when a `match` misses one. The closest Python is a family of dataclasses; the warning comes from a static checker, not the interpreter.

~~~python
from dataclasses import dataclass

@dataclass(frozen=True)
class Info:
    line: int = 0

@dataclass(frozen=True)
class Bool:
    value: bool
    info: Info = Info()

@dataclass(frozen=True)
class Zero:
    info: Info = Info()

@dataclass(frozen=True)
class Succ:
    arg: "Term"
    info: Info = Info()

@dataclass(frozen=True)
class Pred:
    arg: "Term"
    info: Info = Info()

@dataclass(frozen=True)
class IsZero:
    arg: "Term"
    info: Info = Info()

@dataclass(frozen=True)
class If:
    cond: "Term"
    then: "Term"
    orelse: "Term"
    info: Info = Info()

Term = Bool | Zero | Succ | Pred | IsZero | If
~~~

The `info` field has no counterpart in the mathematics. It records where the node came from so errors can point at source text. It is worth adding on day one: retrofitting positions into an interpreter means touching every constructor.

## 4.2 Evaluation

### Values

~~~python
def is_numeric(t):
    match t:
        case Zero(): return True
        case Succ(arg): return is_numeric(arg)
        case _: return False

def is_value(t):
    return isinstance(t, Bool) or is_numeric(t)
~~~

### One step per rule

The mathematical relation is partial: some terms have no successor. The function must say so. The book raises an exception (`NoRuleApplies`); returning `None` works too. The important thing is that "no rule" is an explicit outcome and not an accidental crash.

~~~python
class NoRule(Exception):
    pass

def step(t):
    match t:
        case If(cond=Bool(True), then=a): return a
        case If(cond=Bool(False), orelse=b): return b
        case If(c, a, b, info): return If(step(c), a, b, info)
        case Succ(a, info): return Succ(step(a), info)
        case Pred(arg=Zero()): return Zero()
        case Pred(arg=Succ(arg=n)) if is_numeric(n): return n
        case Pred(a, info): return Pred(step(a), info)
        case IsZero(arg=Zero()): return Bool(True)
        case IsZero(arg=Succ(arg=n)) if is_numeric(n): return Bool(False)
        case IsZero(a, info): return IsZero(step(a), info)
        case _: raise NoRule(t)
~~~

Order matters here in a way it does not on paper: the rules on paper are unordered and non-overlapping, while `match` takes the first case. Specific computation cases must precede the general congruence case.

### The driver

~~~python
def evaluate(t):
    while True:
        try:
            t = step(t)
        except NoRule:
            return t

def nat(n):
    return Zero() if n == 0 else Succ(nat(n - 1))

assert evaluate(If(IsZero(Pred(nat(1))), nat(2), Bool(False))) == nat(2)
assert not is_value(evaluate(Pred(Bool(True))))
~~~

Keep the `try` around `step` only. A version that wraps the recursive call to `evaluate` inside the handler grows the stack and can swallow a `NoRule` raised somewhere unintended.

### What small-step costs

Each step searches from the root to the redex and rebuilds the spine, so evaluating a deep term is quadratic. A big-step evaluator does the same work in one pass, at the price of using the host language's stack and hiding intermediate states:

~~~python
def big_step(t):
    match t:
        case Bool() | Zero(): return t
        case If(c, a, b):
            guard = big_step(c)
            if guard == Bool(True): return big_step(a)
            if guard == Bool(False): return big_step(b)
        case Succ(a):
            v = big_step(a)
            if is_numeric(v): return Succ(v)
        case Pred(a):
            v = big_step(a)
            if is_numeric(v): return Zero() if isinstance(v, Zero) else v.arg
        case IsZero(a):
            v = big_step(a)
            if is_numeric(v): return Bool(isinstance(v, Zero))
    raise NoRule(t)

assert big_step(IsZero(Pred(nat(3)))) == Bool(False)
~~~

**When to use which:** small-step for stating and testing semantics, debugging, or interleaving concurrent computations; big-step (or compilation) when you only want the answer.

## 4.3 The rest of the story

A full implementation also has a **lexer** and **parser** producing these trees, and a **printer** for results. They are kept apart from evaluation so that each can be tested alone. Two host-language facts leak into the object language unless you handle them: Python's recursion limit bounds the depth of terms, and Python integers would hide the fact that this language's numbers are unary (a million is a million nested nodes).

~~~python
def parse(tokens):
    head = tokens.pop(0)
    if head in ("true", "false"): return Bool(head == "true")
    if head == "0": return Zero()
    if head == "(":
        inner = parse(tokens)
        assert tokens.pop(0) == ")"
        return inner
    if head == "succ": return Succ(parse(tokens))
    if head == "pred": return Pred(parse(tokens))
    if head == "iszero": return IsZero(parse(tokens))
    if head == "if":
        cond = parse(tokens)
        assert tokens.pop(0) == "then"
        a = parse(tokens)
        assert tokens.pop(0) == "else"
        return If(cond, a, parse(tokens))
    raise SyntaxError(f"unexpected {head!r}")

source = "if iszero ( pred ( succ 0 ) ) then succ 0 else 0"
assert evaluate(parse(source.split())) == nat(1)
~~~

### Experiments to run with your AI

1. *"Move the general `Pred(a)` case above the two specific `Pred` cases in this interpreter. Which tests fail, and why?"* **Predict first** what `pred 0` does.
2. *"Rewrite `step` to use an explicit evaluation-context stack so that evaluation is linear."* Predict the speed ratio on a term with 2,000 nested `pred`s, then measure.
3. *"Translate this interpreter into OCaml and into Rust. Remove one constructor's case in each."* Predict which compiler complains, and with what.

## Exam practice and answers

1. Why does `step` signal "no rule" instead of returning the term unchanged?
2. Give a term on which the small-step and big-step evaluators report the problem differently.
3. What goes wrong if `is_numeric(n)` is dropped from the `Pred(Succ(n))` case?
4. Where would you add a rule `succ (pred n) → n`, and why is it not valid?

**Answers:** 1. "Unchanged" is indistinguishable from a legal step that yields an equal term, and the driver would loop. 2. `if true then (succ false) else 0`: small-step reduces to the stuck `succ false` and returns it; big-step raises while evaluating the branch and gives no intermediate term. 3. `pred (succ (pred true))` would discard the `succ` and produce `pred true`, taking a step the rules do not permit. 4. As a computation case before the `Succ` congruence; it is invalid because `pred 0` is `0`, so `succ (pred 0)` must be `succ 0`, not `0`.

**Questions to ask when reviewing an AI-written evaluator:** Is there one visible case per rule? Do the cases overlap, and is the order right? How is a stuck term told apart from a value? What happens on very deep input?
