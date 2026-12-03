# Book 3. Evaluating Booleans and natural numbers

**Reading companion:** Pierce, chapter 3. Continue with [the executable evaluator](04-arithmetic-interpreter.md).

## Why start with a tiny language?

Use a language with Booleans, natural numbers, and no variables. It is large enough to distinguish legal values, legitimate steps, and errors, but small enough that every evaluation rule can be inspected. No checker is assumed: the parser can accept syntactically legal expressions such as succ true even though they do not compute a number. The later type system will explain how to reject such terms before evaluation.

## Syntax and values

The grammar describes trees; a constructor name and its operands are enough to reconstruct the tree. Parentheses in these notes group terms and are not themselves constructors.

~~~text
term ::= true | false | zero
       | succ term | pred term | iszero term
       | if term then term else term

numeric value ::= zero | succ numeric value
value         ::= true | false | numeric value
~~~

All values are terms, but not all terms are values. In particular, succ(pred zero) is a term, not a numeric value; its child still needs evaluating. A term such as succ true is not a value either. The grammar deliberately permits such an application even though the definition of numeric values excludes it.

## Induction over syntax

To prove that a function on terms is defined for all terms, handle true, false, and zero as base cases; show that each unary constructor preserves the property assuming it for the operand; and use three hypotheses for if, one for each subtree. For a concrete property, let size count all nodes and let height count nodes on the longest root-to-leaf path. Both are 1 on a leaf. At a conditional, height is 1 plus the largest child height, whereas size is 1 plus the sum of all three child sizes. The hypotheses make height ≤ size immediate in that case.

## Ways to describe execution

Small-step semantics describes one change and exposes intermediate states. Big-step semantics relates a term directly to its final value, when such a derivation exists. Source-to-source evaluation rules are particularly convenient for reasoning about single-step properties and tests; a big-step implementation tends to read like a recursive interpreter. A missing big-step result need not say whether a computation diverges or gets stuck.

**Why:** Rule-based semantics makes error boundaries explicit instead of inheriting accidental coercions from the implementation language. **When:** Use small-step rules when you need traces, stuck states, or proofs of per-step invariants. Use big-step rules for a compact description of completed evaluations.

## Stepping the right part of a term

A conditional evaluates its condition first and selects a branch only when the condition is true or false. The unselected branch is not evaluated. For succ, pred, and iszero, reduce a reducible operand first. Then pred zero steps to zero, pred(succ nv) steps to nv when nv is a numeric value, iszero zero steps to true, and iszero(succ nv) steps to false. Once its numeric argument is a value, succ is already a value. A wrong-kind value does not trigger a rule.

~~~text
if iszero(pred(succ zero)) then succ zero else pred false
→ if iszero zero then succ zero else pred false
→ if true then succ zero else pred false
→ succ zero
~~~

Any term with no next step is a normal form here. A normal form that is not a value is *stuck*. The whole term pred(succ true) is stuck because succ true cannot step and is not a numeric value. To prove determinism, argue by cases on the outer constructor: a computation rule and an operand-stepping rule cannot both match, because values cannot step.

## Exam practice

1. Classify succ(succ zero), pred false, and iszero(pred zero) as values, stuck, or able to step.
2. Does the trace above justify assigning a type to the else branch?
3. Why require nv to be a numeric value in the predecessor rule?

**Answers:** 1. Value, stuck, and able to step, respectively. 2. No. Evaluation skips that branch; checking normally inspects both branches. 3. It prevents a malformed or unevaluated operand from being returned as if a numeric predecessor had been computed.
