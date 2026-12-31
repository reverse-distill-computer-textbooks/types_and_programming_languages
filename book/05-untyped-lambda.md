# Book 5. Computing with untyped lambda terms

The lambda-calculus has only variables, functions and application, yet it can express every computable function. That makes it the standard core for studying programming languages: whatever is proved about it carries over to the function-and-scope part of real ones. After this chapter you should be able to identify free and bound variables, substitute without capture, reduce under a given strategy, and encode data and recursion.

## 5.1 Basics

### Syntax

~~~text
t ::= x          variable
    | λx. t      abstraction (a function of x with body t)
    | t t        application
~~~

Application associates to the left (`s t u` means `(s t) u`), and a lambda's body extends as far right as possible (`λx. λy. x y x` means `λx. (λy. ((x y) x))`). The grammar describes trees; parentheses only disambiguate the printed form.

`t`, `s`, `u` are metavariables standing for any term. `x`, `y`, `z` are used both as metavariables over variable names and as actual names, which context resolves.

### Scope

In `λx. t`, `λx` **binds** the occurrences of x in t that are not bound by a nearer `λx`. Other occurrences are **free**. A term with no free variables is **closed**, also called a **combinator**; `id = λx. x` is the simplest.

~~~python
# A term is a name, ("lam", name, body) or ("app", function, argument).
def lam(x, body): return ("lam", x, body)
def app(f, a): return ("app", f, a)

def free(t):
    match t:
        case str(x): return {x}
        case ("lam", x, body): return free(body) - {x}
        case ("app", f, a): return free(f) | free(a)

assert free(lam("y", app("x", "y"))) == {"x"}
assert free(app(lam("x", "x"), "x")) == {"x"}   # one bound x, one free x
~~~

### Operational semantics

The only computation is **beta-reduction**: a function applied to an argument becomes its body with the argument substituted for the parameter.

~~~text
(λx. body) arg  →  [x ↦ arg] body
~~~

The left side is a **redex**. The strategies differ only in which redex may fire:

| strategy | rule | used by |
|---|---|---|
| full beta | any redex, anywhere | equational reasoning, optimizers |
| normal order | leftmost, outermost first | finds a normal form if one exists |
| call by name | outermost, never inside a lambda | Algol 60; the idea behind lazy evaluation |
| call by need | call by name, but each argument evaluated at most once and shared | Haskell |
| call by value | outermost, only when the argument is a value, never inside a lambda | most languages; this book |

With `id (id (λz. id z))`, full beta may start at any of three redexes. Call by value steps to `id (λz. id z)`, then to `λz. id z`, and stops: the redex under `λz` is not touched. Normal order would go on to `λz. z`.

**Why not always the strategy most likely to terminate?** Call by name can re-evaluate an argument at every use, and call by need pays for suspended computations and makes memory use hard to predict. Call by value has predictable cost and order, which matters once there are side effects; it loses on arguments that are never used.

## 5.2 Programming in the lambda-calculus

### Multiple arguments

A two-argument function is a function returning a function: `λx. λy. s`, applied as `f v w`. This is **currying**, and it gives partial application for free.

### Church booleans

A boolean is a chooser: it takes two alternatives and returns one.

~~~text
tru = λt. λf. t        fls = λt. λf. f
test = λl. λm. λn. l m n
and = λb. λc. b c fls
pair = λf. λs. λb. b f s      fst = λp. p tru      snd = λp. p fls
~~~

### Church numerals

The number n is "apply a function n times": `c0 = λs. λz. z`, `c2 = λs. λz. s (s z)`. Arithmetic is composition of those applications:

~~~python
tru = lambda t: lambda f: t
fls = lambda t: lambda f: f
pair = lambda a: lambda b: lambda pick: pick(a)(b)
fst = lambda p: p(tru)
snd = lambda p: p(fls)

c0 = lambda s: lambda z: z
scc = lambda n: lambda s: lambda z: s(n(s)(z))            # one more application
plus = lambda m: lambda n: lambda s: lambda z: m(s)(n(s)(z))
times = lambda m: lambda n: m(plus(n))(c0)                # add n, m times
iszro = lambda m: m(lambda _: fls)(tru)

to_int = lambda n: n(lambda k: k + 1)(0)                  # for checking only
c2 = scc(scc(c0))
c3 = scc(c2)
assert to_int(plus(c2)(c3)) == 5 and to_int(times(c2)(c3)) == 6

# Predecessor is the hard one: walk up, remembering the previous number.
zz = pair(c0)(c0)
ss = lambda p: pair(snd(p))(plus(scc(c0))(snd(p)))
prd = lambda m: fst(m(ss)(zz))
assert to_int(prd(c3)) == 2 and to_int(prd(c0)) == 0
~~~

Note the cost: `prd cₙ` takes on the order of n steps, because a numeral can only be consumed from the bottom. This is why real languages keep primitive numbers. Equality of numbers can be built from predecessor and `iszro`.

Under call by value the encoded numeral you get back may be an unreduced term that only *behaves* like the number; compare behavior, not syntax.

### Enriching the calculus

It is often clearer to reason in the calculus extended with primitive booleans and numbers (λNB). Converting is mechanical: `realbool = λb. b true false`.

### Recursion

Some terms never reach a normal form. `omega = (λx. x x) (λx. x x)` steps to itself: it **diverges**. Self-application is also the key to recursion without named definitions. The call-by-value fixed-point combinator is

~~~text
fix = λf. (λx. f (λy. x x y)) (λx. f (λy. x x y))
~~~

The inner `λy. x x y` delays unrolling until an argument arrives; without it (the Y combinator) call by value loops before `f` ever runs.

~~~python
fix = lambda f: (lambda x: f(lambda y: x(x)(y)))(lambda x: f(lambda y: x(x)(y)))
factorial = fix(lambda again: lambda n: 1 if n == 0 else n * again(n - 1))
assert factorial(5) == 120
~~~

`fix g` behaves as `g (fix g)`: the function receives "itself" as its first argument.

## 5.3 Formalities

### Substitution, and the two mistakes

`[x ↦ s] t` must replace only **free** occurrences of x, and must not let a binder inside t **capture** a free variable of s. Naively, `[x ↦ y](λy. x)` gives `λy. y`: the constant function became the identity. The fix is to rename the binder first. Terms that differ only in bound names are **alpha-equivalent** and are treated as the same term.

~~~python
def fresh(avoid, base):
    while base in avoid:
        base += "'"
    return base

def subst(t, x, s):
    match t:
        case str(y):
            return s if y == x else y
        case ("app", f, a):
            return app(subst(f, x, s), subst(a, x, s))
        case ("lam", y, body):
            if y == x:                     # x is shadowed: stop
                return t
            if y in free(s):               # would capture: rename y first
                z = fresh(free(s) | free(body) | {x}, y)
                body, y = subst(body, y, z), z
            return lam(y, subst(body, x, s))

assert subst(lam("y", "x"), "x", "y") == lam("y'", "y")
assert subst(lam("x", "x"), "x", "z") == lam("x", "x")
~~~

### Operational semantics

Call by value, with values being abstractions:

~~~text
t1 → t1′  gives  t1 t2 → t1′ t2
t2 → t2′  gives  v1 t2 → v1 t2′
(λx. t12) v2 → [x ↦ v2] t12
~~~

The metavariable choices encode the order: the function is evaluated first (first rule), the argument only once the function is a value (second rule, `v1`), and beta only when the argument is a value.

~~~python
def is_value(t):
    return isinstance(t, tuple) and t[0] == "lam"

def step(t):
    if isinstance(t, tuple) and t[0] == "app":
        _, f, a = t
        if not is_value(f):
            s = step(f)
            return None if s is None else app(s, a)
        if not is_value(a):
            s = step(a)
            return None if s is None else app(f, s)
        return subst(f[2], f[1], a)
    return None

ident = lam("x", "x")
once = step(app(ident, app(ident, lam("z", app(ident, "z")))))
assert step(once) == lam("z", app(ident, "z"))
omega = app(lam("x", app("x", "x")), lam("x", app("x", "x")))
assert step(omega) == omega
~~~

## 5.4 Notes

Church invented the calculus in the 1930s; Landin showed in the 1960s that a programming language can be understood as this core plus **derived forms**. That method, core plus sugar, is how Chapter 11 adds features.

### Experiments to run with your AI

1. *"Evaluate `(λx. λy. x) z omega` under call by value and call by name."* **Predict first** which terminates.
2. *"Remove the renaming branch from `subst` and find the smallest program whose result changes."* Predict its shape before asking.
3. *"Implement Church-numeral subtraction and equality, then count beta steps for `equal c20 c20`."* Predict whether the count grows linearly or quadratically.
4. *"Replace `fix` with the Y combinator (without the inner lambda) in Python."* Predict the exact exception.

## Exam practice and answers

1. Which variables are free in `(λx. x y) (λy. x y)`?
2. Compute `[y ↦ x](λx. y x)` correctly.
3. Why does `if` need thunks when booleans are Church-encoded in a call-by-value language?
4. What does `plus c1 c1` evaluate to under call by value: the term `c2`?

**Answers:** 1. In the left part, y; in the right part, x. So both x and y occur free. 2. Rename the binder: `λx′. x x′`. 3. Both alternatives are arguments, so both are evaluated before the boolean chooses; wrap each in a lambda and apply the chosen one. 4. It reduces to a lambda abstraction that behaves like c2 but still contains unreduced applications in its body, since evaluation does not go under lambdas.

**Questions to ask when reviewing AI-written code that transforms programs:** Can a binder capture a variable of the inserted term? Does it stop at shadowing binders? Does it change *when* something is evaluated, for example by turning an argument into an inlined expression?
