# 8. Recursive types and recursive programs

## 1. Recursive data

A list can be described as μX.(Unit + (Int×X)). The binder X names the whole recursive structure. Unfolding replaces X with the recursive type itself. An iso-recursive calculus uses explicit fold/unfold operations; an equi-recursive calculus identifies a type with its unfolding.

~~~rust
enum List {
    Nil,
    Cons(i32, Box<List>),
}
fn len(xs: &List) -> usize {
    match xs {
        List::Nil => 0,
        List::Cons(_, rest) => 1 + len(rest),
    }
}
fn main() {
    let xs = List::Cons(5, Box::new(List::Nil));
    assert_eq!(len(&xs), 1);
}
~~~

**Why:** Fixed-size tuples cannot represent arbitrary-length lists. **When:** Use recursive data for trees, syntax, lists and graph representations. Box supplies indirection to give the Rust enum a finite representation.

## 2. Recursive type comparison

Unfolding forever is not an algorithm. For suitable regular recursive types, compare pairs of constructors and track already visited pairs; a coinductive argument can justify accepting consistent cycles. The exact algorithm depends on the chosen equality/subtyping rules and contractiveness restrictions.

**Why:** Infinite expansions can have finite cyclic representations. **When:** Use memoized comparisons for recursive type graphs rather than building infinite trees.

## 3. Recursion and termination

Recursive functions may be given a type without a termination proof. A fixed-point operator with type (T→T)→T permits general recursion in a calculus designed for it. A total language instead checks structural descent or another well-founded measure.

~~~python
def fact(n):
    if n < 0:
        raise ValueError("natural numbers only")
    return 1 if n == 0 else n * fact(n-1)

assert fact(5) == 120
~~~

**Why:** General recursion increases expressiveness but loses guaranteed normalization. **When:** Use unrestricted recursion in ordinary programming and verified descent in proof-producing code.

## Exam practice

Why does a recursive type not automatically imply a diverging program? **Answer:** A recursive data type describes possible values; termination depends on how computations use those values.
