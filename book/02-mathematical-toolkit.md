# Book 2. Mathematical tools for language proofs

**Reading companion:** Pierce, chapter 2. See also the [topic guide on judgments and induction](../chapters/01-foundations.md).

## Sets, relations, and functions

A set records membership, not order or duplicate occurrences. A binary relation R from A to B is a subset of A × B. An evaluation relation can contain a pair (e, e′) exactly when one step is legal; it need not be total or deterministic. A relation is the graph of a partial function if each input has at most one output. It describes a total function on A if each input in A has exactly one output. An evaluator with a deterministic one-step relation still may not take a step from a value.

On one set, a relation is reflexive if aRa for every a, symmetric if aRb implies bRa, and transitive if aRb and bRc imply aRc. Equality is an equivalence relation because it has all three. A one-step computation relation usually lacks these properties. Its reflexive-transitive closure, written →*, represents zero or more steps; it is not generally symmetric.

## Orders and direction

A partial order is reflexive, transitive, and antisymmetric: if a ≤ b and b ≤ a, then a = b. It need not compare every pair. Sets ordered by inclusion form a partial order: {left} and {right} are incomparable. A *preorder* needs only reflexivity and transitivity; two different representations can be mutually related. A strict order is irreflexive and transitive. For proof purposes, a well-founded direction is one that cannot descend forever; the strict order on natural numbers works, but the same integer order admits 0 > −1 > −2 > ⋯.

**Why:** Getting the direction wrong can make an induction circular, even if all its inequalities are true. **When:** Specify what gets smaller, and on which domain, whenever a proof or implementation repeatedly recurses.

## Sequences and contexts

A finite sequence records positions and repetition, unlike a set. Writing Γ, x:T for environment extension is meaningful once a lookup convention is chosen: a newer binding can shadow an older binding. For example, scanning [(x, Bool), (x, Nat)] from the front makes x resolve to Bool. Keeping only a set of pairs would lose that distinction. A computation trace is also a sequence, with each adjacent pair justified by the step relation.

## Three induction patterns

Ordinary induction proves the base n=0 and derives P(n+1) from P(n). Strong induction can use P(m) for every smaller m. Structural induction on terms gives a hypothesis for each immediate subtree. If the theorem is about a judgment, induction on its derivation gives one hypothesis per premise derivation, not per child of the expression. A rule such as subsumption may derive a new typing for the *same* expression, so derivation height decreases even when the term does not shrink.

~~~python
def nodes(term):
    if isinstance(term, str):
        return 1
    left, right = term
    return 1 + nodes(left) + nodes(right)

assert nodes(("x", ("y", "z"))) == 5
~~~

A proof that nodes always returns an odd number counts a leaf as 1. For a branching node, the sum of two odd subtree counts plus 1 is odd. This uses both independent induction hypotheses.

## Exam practice

1. A relation has edges a→b and a→c, with b≠c. Is it a partial function? Is its closure reflexive?
2. Can two different elements of a preorder be related in both directions?
3. A typing rule preserves the term while changing its type. Which induction avoids a circular step?

**Answers:** 1. No; the input has two outputs. Yes, zero steps are in the reflexive-transitive closure. 2. Yes; antisymmetry is not required. 3. Induction on the typing derivation, whose premise is shorter.
