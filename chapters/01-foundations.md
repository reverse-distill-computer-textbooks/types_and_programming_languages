# 1. What types guarantee

## 1. From runtime failures to static obligations

A type describes a class of permissible operations on a value. A static checker rejects programs before execution when it cannot justify an operation. For example, integer addition requires numeric operands; applying a function requires an argument in its domain. Dynamic checking instead performs such checks during execution. Neither approach automatically guarantees business correctness.

**Why:** Testing samples executions; a sound type checker establishes a property for every execution in its modeled semantics. **When:** Use static types to enforce stable interface contracts, and runtime validation for facts that depend on external inputs.

~~~rust
fn double(n: i32) -> i32 { n * 2 }
fn main() {
    assert_eq!(double(21), 42);
    // double("21"); // rejected: wrong argument type
}
~~~

The multiplication can still overflow, depending on compilation settings. Type safety does not mean absence of all errors.

## 2. Syntax, semantics and judgments

An abstract syntax tree (AST) represents structure independently of formatting. A judgment such as Γ ⊢ e : T says that expression e has type T under an environment Γ that maps names to types. A rule has premises above a line and a conclusion below it. Derivations are trees, not executions.

~~~text
Γ ⊢ a : Int       Γ ⊢ b : Int
--------------------------------
        Γ ⊢ a + b : Int
~~~

**Why:** Precise rules let compiler authors and theorem provers agree about a language. **When:** Define syntax and judgments before implementing a checker, especially if features interact.

## 3. Proof by induction

For expression trees, structural induction establishes a property for leaves, then establishes it for composite expressions assuming it holds for children. For typing derivations, induct on the last inference rule. These induction hypotheses differ: a typing derivation can contain rules with the same expression but different types.

~~~python
def size(e):
    if isinstance(e, int):
        return 1
    _, left, right = e
    return 1 + size(left) + size(right)

assert size(("+", 1, ("+", 2, 3))) == 5
~~~

**Why:** Recursive language definitions require reasoning about arbitrarily large programs. **When:** Use induction for substitution, preservation, weakening and termination properties.

## Exam practice

1. Why does a successful type check not prove that a sort returns its input elements in order?
2. Draw the derivation for (1 + 2) + 3.
3. Distinguish static checking from dynamic dispatch.

**Answers:** 1. Ordinary numeric/list types do not express ordering or permutation. 2. Three integer axioms and two applications of the addition rule. 3. Checking establishes allowed operations; dispatch selects an implementation at runtime.
