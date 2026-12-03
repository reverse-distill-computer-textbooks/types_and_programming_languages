# Book 5. Computing with untyped lambda terms

**Reading companion:** Pierce, chapter 5. For implementation, see [chapter 6](06-nameless.md) and [chapter 7](07-interpreter.md).

## Three constructors, two notions of scope

The syntax has variables x, abstractions λx.e, and applications e₁ e₂. Application associates left: f x y means (f x) y. A lambda body extends as far right as the surrounding syntax permits. In λx.(x y), x is bound and y is free. A term with no free variables is closed. Lambda calculus has no assignments: repeated names can shadow previous bindings, but a binding does not mutate an earlier argument.

Alpha equivalence changes the names of bound variables, not what they refer to: λx.x and λz.z are the same computation up to renaming, whereas λx.y and λy.y are not alpha equivalent. Beta contraction turns (λx.e) a into e[x := a], with care not to place a free occurrence of a variable underneath a binder of that name.

## Programs from functions alone

A Church encoding represents data by its eliminator: how it chooses or applies its arguments. A Boolean chooses one of two alternatives. A pair presents two values to a consumer. A natural number applies an operation a prescribed number of times.

~~~text
TRUE  = λleft. λright. left
FALSE = λleft. λright. right
AND   = λp. λq. p q FALSE
PAIR  = λa. λb. λuse. use a b
FIRST = λpair. pair TRUE
TWO   = λstep. λstart. step (step start)
~~~

For example, FIRST (PAIR a b) reduces to (PAIR a b) TRUE, then TRUE a b, then a. Under strict evaluation, supplying expressions as alternatives is not enough to implement a lazy conditional: both arguments may have been evaluated before the chooser runs. Pass thunks, which are functions accepting a dummy value, to delay alternatives; then call only the thunk selected by the Boolean.

~~~python
TRUE = lambda a: lambda b: a
FALSE = lambda a: lambda b: b
TWO = lambda step: lambda start: step(step(start))
result = TRUE(lambda _: 9)(lambda _: 1 / 0)(None)
assert result == 9
assert FALSE("left")("right") == "right"
assert TWO(lambda x: x + 3)(10) == 16
~~~

**Why:** Encodings isolate the minimum features required to represent data or control flow. **When:** Use them to reason about a tiny core or investigate a desugaring. Direct records and branches are generally clearer and often cheaper in production.

## Formalizing substitution and evaluation

Free variables satisfy FV(x)={x}, FV(e₁ e₂)=FV(e₁)∪FV(e₂), and FV(λx.e)=FV(e)−{x}. Substitution recurses on applications. At a lambda, stop if its parameter is the target variable, since the inner binding shadows the substituted one. Otherwise descend, first renaming a binder if it would capture a free name of the argument. For (λx.λy.x) y, rename the inner y to z before beta contraction; the result λz.y is still open. Apply the rules to an AST or use nameless indices to avoid explicit renaming.

Full beta reduction allows contraction anywhere, including inside lambda bodies. Weak call by name does not enter lambda bodies and substitutes its argument without evaluating it first. Weak call by value reduces a function and its argument to values before contracting; it also does not enter lambda bodies. With Ω = (λx.x x)(λx.x x), call by name evaluates (λw.λk.k) Ω to λk.k immediately; call by value keeps stepping Ω. Unrestricted beta reduction also has a normalizing route for this example, but another choice of steps can loop.

A fixed-point combinator describes recursion without a built-in recursive function binding. The familiar self-application construction that works under a non-strict strategy can unfold too eagerly in call by value. A strict implementation needs an extra lambda to delay recursive invocation. The strategy is therefore part of the contract, not an implementation detail.

## Exam practice

1. Mark the free variables in (λx.x y)(λy.y z).
2. Contract (λx.λz.x z) z without capture.
3. Explain why a lambda can be a weak-CBV value without being a full beta normal form.

**Answers:** 1. y and z. 2. Rename the inner z to fresh w, then obtain λw.z w. 3. Weak CBV treats an abstraction as a value and does not inspect its body. Full beta reduction may contract a redex there.
