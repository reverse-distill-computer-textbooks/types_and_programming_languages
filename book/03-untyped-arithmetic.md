# Book 3. Evaluating Booleans and natural numbers

Before adding types we need something that can go wrong. This chapter defines a language with only `true`, `false`, `if`, `0`, `succ`, `pred` and `iszero`, and says precisely what its programs mean. It is small enough to prove everything about, and it already contains the failure that types exist to prevent. You should finish able to run a term by hand, say why it stops, and recognize a stuck term.

## 3.1 Introduction

~~~text
t ::= true | false | if t then t else t
    | 0 | succ t | pred t | iszero t
~~~

`t` is a **metavariable**: it stands for any term while we talk *about* the language; it is not a variable *in* the language, which has none. A program is just a term. `succ (succ (succ 0))` is the number three; there are no other number literals.

Nothing in this grammar stops you from writing `succ true` or `if 0 then 0 else 0`. They are syntactically fine and semantically meaningless, which is the motivation for Chapter 8.

## 3.2 Syntax

The same set of terms can be defined three equivalent ways: as the smallest set closed under "if t₁, t₂, t₃ are terms, so are succ t₁, if t₁ then t₂ else t₃, …"; as inference rules; or concretely, by stages, where S₀ is empty and Sᵢ₊₁ contains every term built from members of Sᵢ. The staged version makes one fact obvious: every term is finite and has a smallest stage at which it appears.

We mean abstract syntax: trees, not strings. Parentheses only show the tree.

## 3.3 Induction on terms

Because every term is built from smaller ones, functions can be defined by recursion on terms and properties proved by induction.

~~~python
TRUE, FALSE, ZERO = ("true",), ("false",), ("zero",)

def succ(t): return ("succ", t)
def pred(t): return ("pred", t)
def iszero(t): return ("iszero", t)
def if_(c, a, b): return ("if", c, a, b)

def size(t):
    return 1 + sum(size(child) for child in t[1:])

def depth(t):
    return 1 + max((depth(child) for child in t[1:]), default=0)

def constants(t):
    if len(t) == 1:
        return {t[0]}
    return set().union(*(constants(child) for child in t[1:]))

sample = if_(iszero(ZERO), succ(ZERO), FALSE)
assert size(sample) == 6 and depth(sample) == 3
assert len(constants(sample)) <= size(sample)
~~~

The last line is a lemma: a term has no more distinct constants than its size. The proof is by induction on t: a constant has one of each; `succ`, `pred` and `iszero` add size but no constants; for `if`, the union of three sets is no larger than the sum of their sizes. Three proof styles are available (induction on depth, on size, or **structural** induction on immediate subterms). Structural induction is usually the cleanest.

## 3.4 Semantic styles

| style | says | good for | weak at |
|---|---|---|---|
| **operational** | how a term steps on an abstract machine | implementations; this book's proofs | high-level reasoning about equivalence |
| **denotational** | which mathematical object a term denotes | equations between programs, ignoring steps | needs real mathematics for recursion |
| **axiomatic** | which logical laws hold of a program | verifying programs (Hoare logic) | does not say how to run them |

Operational semantics comes in two forms. **Small-step** defines single transitions t → t′. **Big-step** defines t ⇓ v, "t evaluates to value v", in one derivation. Small-step can talk about where a computation stopped or whether it runs forever; big-step is shorter and closer to a recursive interpreter.

## 3.5 Evaluation

### Values and rules

A **value** is a finished result: `true`, `false`, or a numeric value `0`, `succ 0`, `succ (succ 0)`, …. Each rule either **computes** something or says **where to work next** (a congruence rule).

~~~text
computation                              congruence
if true then a else b  → a               c → c′  gives  if c then a else b → if c′ then a else b
if false then a else b → b               t → t′  gives  succ t → succ t′
pred 0        → 0                        t → t′  gives  pred t → pred t′
pred (succ n) → n                        t → t′  gives  iszero t → iszero t′
iszero 0        → true
iszero (succ n) → false                  (n is a numeric value)
~~~

The restriction that n be a numeric value matters: without it `pred (succ (pred 0))` could be reduced two ways. There is deliberately no rule reducing inside the branches of `if`: the guard decides first, so the untaken branch is never run.

A single step is justified by a derivation tree: the computation rule at the leaf, wrapped by congruence rules. `→*` is the reflexive-transitive closure: zero or more steps.

~~~python
def is_numeric(t):
    return t == ZERO or (t[0] == "succ" and is_numeric(t[1]))

def is_value(t):
    return t in (TRUE, FALSE) or is_numeric(t)

def step(t):
    """One small step, or None if no rule applies."""
    match t:
        case ("if", ("true",), a, _): return a
        case ("if", ("false",), _, b): return b
        case ("if", c, a, b):
            c2 = step(c)
            return None if c2 is None else if_(c2, a, b)
        case ("pred", ("zero",)): return ZERO
        case ("pred", ("succ", n)) if is_numeric(n): return n
        case ("iszero", ("zero",)): return TRUE
        case ("iszero", ("succ", n)) if is_numeric(n): return FALSE
        case (op, sub) if op in ("succ", "pred", "iszero"):
            s = step(sub)
            return None if s is None else (op, s)
    return None

def normalize(t):
    while (next_t := step(t)) is not None:
        t = next_t
    return t

assert normalize(if_(iszero(pred(succ(ZERO))), succ(ZERO), FALSE)) == succ(ZERO)
stuck = if_(ZERO, TRUE, FALSE)
assert step(stuck) is None and not is_value(stuck)
~~~

### Normal forms, stuck terms and the basic theorems

A term is in **normal form** if no rule applies. Every value is a normal form. The converse fails: `if 0 then true else false`, `succ false` and `pred true` are normal forms that are not values. They are **stuck**, and stuck terms are our model of a run-time type error: the point where a real machine would crash or do something undefined.

- **Determinacy.** If t → t′ and t → t″ then t′ = t″. Proof by induction on the derivation: for each rule that applied to give t′, no other rule can apply to the same t, or it applies to the same subterm, which is deterministic by induction.
- **Uniqueness of normal forms** follows: determinacy leaves only one path.
- **Termination.** Every term reaches a normal form. Every rule makes the term strictly smaller, and sizes are natural numbers, so there is no infinite chain. This proof technique (a decreasing measure) disappears as soon as the language has recursion.

### Big-step and stuck states

~~~text
v ⇓ v        c ⇓ true,  a ⇓ v   gives  if c then a else b ⇓ v        t ⇓ succ n  gives  pred t ⇓ n
~~~

Big-step and small-step agree on which value results. But big-step has no rule at all for `succ true`, so it cannot tell "stuck" from "runs forever". To make errors explicit in small-step, one can add a term `wrong` and rules that produce it from every stuck shape; "never gets stuck" and "never produces wrong" are then the same theorem.

## 3.6 Notes

The design choice to remember: the semantics is a definition you can execute. When a language manual's prose is ambiguous, rules like these are not.

### Experiments to run with your AI

1. *"Add a rule `if t then a else a → a` to this evaluator. Is evaluation still deterministic? Find a counterexample or prove it."* **Predict first.** Try a guard that is stuck.
2. *"Allow reducing inside both branches of `if` before the guard. Which theorems survive?"* Predict what changes once the language can loop.
3. *"Write a big-step evaluator for the same language and property-test that it agrees with the small-step one on 10,000 random terms."* Predict how each reports a stuck term, and check that they agree on those too.

## Exam practice and answers

1. Reduce `iszero (pred (succ (succ 0)))`, naming each computation rule.
2. Is `succ (pred 0)` a value? A normal form?
3. Why does the rule `pred (succ n) → n` require n to be a numeric value?
4. Why does the termination proof fail for a language with a general loop?

**Answers:** 1. Inside `iszero`, `pred (succ (succ 0)) → succ 0` (pred of successor); then `iszero (succ 0) → false`. 2. Neither: it steps to `succ 0`. 3. Without it, `pred (succ (pred 0))` could both discard the `succ` and first reduce the inner `pred`, breaking determinacy. 4. Loop unfolding produces a term at least as large as before, so size no longer decreases, and no other measure can exist for a program that runs forever.

**Questions to ask when reviewing an AI-written interpreter:** Which shapes make it stop without a value, and are they reported as errors or silently returned? Does it evaluate the untaken branch? Is the order of subterm evaluation the one the specification states?
