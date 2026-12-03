# Book 4. A small-step arithmetic interpreter

**Reading companion:** Pierce, chapter 4. This independent Python 3.10+ implementation illustrates the same design problem as the textbook's ML implementation. See [chapter 3](03-untyped-arithmetic.md) for the rules.

## Model the syntax before evaluating it

Use immutable tuples for tree nodes. Zero is `("zero",)`, not a Python integer; choosing actual integers would blur the distinction between the object language and its implementation. Terms with arguments retain those arguments as subtrees. In a larger implementation, a parser or constructor layer would enforce constructor arity and add source spans to syntax nodes. This evaluator assumes a syntax tree has already passed that layer; an expression of the wrong operand kind is still a legitimate input to the evaluator.

## Translate each reduction rule into a case

Values are normal forms, but not every normal form is a value. Separate the step function from the run loop so the caller can observe that distinction. Match numeric value requirements explicitly instead of asking Python to convert data implicitly. The conditional cases inspect the guard only and never touch the other branch.

~~~python
Z, T, F = ("zero",), ("true",), ("false",)

def numeric(t):
    match t:
        case ("zero",):
            return True
        case ("succ", u):
            return numeric(u)
        case _:
            return False

def value(t):
    return t in (T, F) or numeric(t)

def step(t):
    match t:
        case ("if", ("true",), yes, _):
            return yes
        case ("if", ("false",), _, no):
            return no
        case ("if", guard, yes, no):
            g = step(guard)
            return None if g is None else ("if", g, yes, no)
        case ("pred", ("zero",)):
            return Z
        case ("pred", ("succ", n)) if numeric(n):
            return n
        case ("iszero", ("zero",)):
            return T
        case ("iszero", ("succ", n)) if numeric(n):
            return F
        case ("succ" | "pred" | "iszero" as op, u):
            v = step(u)
            return None if v is None else (op, v)
        case _:
            return None

def run(t, fuel=100):
    if fuel < 0:
        raise ValueError("negative fuel")
    for used in range(fuel + 1):
        if value(t):
            return t
        if used == fuel:
            break
        next_t = step(t)
        if next_t is None:
            raise ValueError(f"stuck: {t!r}")
        t = next_t
    raise TimeoutError("step budget exhausted")

assert run(("pred", ("succ", ("succ", Z)))) == ("succ", Z)
assert run(("iszero", ("pred", Z)), fuel=2) == T
assert run(("if", T, Z, ("pred", F))) == Z
try:
    run(("succ", T))
except ValueError as error:
    assert "stuck" in str(error)
else:
    raise AssertionError("an ill-kinded term must not produce a value")
~~~

**Why:** Keeping the state of one step readable makes the interpreter an executable version of the semantics and gives useful counterexamples. **When:** Start with a direct stepper when rules and evaluator need to be reviewed together. Add a bytecode VM or fast interpreter only after reference-level tests establish which behavior to preserve.

## Integrating the evaluator

A complete command-line tool also needs a lexer, parser, printer, and diagnostics. Preserve the original shape of a stuck subterm for the diagnostic; do not automatically print “syntax error” for an accepted tree that fails during evaluation. Expose a distinct result for exhausting an implementation step budget. In this particular language all syntax trees are finite and every successful step decreases their node count. This fact bounds meaningful evaluation in theory, but a small caller-selected budget can still be too short. After adding general recursion that size argument no longer applies.

For regression tests, include values that take zero steps; two- and three-step traces; a malformed operand that gets stuck; and an unchosen ill-kinded branch that must not run. The last two cases distinguish evaluator behavior from future static checker behavior.

## Exam practice

1. Which order matters between the generic unary case and pred zero?
2. Predict the result for ("if", Z, T, F).
3. Why does the run loop check for a value before testing the budget?

**Answers:** 1. Match the specific reduction first; otherwise stepping zero gives no next step and the interpreter would wrongly get stuck. 2. Stuck: the condition is neither a Boolean nor reducible. 3. A program that finishes on the very last permitted step has legitimately returned a value.
