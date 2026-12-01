# 12. Supplement: modern type systems in practice

This chapter is independent supplementary material, not a claim about removed editions.

## 1. Ownership and borrowing

Rust constrains access to memory through ownership, lifetimes and borrowing. Shared references may coexist; an ordinary mutable borrow must be exclusive for its active lifetime, subject to the language's detailed rules.

~~~rust
fn append(xs: &mut Vec<i32>) { xs.push(42); }
fn main() {
    let mut xs = vec![1];
    append(&mut xs);
    assert_eq!(xs, vec![1,42]);
}
~~~

**Why:** Type safety alone does not establish absence of dangling pointers or data races in a language with unrestricted raw memory access. **When:** Use ownership for systems software where resources and aliasing matter. It builds on ideas from linear/affine types and region systems; it did not replace the earlier theory.

## 2. Indexed data and dependent types

A type indexed by a natural number can express a vector's length. A fully dependent language permits types to depend on values, making properties part of the interface.

~~~rust
fn zip<const N: usize>(a: [i32; N], b: [i32; N]) -> [(i32,i32); N] {
    std::array::from_fn(|i| (a[i],b[i]))
}
~~~

Rust const generics are a restricted practical example of value-indexed types, not full dependent type theory.

**Why:** Ordinary list types do not distinguish lengths. **When:** Use indexed types for shape, protocol states or resource bounds when these invariants justify the annotation burden.

## 3. Gradual typing and runtime boundaries

~~~python
def double(x: int) -> int:
    return x * 2

assert double(3) == 6
assert double("a") == "aa"  # Python does not enforce annotations at runtime
~~~

Gradual type systems permit checked and less-checked code to interact; designs differ in their runtime guarantees. Python annotations provide optional static analysis but are not by themselves runtime contract enforcement.

**Why:** Migrating large dynamic codebases at once can be impractical. **When:** Use gradual checking to introduce contracts incrementally; validate untrusted external input explicitly.

## 4. Mechanized semantics

Proof assistants can encode syntax, reduction, typing and machine-checked proofs. Proof checking reduces reliance on manually inspected derivations, but correctness still depends on the modeled semantics and assumptions.

**Why:** Feature interactions can hide subtle counterexamples. **When:** Mechanize critical soundness theorems, compiler transformations and hardware/software contracts.

## Exam practice

Compare ownership, ordinary parametric types, and dependent types: which property is each designed to express? **Answer:** Ownership restricts resource access and aliasing; parametricity abstracts over types; dependent types express value-indexed invariants.

## Publication history and replacement status

The MIT Press listing dates TAPL to 2002; no revised edition removing these topics was verified. The 2005 companion is a separate volume. Removal edition: not applicable. Removal reason: not applicable. Replacement technology: none established; these are complementary developments.

Further reading:
- [Rust Book: ownership](https://doc.rust-lang.org/book/ch04-00-understanding-ownership.html)
- [Software Foundations](https://softwarefoundations.cis.upenn.edu/)
- [Typing specification](https://typing.python.org/en/latest/spec/index.html)
- [MIT Press companion volume](https://mitpress.mit.edu/9780262552677/advanced-topics-in-types-and-programming-languages/)
