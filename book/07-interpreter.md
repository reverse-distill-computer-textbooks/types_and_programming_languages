# Book 7. Implementing a nameless lambda evaluator

**Prerequisite:** [Indices, shifting and substitution](06-nameless.md). This independent implementation uses Python 3.10+ with immutable constructors and structural pattern matching in place of ML variants.

## Represent terms and scope

The [runnable module](../examples/nameless.py) has three constructors: Var(index), Lam(body), and App(function, argument). The evaluator starts with a syntax tree, so the parser and pretty-printer are separate exercises. A source parser can resolve an identifier by finding its first occurrence in the binder stack; reject names not in scope rather than silently assigning an index. A pretty-printer can choose fresh display names without altering the tree.

**Why:** Separating representation from evaluation makes capture bugs testable without involving the parser. **When:** Start with constructor-based tests before introducing surface syntax or lexical closures.

## Choose exactly one next step

A lambda is a value even if its body contains a redex. For an application, step its function first. Once the function is a lambda, step the argument until it is a value, then contract the redex with beta. Do not step under a lambda. If an open variable blocks evaluation, the term is stuck, not a value. The module separates one step from the fuel-limited driver so callers can inspect both.

~~~python
from examples.nameless import App, Lam, Var, evaluate, step

identity = Lam(Var(0))
constant = Lam(Lam(Var(1)))
second = Lam(Lam(Var(0)))
program = App(App(constant, identity), second)

assert step(program) == App(Lam(identity), second)
assert evaluate(program, fuel=2) == identity
~~~

**Why:** Changing the order can change termination even with no side effects. **When:** Use this evaluator when the task calls for weak call by value; leave a full normalizer or call-by-name implementation separate.

## Run and extend the executable checks

From the repository root:

~~~sh
python examples/nameless.py
python -m unittest discover -s tests -v
~~~

The [regression suite](../tests/test_nameless.py) covers capture avoidance, slot removal, function-before-argument evaluation, no reduction under lambdas, stuck terms, and terms that reach the fuel limit. The fuel limit is a testing guard, not a termination oracle. A substitution-based evaluator may copy an argument at multiple occurrences of a parameter. For execution rather than metatheory, an environment-based evaluator can instead capture a lexical environment and represent the argument once. A useful next exercise is to add a named AST and test that differently named but alpha-equivalent inputs encode identically.

## Exam practice

1. Why doesn't the evaluator simplify a redex buried in the body of an unapplied function?
2. What does weak call by value do with (λx.λy.y) Ω, where Ω repeats itself in one step?
3. Give a test that detects a naive beta operation that forgets to remove the original binder.

**Answers:** 1. A lambda is already a value under these rules. 2. It keeps stepping Ω before beta; call by name would discard it. 3. In context [z], reduce (λx.z) (λu.u): expect Var(0), not Var(1).
