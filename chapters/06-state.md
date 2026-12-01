# 6. State, references, effects and failure

## 1. Store semantics

A reference is a location, not its current contents. Model evaluation configurations as (e, μ), where μ maps locations to values. Allocation creates a fresh location; reading retrieves its value; assignment changes the store. A separate store typing Σ maps allocated locations to their allowed types.

**Why:** Substitution alone cannot describe shared mutation. **When:** Model stateful languages, heap-based structures and imperative APIs with explicit store semantics.

~~~python
store = {}
def alloc(value):
    loc = len(store)
    store[loc] = value
    return loc

a = alloc(0)
b = a
store[b] = 42
assert store[a] == 42
~~~

Preservation now relates both term and store typings, with possible extension of Σ on allocation.

## 2. Aliasing and invariance

If a writable Ref<Dog> could be treated as Ref<Animal>, a caller could store a Cat; reading the original reference as a Dog would become unsound. A read-only producer can be covariant; a write-only consumer can be contravariant; both together generally require invariance.

**Why:** A mutable cell both produces and consumes its element type. **When:** Inspect read/write capabilities before allowing generic subtyping.

## 3. Exceptions and explicit effects

~~~rust
fn quotient(a: i32, b: i32) -> Result<i32, &'static str> {
    a.checked_div(b).ok_or("zero divisor or overflow")
}
fn main() {
    assert_eq!(quotient(10, 2), Ok(5));
    assert!(quotient(10, 0).is_err());
}
~~~

An exception semantics distinguishes ordinary return from abrupt completion. An effect system can track possible exceptions or state operations in addition to the return type. Rust's Result expresses failure as data instead of implicit exceptional control flow.

**Why:** A return type alone need not communicate failure or mutation. **When:** Use explicit effects or result types where callers must handle failure.

## Exam practice

Explain why allocation may extend store typing but should not change the declared type of existing locations. **Answer:** Existing aliases rely on their old typing; changing a cell's declared type invalidates those obligations.
