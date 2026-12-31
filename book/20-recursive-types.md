# Book 20. Recursive types

A list is empty, or a value and **a list**. A tree node has children that are trees. λ→'s types are finite, so none of these can be written. Recursive types add `μX. T`: the type T in which X stands for the whole thing. After this chapter you should be able to define data types with μ, choose between the two formalizations, and see why recursive types bring back divergence.

## 20.1 Examples

### Lists

~~~text
NatList = μX. <nil: Unit, cons: {Nat, X}>
nil  = <nil = unit>
cons = λn:Nat. λl:NatList. <cons = {n, l}>
~~~

Each value is finite; the **type** describes arbitrarily deep ones.

~~~python
NIL = ("nil",)
def cons(n, rest): return ("cons", n, rest)

def total(xs):
    match xs:
        case ("nil",): return 0
        case ("cons", n, rest): return n + total(rest)

assert total(cons(2, cons(3, NIL))) == 5
~~~

### Hungry functions

`Hungry = μA. Nat → A` accepts any number of arguments, returning another hungry function each time.

~~~python
def hungry(_n): return hungry
assert hungry(1)(2)(3) is hungry
~~~

### Streams and processes

`Stream = μA. Unit → {Nat, A}` yields a number and the rest, on demand. The function delays the recursion, which makes an infinite sequence a finite value. A **process** `μA. Nat → {Nat, A}` also takes input at each step.

~~~python
def up_from(n):
    return lambda: (n, up_from(n + 1))

first, rest = up_from(0)()
second, _ = rest()
assert (first, second) == (0, 1)
~~~

### Objects

`Counter = μC. {get: Nat, inc: Unit → C}`: a purely functional object whose methods return new objects (Chapter 32).

### A fixed point, and the untyped calculus

With recursive types, self-application becomes typable: give x the type `μA. A → T`. Then `x x : T`, and so

~~~text
fix_T = λf:T→T. (λx:(μA.A→T). f (x x)) (λx:(μA.A→T). f (x x))
~~~

(in call by value, with the extra eta-expansion of Chapter 5). **Termination is lost**, and every type is inhabited by a looping term, so the logic reading of types breaks. The whole untyped lambda-calculus embeds in `D = μX. X → X`: an untyped language is a typed one with one type.

## 20.2 Formalities

What is the relation between `μX.T` and its **unfolding** `[X ↦ μX.T] T`?

| | equi-recursive | iso-recursive |
|---|---|---|
| the two types are | **equal** | **isomorphic**, not equal |
| terms | no annotations | explicit `fold` and `unfold` |
| checker | must compare infinite trees (Chapter 21) | simple |
| used by | TypeScript, structural systems | ML datatypes, Haskell, Java (hidden) |

~~~text
unfold [μX.T] : μX.T → [X ↦ μX.T]T
fold   [μX.T] : [X ↦ μX.T]T → μX.T
unfold (fold v) → v
~~~

In ML, using a constructor **is** a fold, and pattern matching **is** an unfold: the iso-recursive style costs the programmer nothing there.

~~~python
from dataclasses import dataclass

@dataclass
class Fold:                 # stands for a value of  mu A. A -> int
    unfold: object

def fix(f):
    def step(x):
        return f(lambda n: x.unfold(x)(n))
    return step(Fold(step))

fact = fix(lambda again: lambda n: 1 if n == 0 else n * again(n - 1))
assert fact(5) == 120
~~~

`x.unfold(x)` is the typed form of `x x`.

## 20.3 Subtyping

Is `μX. Nat → {Even, X}` a subtype of `μX. Even → {Nat, X}` when `Even <: Nat`? It should be: it accepts more and returns less, forever. But naive rule application never ends: comparing the unfoldings leads to the same question again. Accepting a pair that is **already being assumed** is the right answer, and it needs coinduction (Chapter 21).

## 20.4 Notes

**When to reach for recursive types:** any self-similar data. **What to watch:** a type with no base case, such as `μX. {Nat, X}` in a strict language, has no finite values; recursion depth in the host language limits traversals of deep data.

### Experiments to run with your AI

1. *"Write `x x` in OCaml, then make it type-check with a one-constructor datatype."* **Predict first** the error message for the first.
2. *"Declare a recursive type alias in TypeScript and in mypy."* Predict which shapes are rejected.
3. *"Build a list 100,000 long and sum it recursively in Python."* Predict the failure and rewrite it.

## Exam practice and answers

1. Unfold `μX. <leaf: Unit, node: {X, X}>` once.
2. Why does the stream type contain a `Unit →`?
3. In the iso-recursive style, what are constructors and pattern matching?
4. Show why recursive types destroy strong normalization.

**Answers:** 1. `<leaf: Unit, node: {T, T}>` where T is the whole μ type. 2. To delay producing the rest, so the value is finite under strict evaluation. 3. Fold and unfold. 4. With `x : μA.A→A`, `(λx. x x)(λx. x x)` type-checks (with fold/unfold) and reduces to itself.

**Questions to ask when reviewing AI-written recursive code:** Is there a base case? Can the data be cyclic? Is recursion depth bounded by input the user controls?
