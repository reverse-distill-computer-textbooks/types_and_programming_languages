# 5. Algebraic data, products, sums and pattern matching

## 1. Product and record types

A product A×B stores both an A and a B. A record gives fields names, making interfaces more readable. Projection extracts one component.

~~~rust
struct Point { x: i32, y: i32 }
fn squared_norm(p: Point) -> i64 {
    let x = i64::from(p.x);
    let y = i64::from(p.y);
    x*x + y*y // illustrative; extreme values can overflow i64
}
~~~

**Why:** Related values should travel together rather than as unrelated arguments. **When:** Use products for simultaneous facts, records for meaningful labels.

## 2. Sum types and exhaustive elimination

A sum A+B represents either an A or a B, with a distinguishing tag. Pattern matching selects a branch and introduces the appropriate payload type.

~~~rust
enum Reading {
    Celsius(i32),
    Unavailable,
}
fn describe(r: Reading) -> String {
    match r {
        Reading::Celsius(n) => format!("{n} C"),
        Reading::Unavailable => "no reading".into(),
    }
}
~~~

**Why:** A sentinel such as -999 can collide with data; a tagged alternative separates cases. **When:** Model optional values, success/failure, protocol commands and AST nodes.

## 3. Unit, empty types and elimination

Unit has one inhabitant; it describes a successful computation with no useful result. An empty type has no inhabitants in a total calculus; from a value of it one can derive any result because such a value cannot occur.

~~~rust
fn impossible(x: std::convert::Infallible) -> i32 {
    match x {}
}
~~~

**Why:** Distinguishing no information from impossibility improves API contracts. **When:** Use unit for effectful operations and empty types for impossible branches.

## 4. Desugaring

A language may translate convenient syntax into a smaller core. A nonrecursive let can be represented as a function application in a pure call-by-value calculus. A polymorphic let is not simply a monomorphic lambda application in Hindley–Milner typing.

**Why:** A small core simplifies implementation and proofs. **When:** Use desugaring if it preserves evaluation order, binding and typing.

## Exam practice

How many inhabitants do Bool×Bool and Bool+Bool have? Why is Option<Bool> different from Bool? **Answers:** Four each, but different structure; Option<Bool> has three alternatives including absence.
