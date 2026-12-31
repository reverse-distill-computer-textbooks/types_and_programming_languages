# Book 13. References and store typing

Real programs change things. Mutable references look like a small addition: allocate, read, write. But they change what evaluation means, break termination, and force the safety proof to type the memory itself. After this chapter you should be able to predict behavior under aliasing and explain why a store typing is needed.

## 13.1 Introduction

### Basics

~~~text
ref t      allocate a cell holding the value of t; the result has type Ref T
!t         read the cell
t1 := t2   write; the result is unit
~~~

The type system separates the **reference** (`Ref Nat`) from its **contents** (`Nat`), so `!r` is required to read and you cannot add 1 to a reference by accident.

### Side effects and sequencing

Assignment returns `unit`, so it is used with sequencing: `r := succ !r; !r`. Evaluation order is now observable: `f (r := 1; !r) (r := 2; !r)` depends on which argument goes first, so the rules must fix it.

### References and aliasing

`let s = r` copies the reference, not the cell. r and s are **aliases**: a write through one is seen through the other. Aliasing is what makes references useful and what makes reasoning hard: `r := 1; s := 2; !r` is 1 only if r and s are not the same cell.

~~~python
class Ref:
    def __init__(self, value): self.value = value

r = Ref(1)
s = r              # alias
t = Ref(r.value)   # independent copy
s.value = 2
assert r.value == 2 and t.value == 1
~~~

### Shared state

A reference captured by several functions is a communication channel between them, and the basis of objects (Chapter 18):

~~~python
def make_counter():
    cell = Ref(0)
    def inc():
        cell.value += 1
        return cell.value
    def reset():
        cell.value = 0
    return inc, reset

inc, reset = make_counter()
assert (inc(), inc()) == (1, 2)
reset()
assert inc() == 1
~~~

### Garbage collection and dangling references

The language has no `free`. Cells that are no longer reachable are reclaimed automatically. This is a type-safety decision, not a convenience: with explicit deallocation, a program could keep a reference to a cell, free it, and have the allocator reuse the location for a value of **another type**. Reading through the old **dangling reference** would then produce a `Bool` where the types promise a `Nat`. Safe languages either collect garbage or (Rust) use a much richer type system that tracks ownership and lifetimes so that no reference outlives its cell.

## 13.2 Typing

~~~text
Γ ⊢ t : T                Γ ⊢ t : Ref T           Γ ⊢ t1 : Ref T    Γ ⊢ t2 : T
------------------       ----------------        ------------------------------
Γ ⊢ ref t : Ref T        Γ ⊢ !t : T              Γ ⊢ t1 := t2 : Unit
~~~

The written value must have exactly the cell's type: all aliases rely on it.

## 13.3 Evaluation

A term alone no longer says what happens. Evaluation works on a pair, the term and the **store** μ mapping **locations** to values: `t | μ → t′ | μ′`. Locations are new values that only evaluation creates.

~~~text
ref v | μ   →  l | (μ, l ↦ v)          l fresh
!l    | μ   →  μ(l) | μ
l := v | μ  →  unit | [l ↦ v]μ
~~~

~~~python
def step_ref(term, store):
    """Terms: ("ref", v), ("deref", l), ("assign", l, v); locations are ("loc", n)."""
    match term:
        case ("ref", v):
            l = len(store)
            return ("loc", l), [*store, v]
        case ("deref", ("loc", l)):
            return store[l], store
        case ("assign", ("loc", l), v):
            return "unit", [*store[:l], v, *store[l + 1:]]

loc, mu = step_ref(("ref", 5), [])
_, mu = step_ref(("assign", loc, 7), mu)
assert step_ref(("deref", loc), mu) == (7, [7])
~~~

Every other rule must now thread the store through, including ones that never touch it.

## 13.4 Store typings

What type has a location l? The obvious answer, "the type of μ(l)", fails twice: it recomputes types repeatedly, and it loops on cycles (a cell can hold a function that reads the same cell). Instead, keep a **store typing** Σ recording each location's type **at allocation**:

~~~text
Σ(l) = T
------------------
Γ | Σ ⊢ l : Ref T
~~~

A store is well typed with respect to Σ if they have the same locations and each μ(l) has type Σ(l). A cell's type never changes, so Σ only grows.

Cycles also give recursion without `fix`, which is why termination is lost:

~~~python
cell = Ref(lambda n: 0)
cell.value = lambda n: 1 if n == 0 else n * cell.value(n - 1)
assert cell.value(5) == 120
~~~

## 13.5 Safety

- **Preservation:** if `Γ | Σ ⊢ t : T`, the store matches Σ and `t | μ → t′ | μ′`, then **there is** an extension Σ′ of Σ with `Γ | Σ′ ⊢ t′ : T` and μ′ matching Σ′. The existential accounts for allocation.
- It uses a substitution lemma, a lemma that replacing a cell's contents by a value of the same type keeps the store well typed, and weakening of Σ.
- **Progress:** a well-typed closed term with a well-typed store is a value or can step; a value of type `Ref T` is a location present in the store.

## 13.6 Notes

The difficulty that references add to type **inference** (polymorphic references) appears in Chapter 22; their effect on **subtyping** (invariance) in Chapter 15. **When to use mutation:** shared identity, caches, performance. **When not:** if a returned new value will do, you keep local reasoning.

### Experiments to run with your AI

1. *"Show a Python or OCaml bug where two function parameters alias the same object."* **Predict first** the wrong output.
2. *"Write code that frees memory and reads it through a stale pointer in C, compile with AddressSanitizer, then attempt the same in Rust."* Predict the diagnostic each produces.
3. *"Extend the chapter 10 checker with `Ref`, then try to make `!` of a non-reference pass."* Predict which rule you must break.

## Exam practice and answers

1. `let r = ref 1 in let s = r in s := 2; !r`: result?
2. Why can the store typing not simply be computed from the store when needed?
3. Why does preservation say "there exists Σ′"?
4. Why is explicit `free` a type-safety problem and not only a memory-leak question?

**Answers:** 1. 2. 2. Cyclic stores make the computation circular, and repeated recomputation is wasteful; recording at allocation is sound because a cell's type never changes. 3. A step may allocate, adding a location the old Σ lacks. 4. Reuse of the freed location at another type lets an old reference read a value of the wrong type.

**Questions to ask when reviewing AI-written stateful code:** Who else holds a reference to this object? Is it copied or shared when passed or returned (default arguments, nested lists)? Can a closure observe a later mutation? Is evaluation order relied on?
