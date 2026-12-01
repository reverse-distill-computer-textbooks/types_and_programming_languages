# 10. Universal types and abstraction boundaries

## 1. Explicit type abstraction

System F adds abstraction Λα.e and type application e[T]. A universal type ∀α.T describes a value usable at every permitted type α. For example, Λα.λx:α.x has type ∀α.α→α.

~~~text
(ΛA. λx:A. x)[Bool] true
→ (λx:Bool. x) true
→ true
~~~

**Why:** Simple types force one chosen domain per binding. **When:** Use explicit polymorphism when type-level parameters must be first-class or higher-rank; do not assume complete inference remains decidable.

~~~rust
fn identity<T>(x: T) -> T { x }
fn main() {
    assert_eq!(identity(3), 3);
    assert!(identity(true));
}
~~~

Rust generics provide a practical analogy, not an exact implementation of unrestricted System F.

## 2. Parametricity

In a pure, total, parametric calculus, a closed function of type ∀A.A→A must behave as identity: it cannot manufacture or inspect arbitrary A values. With divergence, exceptions, reflection or unsafe operations, additional behaviors may become possible.

**Why:** Types can constrain behavior beyond mere representation. **When:** Reason about generic libraries under explicitly stated semantic assumptions.

## 3. Existential abstraction

An existential ∃A.T expresses that some hidden type A exists with an exposed interface T. A package supplies a witness type and implementation; a client opens it without assuming the hidden representation.

~~~rust
trait Counter {
    fn increment(&mut self);
    fn get(&self) -> u64;
}
struct Hidden(u64);
impl Counter for Hidden {
    fn increment(&mut self) { self.0 += 1; }
    fn get(&self) -> u64 { self.0 }
}
fn counter() -> Box<dyn Counter> {
    Box::new(Hidden(0))
}
fn main() {
    let mut c = counter();
    c.increment();
    assert_eq!(c.get(), 1);
}
~~~

Trait objects illustrate representation hiding and dynamic dispatch; existential calculi provide a formal model of the underlying abstraction idea.

**Why:** Clients should depend on interface operations, not representation. **When:** Use modules, opaque types or trait objects when implementations must be replaceable.

## Exam practice

Contrast ∀A.A→A with ∃A.A. Who chooses the type in each? **Answer:** The universal client chooses an instance; an existential producer chooses a witness and hides it.
