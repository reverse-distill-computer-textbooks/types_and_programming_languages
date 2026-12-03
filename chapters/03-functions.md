# 3. Lambda calculus, binding and substitution

## 1. Functions as values

The lambda calculus has variables x, abstractions λx.e and applications e₁ e₂. Application associates left; abstractions extend as far right as possible. Beta reduction replaces a parameter's free occurrences in its body with an argument.

~~~text
(λx. x) y → y
(λf. λx. f (f x)) (λz. z) → λx. (λz. z) ((λz. z) x)
~~~

**Why:** A tiny language captures higher-order computation independently of hardware or surface syntax. **When:** Use it as an intermediate model for functional languages, closures and compiler transformations.

## 2. Scope and capture avoidance

In λx.(x y), x is bound and y is free. Renaming a bound variable consistently to a fresh name is alpha equivalence. Substituting y for x in λy.x must first rename the binder, giving λz.y, not λy.y. The wrong result changes which environment supplies the value.

**Why:** Naive string replacement changes meaning. **When:** Use capture-avoiding substitution in proofs, macros and interpreters; alternatively use unique identifiers or nameless indices.

~~~python
def free(e):
    tag, *args = e
    if tag == "var":
        return {args[0]}
    if tag == "lam":
        name, body = args
        return free(body) - {name}
    if tag == "app":
        a, b = args
        return free(a) | free(b)
    raise ValueError(tag)

assert free(("lam", "x", ("app", ("var", "x"), ("var", "y")))) == {"y"}
~~~

## 3. Closures versus substitution

An evaluator can represent a function as code paired with its defining environment. When applying it, extend that environment with the parameter binding; do not use the caller's environment.

~~~python
def make_adder(n):
    return lambda x: n + x

add3 = make_adder(3)
n = 100
assert add3(4) == 7
~~~

**Why:** Closures avoid repeatedly copying syntax and preserve lexical scope. **When:** Implement higher-order functions using environments; use substitution for mathematical reasoning.

## 4. Divergence

The term (λx.x x)(λx.x x) reduces to itself. The untyped calculus allows this; simple types prohibit this particular self-application. General recursion reintroduces divergence in many typed languages.

**Why:** Expressiveness and termination guarantees compete. **When:** Restrict recursion in proof languages where normalization matters.

For a worked treatment of nameless substitution and a runnable evaluator, see [book chapter 6](../book/06-nameless.md) and [book chapter 7](../book/07-interpreter.md).

## Exam practice

Find free variables of λx.(x (λy.z)), and reduce (λx.λy.x) y without capture. **Answers:** {z}; λfresh.y.
