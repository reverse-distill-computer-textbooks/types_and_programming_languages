# 2. Operational semantics and interpreters

## 1. Small-step versus big-step

Write e → e' for one computation step; write e ⇓ v for evaluation to a value. Consider a deterministic, left-to-right expression language with integer literals and addition.

~~~text
(1 + 2) + (3 + 4)
→ 3 + (3 + 4)
→ 3 + 7
→ 10
~~~

**Why:** Small-step semantics exposes intermediate states, side effects and interleavings. Big-step semantics directly describes terminating computations. **When:** Use small steps for concurrency, safety proofs and debugging; use big steps for simple interpreters. A missing big-step derivation alone cannot distinguish divergence from a stuck program.

## 2. Evaluation strategy

Call by value evaluates arguments before application; call by name substitutes an unevaluated argument; call by need shares a delayed result. With effects, the strategies can differ observably.

~~~python
def expensive():
    print("evaluated")
    return 42

def ignore_value(x):
    return 0

def ignore_thunk(thunk):
    return 0

assert ignore_value(expensive()) == 0  # prints
assert ignore_thunk(expensive) == 0    # no print
~~~

**Why:** Evaluation order controls termination, effects and performance. **When:** Strict evaluation is predictable for effectful operations; laziness is useful for streams and avoiding needless work.

## 3. A small-step interpreter

~~~python
def value(e):
    return type(e) is int

def step(e):
    if value(e):
        raise ValueError("already a value")
    op, a, b = e
    if op != "+":
        raise ValueError("unknown operation")
    if not value(a):
        return (op, step(a), b)
    if not value(b):
        return (op, a, step(b))
    return a + b

def evaluate(e, fuel=100):
    for _ in range(fuel):
        if value(e):
            return e
        e = step(e)
    if value(e):
        return e
    raise TimeoutError("fuel exhausted")

assert evaluate(("+", ("+", 1, 2), 4)) == 7
~~~

**Why:** A reference interpreter provides executable semantics against which optimized implementations can be compared. **When:** Start with a small evaluator before adding compilation.

## Exam practice

1. Give a reason a term might have no next step.
2. Explain why a fuel limit does not decide termination.
3. Show the trace of 2 + (3 + 4).

**Answers:** 1. It is a value or stuck. 2. A terminating program may require more fuel. 3. 2 + 7 → 9.
