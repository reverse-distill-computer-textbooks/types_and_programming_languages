# Book 12. Normalization for simple types

**Prerequisite:** [Simply typed functions and safety](../chapters/04-simple-types.md). Compare [what changes with general recursion](../chapters/08-recursion.md).

## Safety does not imply termination

Work in a pure simply typed lambda calculus with Booleans and conditionals. Evaluation is weak call by value: it does not enter lambdas and it evaluates only the chosen branch. There is no fixed-point operator, recursion or mutable state. Progress says a closed well-typed term is a value or can step; preservation says the types survive steps. These theorems by themselves allow a program to step forever. Here we prove that closed well-typed terms actually reach a value under the specified evaluator. This is not a proof about reducing under lambdas or every possible full-β reduction sequence.

**Why:** An application can grow when substitution duplicates its argument, so a proof that every step makes the syntax smaller fails. **When:** Use a normalization argument for a total core, a proof language or a compile-time evaluator, and check the feature restrictions before reusing it.

## Define what a terminating function must do

Define two predicates by recursion on types:

- A good Bool value is true or false.
- A closed typed value of type A → B is good when its application to any good value of type A is a good term at B.
- A closed typed term is good at T when it evaluates in finitely many steps to a good value at T.

The function clause uses only the predicates at the smaller types A and B, so the definition is well-founded. Simply saying that a lambda evaluates to a value would not tell us whether invoking it terminates. The function condition is what makes the argument compositional.

## Prove the stronger statement for open terms

**Fundamental lemma:** If Γ ⊢ t : T and a substitution ρ replaces every free variable from Γ with a closed good value of the declared type, then the closed term t[ρ] is good at T. Induct on the typing derivation.

- **Variable and Boolean.** The substitution supplies a good value for the variable. Boolean literals already are good values.
- **Lambda.** After substitution, we have a closed lambda. Give it an arbitrary good argument v. Beta reduction opens the body with ρ extended by the parameter binding to v, using capture-avoiding substitution. The induction hypothesis for the body proves that result good. Adding a beta step in front of its finite evaluation leaves the application good.
- **Application.** Each subterm is good by the induction hypothesis. In evaluation order, the function reduces to a good lambda and the argument to a good value. The arrow predicate supplies a finite evaluation of the remaining application.
- **Conditional.** The condition evaluates to a Boolean by the induction hypothesis. The selected branch is good by its own induction hypothesis; the unselected branch does not have to run.

For a closed term choose the empty substitution. This proves termination for the stated language and evaluation strategy, with no assumptions about interpreter fuel.

## Work an example and a boundary case

~~~text
(λf:Bool→Bool. f (f true)) (λb:Bool. if b then false else true)
→ not (not true)               where not denotes the supplied lambda
→* not false
→* true
~~~

If a language adds a typed fixed-point operator with a rule fix f → f (fix f), the term fix (λx:Bool.x) can keep unfolding under call by value. Its Bool type survives those steps; it still never reaches a Boolean. The new typing rule needs a new case in the fundamental lemma, and that case cannot prove the claimed result for this operator.

## What the theorem does and does not buy

A weak evaluator can stop at a lambda whose body still has redexes. For example, λx:Bool.((λy:Bool.y) x) is a CBV value, although full beta reduction can simplify the body. Termination here is about reaching a value for the chosen semantics, not reducing to a unique fully normalized syntax. It also gives no useful fixed step bound: a terminating typed term can still take far longer than a finite test budget. A compiler may need a separate cost analysis even when a termination proof is available.

## Exam practice

1. Why does induction over only *closed* typed terms leave a gap in the lambda case?
2. Why can the application proof resume evaluation once the two subterms have reached values?
3. Which of these claims were proved: termination of CBV, absence of all runtime errors in Rust, termination under arbitrary full beta reduction?

**Answers:** 1. The body can refer to the formal parameter; the stronger lemma handles it by extending a closing substitution. 2. The good-arrow condition applies to the good argument and gives a finite evaluation. 3. Only termination of CBV for the stated pure calculus.
