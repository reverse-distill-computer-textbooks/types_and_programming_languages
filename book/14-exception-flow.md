# Book 14. Type exceptional control flow

Exceptions distinguish a failure in the object language from a defective or incomplete evaluator. A raised exception is its own control outcome, not an ordinary value of every type, and not an expression that silently becomes stuck.

## 14.1 Raising changes the next control step

Start with a payload-free `raise` form. Assign it any expected result type by a typing rule (or represent it with bottom in a calculus that supports subtyping). This rule allows an exceptional branch to coexist with an ordinary result, as in `if bad then raise else 0 : Nat`. It does not permit using an arbitrary normal value at any type.

Ordinary evaluation contexts propagate an exception only from the position they are currently evaluating. For example, left-to-right call-by-value application propagates an exception in the function before trying the argument. Exceptions inside a lambda body do nothing until the body is executed. A top-level uncaught exception is a specified terminal outcome; formulate progress as “value, exceptional outcome, or next step.”

## 14.2 Handlers introduce a boundary

For `try t with h` in the payload-free calculus, require that protected expression `t` and handler `h` have the same result type. If the protected expression reaches a normal value, discard the handler; if it reaches the exceptional outcome, step to the handler. If it is still evaluating, step under `try`. A handler's own newly raised exception propagates outward rather than being caught recursively by the just-used handler.

~~~text
try (if true then raise else 0) with succ 0
→ try raise with succ 0
→ succ 0
~~~

Preservation for the handler transition follows immediately from the handler premise. Preservation for exceptional propagation relies on the destination typing rule for `raise` at that position's expected type. Progress depends on covering both successful and exceptional outcomes explicitly.

## 14.3 Give an exception a structured payload

Choose an exception payload type `E`, such as a variant with several error constructors. In `raise e`, require `e:E` and give the construct the expected result type. Evaluate the payload to a value before propagation. A `try t with x ⇒ h` rule checks `t:T` and checks `h:T` in a context extended with `x:E`. On a raised payload, substitute that value into the handler; the substitution lemma ensures the handled expression retains type `T`.

This Python example demonstrates the control flow, not the static rule. The class models one payload and the protected computation either returns or raises:

~~~python
class OutOfStock(Exception):
    def __init__(self, stock):
        self.stock = stock

def take(stock, requested):
    if requested > stock:
        raise OutOfStock(stock)
    return stock - requested

def reserve_or_keep(stock, requested):
    try:
        return take(stock, requested)
    except OutOfStock as issue:
        return issue.stock

assert reserve_or_keep(7, 3) == 4
assert reserve_or_keep(2, 3) == 2
~~~

The type rule for ordinary exceptions need not say which exceptions can escape. An effect system or checked-exception design can expose that information in typing. A result type such as `Result<T,E>` represents failure as ordinary data instead: callers eliminate the sum explicitly, and no dynamic search for a handler follows just from constructing the error result.

**Why:** Failure is observable behavior, not just an implementation detail of a function returning `T`. **When:** Use exceptions to cross several call frames and handle failure at a sensible boundary. Choose an explicit result or tracked effect when the API should compel callers to consider failure. Don't treat an exception as a substitute for resource cleanup.

## Exam practice

1. For `try raise 9 with x ⇒ succ x` with natural-number payloads, give the result type and reduction.
2. What does `try 0 with raise 5` do if both arms can be typed as `Nat`?
3. Why is it useful to type the payload separately from the result?

**Answers:** 1. `Nat`; it steps to `succ 9`. 2. It returns zero and evaluates no handler. 3. The handler can rely on the payload's type while the surrounding context retains its own expected result type.
