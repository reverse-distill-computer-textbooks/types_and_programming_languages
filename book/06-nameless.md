# Book 6. Nameless terms

Capture-avoiding substitution with names needs fresh-name generation and alpha-equivalence checks, and implementations get it subtly wrong. De Bruijn's representation replaces each variable occurrence by a number saying which binder it refers to. Alpha-equivalent terms become identical, and substitution becomes arithmetic. After this chapter you should be able to translate both ways and predict every index change in a beta step.

## 6.1 Terms and contexts

An **index** counts the binders between an occurrence and its own binder: 0 means the nearest enclosing lambda, 1 the next one out.

~~~text
λx. x              λ. 0
λx. λy. x          λ. λ. 1
λx. λy. x (y x)    λ. λ. 1 (0 1)
~~~

The same variable gets different numbers at different depths, and the same number can mean different variables. Free variables need a **naming context** that fixes an order for them: with context `x, y, z` (rightmost nearest), z is 0, y is 1, x is 2. Under one more lambda, all of them shift up by one.

A term is an **n-term** if it is well formed in a context of n free variables. Formally the sets of terms are defined together, indexed by n: an abstraction is an n-term if its body is an (n+1)-term.

![A lambda body refers to binders by counting outward](../images/nameless-scope.svg)

~~~python
# Nameless terms: an int (index), ("lam", body) or ("app", f, a).
def remove_names(t, context=()):
    """context lists the names in scope, nearest first."""
    match t:
        case str(x): return context.index(x)
        case ("lam", x, body): return ("lam", remove_names(body, (x, *context)))
        case ("app", f, a): return ("app", remove_names(f, context), remove_names(a, context))

def restore_names(t, context=(), depth=0):
    match t:
        case int(i): return context[i]
        case ("lam", body):
            name = f"v{depth}"
            return ("lam", name, restore_names(body, (name, *context), depth + 1))
        case ("app", f, a):
            return ("app", restore_names(f, context, depth), restore_names(a, context, depth))

first = ("lam", "x", ("lam", "y", "x"))
again = ("lam", "a", ("lam", "b", "a"))
assert remove_names(first) == remove_names(again) == ("lam", ("lam", 1))
~~~

**Cost of the design:** terms are unreadable to people, and every operation that moves a term across a binder must renumber it. **When to use it:** inside compilers, proof checkers and interpreters. Keep names in the syntax tree for error messages; convert at the boundary. Alternatives are *levels* (count from the outermost binder, so moving a term does not renumber its local references) and *locally nameless* (indices for bound variables, names for free ones).

## 6.2 Shifting and substitution

### Shifting

When a term is moved under a new binder, its **free** indices must increase; its bound ones must not. The **cutoff** c separates them: inside the term, an index below c refers to a binder within the term.

~~~text
shift d c k        = k        if k < c
                   = k + d    if k ≥ c
shift d c (λ. t)   = λ. shift d (c+1) t
shift d c (t1 t2)  = (shift d c t1) (shift d c t2)
~~~

~~~python
def shift(t, d, c=0):
    match t:
        case int(k): return k + d if k >= c else k
        case ("lam", body): return ("lam", shift(body, d, c + 1))
        case ("app", f, a): return ("app", shift(f, d, c), shift(a, d, c))

# λ. λ. 1 (0 2): only the 2 is free.
term = ("lam", ("lam", ("app", 1, ("app", 0, 2))))
assert shift(term, 2) == ("lam", ("lam", ("app", 1, ("app", 0, 4))))
~~~

### Substitution

`[j ↦ s] t` replaces index j by s. Each time it passes a lambda, the target number goes up by one and s must be shifted so its own free variables still point to the same binders.

~~~python
def substitute(t, j, s):
    match t:
        case int(k): return s if k == j else k
        case ("lam", body): return ("lam", substitute(body, j + 1, shift(s, 1)))
        case ("app", f, a): return ("app", substitute(f, j, s), substitute(a, j, s))

# [0 ↦ 1] (λ. 1)  =  λ. 2 : the replacement was lifted past the binder.
assert substitute(("lam", 1), 0, 1) == ("lam", 2)
~~~

The key lemma: if t is an n-term and s is an n-term, the result is an n-term.

## 6.3 Evaluation

A beta step removes a lambda, so three things happen:

~~~text
(λ. t12) v2  →  shift -1 ( [0 ↦ shift 1 v2] t12 )
~~~

1. Shift the argument **up** by 1, because it is about to live under the binder of t12.
2. Substitute it for index 0.
3. Shift the whole result **down** by 1, because that binder is gone.

~~~python
def beta(body, argument):
    return shift(substitute(body, 0, shift(argument, 1)), -1)

# Context has z at index 0.  (λx. z x) (λu. u)  must give  z (λu. u).
body = ("app", 1, 0)
identity = ("lam", 0)
assert beta(body, identity) == ("app", 0, identity)
~~~

Inside the body, z is 1, not 0, because `x` sits in between. After the step it is 0 again. The downward shift can never make an index negative: index 0 no longer occurs after substitution.

Check the named and nameless versions against each other. `(λx. λy. x) z` in context `z`: nameless `(λ. λ. 1) 0`. Lift the argument to 1; substitute for index 1 under the inner lambda, lifting again to 2 and giving `λ. 2`; shift down: `λ. 1`, which names as `λy. z`. Correct.

~~~python
assert beta(("lam", 1), 0) == ("lam", 1)
~~~

### Experiments to run with your AI

1. *"Delete the final shift in `beta` and show the smallest closed-looking example that now refers to the wrong binder."* **Predict first** which index is off.
2. *"Reimplement this with de Bruijn levels. Which operations still renumber?"* Predict before reading the answer.
3. *"Property-test that `beta` on nameless terms agrees with capture-avoiding substitution on named terms for 5,000 random closed terms."* Predict which shape of term finds bugs fastest.

## Exam practice and answers

1. Write `λf. λx. f (f x)` with indices.
2. In context `a, b` (b nearest), what is `λx. a b x`?
3. Compute `shift 2 1 (λ. 0 1 2 3)`.
4. Why is alpha-equivalence testing trivial in this representation?

**Answers:** 1. `λ. λ. 1 (1 0)`. 2. `λ. 2 1 0`. 3. Under the lambda the cutoff is 2, so only indices 2 and 3 move: `λ. 0 1 4 5`. 4. Names were the only difference between alpha-equivalent terms and they are gone, so structural equality suffices.

**Questions to ask when reviewing AI-written binder code:** What is the cutoff when entering a binder? Is the substituted term shifted on each descent? After removing a binder, are free indices lowered? Are term indices and type indices (Chapter 25) kept apart?
