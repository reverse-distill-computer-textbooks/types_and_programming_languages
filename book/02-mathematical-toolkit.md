# Book 2. Mathematical tools for language proofs

Claims about a language are claims about infinitely many programs: "no well-typed program gets stuck". Testing cannot settle them; a few mathematical tools can. This chapter collects them. After it you should be able to read a definition by inference rules, say what a relation's closure is, and pick the right induction for a proof.

## 2.1 Sets, relations and functions

A **set** is a collection without order or repetition. The product S × T is the set of pairs (s, t). An n-place **relation** on sets is a subset of their product: "term t has type T" is a two-place relation between terms and types, and "t steps to t′" is a two-place relation on terms.

For a binary relation R from S to T:

- the **domain** is the set of s related to something;
- R is a **partial function** if each s relates to at most one t;
- it is a **total function** if each s relates to exactly one.

These words carry real content later. "Evaluation is deterministic" means the step relation is a partial function. "Every term has at most one type" means the typing relation is. A checker can be written as an ordinary function exactly when the relation it implements is one.

A **predicate** P on S is a subset of S. P is **preserved by** R if whenever s R s′ and P(s), also P(s′). Type preservation (Chapter 8) is that sentence with P = "has type T" and R = stepping.

## 2.2 Ordered sets

A relation R on a set S is

| property | meaning | example |
|---|---|---|
| reflexive | s R s | "is a subtype of" |
| symmetric | s R t implies t R s | type equality |
| transitive | s R t and t R u imply s R u | reachability |
| antisymmetric | s R t and t R s imply s = t | ≤ on integers |

A **preorder** is reflexive and transitive. Add antisymmetry and it is a **partial order**; add symmetry instead and it is an **equivalence relation**. Subtyping (Chapter 15) is a preorder but often not a partial order: two record types with the same fields in different order are each subtypes of the other without being written identically.

The **reflexive closure** of R adds (s, s) for every s. The **transitive closure** adds (s, u) whenever a chain leads from s to u. Both are the *smallest* relation containing R with the property. Multi-step evaluation →* is the reflexive, transitive closure of one-step evaluation →.

~~~python
def reflexive_transitive_closure(elements, pairs):
    closure = set(pairs) | {(x, x) for x in elements}
    while True:
        new = {(a, d) for a, b in closure for c, d in closure if b == c} - closure
        if not new:
            return closure
        closure |= new

steps = {(3, 2), (2, 1)}
many = reflexive_transitive_closure({1, 2, 3}, steps)
assert (3, 1) in many and (1, 1) in many and (1, 3) not in many
~~~

A **join** of s and t is a least element above both; a **meet** is a greatest element below both. They reappear when a checker must give one type to the two branches of a conditional (Chapter 16).

A preorder is **well founded** if it has no infinite descending chain. The natural numbers under < are well founded; the integers are not. Well-foundedness is how termination is proved: find a measure into a well-founded order that every step decreases.

## 2.3 Sequences

A sequence is a finite list, written a₁, a₂, …, aₙ, with length, concatenation and the empty sequence. Typing contexts are sequences of bindings, and later rules use an overbar or ellipsis to mean "one of these for each element". A permutation of a sequence contains the same elements in another order; a proof that a context's order does not matter is a proof that typing is preserved under permutation.

## 2.4 Induction

### On natural numbers

To prove P(n) for all n: prove P(0), and prove that P(i) implies P(i+1) (**ordinary** induction); or prove P(n) assuming P(i) for every i < n (**complete** induction). They are equally powerful; complete induction is convenient when a case depends on something more than one step smaller.

### On pairs

**Lexicographic** order compares first components, then second components if the first are equal. It is well founded, so you may use induction on a pair: the hypothesis is available for any pair with a smaller first component (whatever the second), or the same first and a smaller second. Proofs that substitution terminates, and subtyping algorithms, use this.

~~~python
def ackermann(m, n):
    if m == 0:
        return n + 1
    if n == 0:
        return ackermann(m - 1, 1)
    return ackermann(m - 1, ackermann(m, n - 1))

# Every recursive call is lexicographically smaller in (m, n), so it terminates,
# even though the second argument can grow enormously.
assert ackermann(2, 3) == 9
~~~

### On structures and derivations

Most proofs in this book induct on syntax trees or on derivations, not on numbers. Both are the same idea: assume the property for the immediate parts, prove it for the whole. An inductive definition given by **inference rules** reads "if the judgments above the line hold, the one below holds":

~~~text
              n even
 -------    ------------
  0 even     n + 2 even
~~~

The set "even" is the *smallest* one closed under these rules, which is why nothing else is in it and why induction over derivations is valid: every member got there through a finite tree of rules. Chapter 21 shows what changes when you take the *largest* closed set instead (coinduction).

## 2.5 Background reading

Nothing later needs more than this. The habit worth forming now: when a definition appears, ask what its members are built from, because that is what a proof about it inducts on.

### Experiments to run with your AI

1. *"Here is a relation as a list of pairs. Compute its transitive closure and tell me whether it is well founded."* Predict the answer for a relation containing a cycle, and why.
2. *"Write a recursive function whose termination needs a lexicographic measure. Add an assertion that checks the measure decreases on every call."* Predict which argument can increase.
3. *"Give me a proof by induction that contains a subtle gap, then reveal it."* Look for an induction hypothesis applied to something that is not actually smaller.

## Exam practice and answers

1. Is "is an ancestor of" reflexive, transitive, antisymmetric? Is its reflexive closure a partial order?
2. The one-step relation is deterministic. Is its reflexive-transitive closure a partial function?
3. Why does proving P(t) for all terms by structural induction need no separate base case in the statement of the principle?
4. A rewrite rule replaces `x * (y + z)` by `x*y + x*z`. Why is "the expression gets smaller" the wrong termination measure?

**Answers:** 1. Transitive and antisymmetric (no one is their own ancestor's descendant), not reflexive; the reflexive closure is a partial order. 2. No: from s you can reach s itself and every later state, so many right-hand sides. The relation "reaches a normal form" is a partial function. 3. Terms with no subterms have a vacuous induction hypothesis, so their case is simply proved outright: the base cases are inside the principle. 4. The rule copies x, so size can grow. A measure must be chosen that decreases anyway, for instance a weighting in which a product of a sum counts for more than the two products.

**Questions to ask when reviewing AI-written proofs or recursive code:** What exactly gets smaller on each recursive call? Is that order well founded? Was the property assumed for something that is not a part of the current case?
