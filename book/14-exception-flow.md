# Book 14. Exceptions

Some operations cannot produce a normal result: a missing key, a failed parse, division by zero. Returning a special value forces every caller to test for it, and forgetting is silent. Exceptions transfer control to a handler instead. After this chapter you should be able to trace propagation and choose between exceptions and error values.

## 14.1 Raising exceptions

The smallest version adds one term, `error`, which aborts everything around it:

~~~text
error t2 → error            v1 error → error            Γ ⊢ error : T   (for any T)
~~~

The context is discarded one layer at a time: it is **non-local** control. Note the order: in `v1 error` the function must already be a value, so a looping function position is not skipped.

`error` has **every** type, so that `if x then 0 else error` checks. That breaks uniqueness of types. Real checkers use a bottom type `Bot` with subtyping (Chapter 15) or a fresh type variable (Chapter 22). `error` is a normal form but **not** a value, and progress is restated: a well-typed closed term is a value, `error`, or can step.

## 14.2 Handling exceptions

~~~text
try v with h     → v                 success: the handler is dropped
try error with h → h                 failure: run the handler
t1 → t1′ gives   try t1 with h → try t1′ with h

Γ ⊢ t : T    Γ ⊢ h : T    gives    Γ ⊢ try t with h : T
~~~

Both arms have the same type, as with `if`. Handlers are **dynamically scoped**: an exception is caught by the nearest enclosing `try` on the **call stack** at run time, not by the one textually surrounding the raising code.

~~~python
def evaluate(t):
    """Terms: int, "error", ("add", a, b), ("try", t, handler)."""
    match t:
        case int(): return t
        case "error": raise ArithmeticError("object-language error")
        case ("add", a, b): return evaluate(a) + evaluate(b)
        case ("try", body, handler):
            try:
                return evaluate(body)
            except ArithmeticError:
                return evaluate(handler)

assert evaluate(("add", 1, ("try", ("add", 2, "error"), 10))) == 11
~~~

The `2 + …` around the error is abandoned; the `1 + …` outside the handler is not. This interpreter borrows Python's exceptions; a small-step one would propagate `error` frame by frame.

Effects are not undone:

~~~python
log = []
try:
    log.append("started")
    raise ValueError
except ValueError:
    pass
assert log == ["started"]
~~~

## 14.3 Exceptions carrying values

`raise v` passes a value to the handler, which is now a function:

~~~text
try (raise v) with h → h v
Γ ⊢ t : T_exn  gives  Γ ⊢ raise t : T
Γ ⊢ t : T    Γ ⊢ h : T_exn → T    gives   Γ ⊢ try t with h : T
~~~

All raises in the program must agree on one type T_exn, because a handler cannot know which raise it will receive. The choices for it:

| T_exn | consequence |
|---|---|
| `Nat` (error codes) | simple; meaning lives in documentation |
| `String` | readable; handlers must parse |
| a variant type | handlers can match; adding a case changes the type globally |
| an **extensible** variant (ML `exn`) or a class hierarchy (Java `Throwable`) | libraries add exceptions independently; handlers need a catch-all |

Java's **checked** exceptions additionally put the raisable set into function types, so the checker verifies handling: more safety, more annotation burden, friction with higher-order code. A type system like the one above does **not** track which exceptions a function may raise.

### Exceptions or result values?

| | exceptions | `Result`/`Option` values |
|---|---|---|
| visible in the type | usually not | yes |
| forced handling | no | yes (with exhaustive match) |
| distance to handler | any | one call at a time (`?` helps) |
| cost on success | about zero in many implementations | a tag check |
| fits | rare failures handled far away | expected outcomes the caller must decide |

~~~python
def parse_age(s):
    return ("ok", int(s)) if s.isdigit() else ("err", f"not a number: {s!r}")

match parse_age("4x"):
    case ("ok", n): raise AssertionError(n)
    case ("err", message): assert "4x" in message
~~~

### Experiments to run with your AI

1. *"Put a `try` around a place where a function is **defined**, then call the function outside it. Does the handler run?"* **Predict first.**
2. *"Rewrite an exception-based parser to return `Result` values in Rust. Count the lines that mention errors."* Predict which version hides more control flow.
3. *"Make this evaluator small-step with explicit `error` propagation rules."* Predict how many new rules each term constructor needs.

## Exam practice and answers

1. What does `try ((λx. 0) error) with 5` evaluate to?
2. Why can `error` have any type without breaking preservation?
3. Why must all `raise` expressions share a type?
4. Name one problem exceptions create for resource handling.

**Answers:** 1. 5: the argument is evaluated before the call, so the error propagates past the function that would have ignored it. 2. It never produces a value that could be used at that type; it only removes its context. 3. The handler has one parameter type and can receive any of them. 4. Code between the raise and the handler is abandoned, so releasing resources needs `finally`, context managers or destructors.

**Questions to ask when reviewing AI-written error handling:** Is there a bare `except` that hides programming errors? Is partial work rolled back? Is the handler at the level that can actually decide? Are expected outcomes modeled as exceptions?
