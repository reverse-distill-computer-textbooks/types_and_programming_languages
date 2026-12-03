# Book 13. Preserve types while the store changes

## 13.1 Values are not cells

A reference value denotes a location. More than one variable can hold the same location, and writing through any one changes what the others will read. Allocating two equal integers in two fresh locations does not alias; copying one reference does. This Python analogy exercises location identity explicitly:

~~~python
heap = {}

def alloc(value):
    cell = len(heap)
    heap[cell] = value
    return cell

p = alloc(7)
alias = p
q = alloc(7)
heap[alias] = 9
assert heap[p] == 9 and heap[q] == 7
~~~

## 13.2 Type the reference interface

If `t:T`, then `ref t : Ref T`; a dereference `!t` requires `t : Ref T` and yields `T`. Assignment `t := u` checks `t : Ref T` and `u:T`, and in this calculus has type `Unit`. A store typing `Σ` maps a runtime location `ℓ` to its fixed content type; under `Σ(ℓ)=T`, the value `ℓ` has type `Ref T`. Keep the ordinary context `Γ` for variables and `Σ` for locations.

An assignable cell is both a producer and consumer. If a `Ref Cat` were substitutable for `Ref Animal`, an alias typed as `Ref Animal` could store a Dog, and a read through the original alias would return a Dog as a Cat. Separate read-only and write-only capabilities may support different variance rules.

## 13.3 Evaluate terms together with their state

Write `(t, μ) → (t′, μ′)`, with store `μ` mapping locations to values. Allocation first evaluates its initializer, then adds a fresh location storing the value. Reading from an allocated location returns its current contents without mutation. Assignment evaluates the location and the right-hand value in the chosen order, then updates that location and returns unit.

~~~text
(let p = ref 7 in let q = p in (q := 9; !p), {})
→* (!ℓ, {ℓ ↦ 9})
→  (9, {ℓ ↦ 9})
~~~

Reading an unallocated location is not permitted by an evaluation rule. Source code must not be allowed to manufacture raw runtime locations, or the language needs another way to validate them.

## 13.4 Maintain a separate store typing

The store is well-typed under `Σ` when their domains agree and the value in each location has the type recorded for that location, checked under the same `Σ`. This formulation handles heaps with cycles: references are typed by a location lookup, not by recursively inspecting their contents. Define store-typing extension so it may add fresh locations but cannot remove or change the types of existing ones. Store weakening then lets terms typed under the old store typing keep those types after allocation.

## 13.5 Adapt the safety argument

Preservation now has an existential conclusion: if `(t, μ)` is well-typed under `Σ` and steps to `(t′, μ′)`, there is a store typing `Σ′` extending `Σ` that still types the new term at the original result type and the new store correctly.

- **Allocate:** choose fresh `ℓ`; extend `Σ` by `ℓ:T` and the store by `ℓ↦v`. The term becomes `ℓ : Ref T`; old locations keep their types by weakening.
- **Read:** inversion gives a location of the right reference type. The store typing invariant supplies the value at the promised content type.
- **Write:** the new contents already have the location's recorded type, so the store typing itself need not change.

For progress, a value of reference type must be a location; well-typedness of the store ensures lookup succeeds. Neither theorem implies that a read observes the *application-level* value a programmer hoped for; aliasing can still create logic bugs.

**Why:** A model of mutable memory must explain how expression types survive heap updates. **When:** Track a separate store invariant whenever terms may retain references across steps. Use ownership or read-only interfaces when local reasoning about aliases matters more than unrestricted sharing.

## Exam practice

1. Which part of preservation changes when a fresh cell is allocated?
2. Why isn't store typing reconstructed by recursively following each stored address?
3. Two variables reference the same cell. If one updates it from `7` to `12`, what does the other read, and what stays unchanged?

**Answers:** 1. The proof extends the store typing with the newly allocated location. 2. A cycle can cause infinite recursion; typing locations via `Σ` works for cycles. 3. It reads `12`; the location's content type and its identity remain unchanged.
