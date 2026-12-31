# Book 8. Making arithmetic type-safe

Chapter 3's language has stuck programs such as `pred true`. We now find a way to reject them without running them: give terms types, prove that a typed term never gets stuck. This short chapter contains the whole method that the rest of the book repeats for bigger languages. After it you should be able to write a typing rule, build a derivation, and structure a safety proof.

## 8.1 Types

~~~text
T ::= Bool | Nat
~~~

A type describes the shape of the value a term will produce, if it produces one. Saying `t : Nat` does not require running t: the claim is computed from t's structure. Because it must cover every possible run without performing any, the classification is conservative: `if true then 0 else false` evaluates to a number but will be rejected.

## 8.2 The typing relation

~~~text
 true : Bool     false : Bool     0 : Nat

 c : Bool    a : T    b : T              t : Nat           t : Nat           t : Nat
 ----------------------------          -------------     -------------     ----------------
   if c then a else b : T               succ t : Nat      pred t : Nat      iszero t : Bool
~~~

The relation `t : T` is the smallest one closed under these rules. A term is **well typed** if some T exists. The conditional rule is where the conservatism lives: both branches must have the same type T, whatever the guard turns out to be.

A **derivation** is a tree of rule instances proving a judgment:

~~~text
   0 : Nat                                   0 : Nat
 -----------------                        -------------
 iszero 0 : Bool          0 : Nat          pred 0 : Nat
 ---------------------------------------------------------
        if iszero 0 then 0 else pred 0 : Nat
~~~

The **inversion lemma** reads the rules backwards: if `if c then a else b : R`, then necessarily `c : Bool`, `a : R`, `b : R`. It holds because exactly one rule matches each form of term, and it *is* the checking algorithm:

~~~python
def type_of(t):
    match t:
        case ("true",) | ("false",): return "Bool"
        case ("zero",): return "Nat"
        case ("succ" | "pred", a):
            require(type_of(a), "Nat", t)
            return "Nat"
        case ("iszero", a):
            require(type_of(a), "Nat", t)
            return "Bool"
        case ("if", c, a, b):
            require(type_of(c), "Bool", t)
            result = type_of(a)
            require(type_of(b), result, t)
            return result

def require(actual, expected, term):
    if actual != expected:
        raise TypeError(f"{term[0]}: expected {expected}, got {actual}")

ZERO, TRUE, FALSE = ("zero",), ("true",), ("false",)
assert type_of(("if", ("iszero", ZERO), ZERO, ("pred", ZERO))) == "Nat"
for bad in [("pred", TRUE), ("if", TRUE, ZERO, FALSE)]:
    try:
        type_of(bad)
    except TypeError:
        pass
    else:
        raise AssertionError(bad)
~~~

**Uniqueness of types:** here each term has at most one type, with one derivation. Both properties are lost in later systems (subtyping gives many types; Chapter 15), and then an algorithm needs more work than reading the rules backwards.

## 8.3 Safety = progress + preservation

**Safety** means a well-typed term never reaches a stuck state. It is proved as two local facts.

- **Progress:** a well-typed term is a value, or it can take a step.
- **Preservation:** if a well-typed term takes a step, the result is well typed, here with the same type.

Chaining them: start well typed; you are either done or can step; after stepping you are still well typed; repeat. Neither half suffices. Progress alone allows stepping into a stuck term. Preservation alone allows being stuck right now.

**Canonical forms lemma** (needed for progress): a value of type Bool is `true` or `false`; a value of type Nat is a numeric value. So when the guard of an `if` is a value, the typing tells us a computation rule applies.

Progress goes by induction on the typing derivation. For `pred a` with `a : Nat`: by induction, a steps (then `pred a` steps by congruence) or a is a value, hence numeric by canonical forms, hence `0` or `succ n`, and a computation rule applies.

Preservation also goes by induction on the derivation, with a case analysis on which evaluation rule fired. For `if true then a else b : T`, inversion gives `a : T`, and a is the result. For a congruence step `c → c′`, induction gives `c′ : Bool`, and the same typing rule reassembles the whole.

A finite test cannot prove the theorem, but it can falsify a change to the rules:

~~~python
import itertools

def is_numeric(t):
    return t == ZERO or (t[0] == "succ" and is_numeric(t[1]))

def step(t):
    match t:
        case ("if", ("true",), a, _): return a
        case ("if", ("false",), _, b): return b
        case ("if", c, a, b):
            c2 = step(c)
            return None if c2 is None else ("if", c2, a, b)
        case ("pred", ("zero",)): return ZERO
        case ("pred", ("succ", n)) if is_numeric(n): return n
        case ("iszero", ("zero",)): return TRUE
        case ("iszero", ("succ", n)) if is_numeric(n): return FALSE
        case (op, a) if op in ("succ", "pred", "iszero"):
            s = step(a)
            return None if s is None else (op, s)

def terms(depth):
    if depth == 0:
        return [TRUE, FALSE, ZERO]
    small = terms(depth - 1)
    out = list(small)
    out += [(op, a) for op in ("succ", "pred", "iszero") for a in small]
    out += [("if", c, a, b) for c, a, b in itertools.product(small[:6], repeat=3)]
    return out

def safe(t):
    try:
        ty = type_of(t)
    except TypeError:
        return True                      # the theorem says nothing about ill-typed terms
    s = step(t)
    if s is None:
        return t in (TRUE, FALSE) or is_numeric(t)   # progress
    return type_of(s) == ty                          # preservation

assert all(safe(t) for t in terms(2))
~~~

![Progress and preservation together rule out stuck states](../images/safety.svg)

**What safety does not say.** It says nothing about termination (here true for other reasons), and nothing about ill-typed terms: `if true then 0 else false` runs fine. It is also a statement about a particular semantics: had we defined `pred 0` to have no rule, progress would fail and the designer would need either a richer type system (non-zero numbers) or an explicit run-time error that progress permits.

### Experiments to run with your AI

1. *"Add the rule `0 : Bool`. Which theorem fails, and give the shortest counterexample."* **Predict first**: progress or preservation.
2. *"Remove the `pred 0 → 0` rule and repair safety by adding a `raise` term."* Predict the new wording of progress.
3. *"Type the two branches of `if` independently and give the result the first branch's type. Find a well-typed stuck term."* Predict its depth.

## Exam practice and answers

1. Draw the derivation for `succ (if true then 0 else 0) : Nat`.
2. Does preservation hold in reverse: if `t → t′` and `t′ : T`, is `t : T`?
3. Which lemma does progress need that preservation does not?
4. A language has a well-typed program that divides by zero and raises an exception. Is it unsafe?

**Answers:** 1. Axioms `true : Bool`, `0 : Nat`, `0 : Nat`; the if rule gives `Nat`; the succ rule gives `Nat`. 2. No: `if true then 0 else false → 0`. This direction is called subject expansion. 3. Canonical forms. 4. No, if raising is a defined step of the semantics; safety excludes *stuck* states, not all failures.

**Questions to ask when reviewing an AI-written type checker:** Does every syntactic form have a case that either types or rejects it? Are both branches checked? Is there a property test that runs well-typed terms and confirms they never get stuck?
