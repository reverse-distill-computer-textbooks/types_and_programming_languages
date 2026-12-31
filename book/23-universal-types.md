# Book 23. Universal types: System F

Suppose you write `twice` for numbers, then again for booleans, then for lists. **Abstraction** says to write the common pattern once; here the varying part is a **type**. System F (the polymorphic lambda-calculus) adds functions from types to terms. It is the theory behind generics. After this chapter you should be able to write polymorphic terms, encode data with them, and use parametricity to limit what a generic function can do.

## 23.1 Motivation

Without polymorphism the choices are duplication (sound, unmaintainable) or an untyped escape such as `Object` plus casts (one copy, no checking). Universal types give one copy **and** checking.

## 23.2 Varieties of polymorphism

| kind | one name, … | example |
|---|---|---|
| **parametric** | one implementation, uniform for all types | `len : list[T] → int` |
| **ad-hoc** (overloading) | different code chosen by type | `+` on ints and strings, type classes |
| **subtype** | one term usable at a supertype | passing a subclass |

This chapter is about the parametric kind.

## 23.3 System F

~~~text
terms   t ::= x | λx:T. t | t t | λX. t | t [T]
types   T ::= X | T → T | ∀X. T

(λX. t) [T]  →  [X ↦ T] t

Γ, X ⊢ t : T                        Γ ⊢ t : ∀X. T
-------------------                 -----------------------
Γ ⊢ λX. t : ∀X. T                   Γ ⊢ t [S] : [X ↦ S] T
~~~

`id = λX. λx:X. x : ∀X. X → X`, used as `id [Nat] 5`.

## 23.4 Examples

### Warm-ups

~~~text
double = λX. λf:X→X. λa:X. f (f a)           ∀X. (X→X) → X → X
quadruple = λX. double [X→X] (double [X])
selfApp = λx:∀X.X→X. x [∀X.X→X] x            (∀X.X→X) → (∀X.X→X)
~~~

`selfApp` was untypable in λ→: a polymorphic value can be instantiated at its own type.

Python's annotations express the same generics (not enforced at run time):

~~~python
from typing import Callable, TypeVar
X = TypeVar("X")

def double(f: Callable[[X], X], a: X) -> X:
    return f(f(a))

assert double(lambda n: n + 2, 1) == 5 and double(str.upper, "a") == "A"
~~~

### Church encodings

System F can define data without primitives, with precise types. A boolean chooses between two values of **any** type; a numeral iterates a function at any type:

~~~text
CBool = ∀X. X → X → X        tru = λX. λt:X. λf:X. t
CNat  = ∀X. (X→X) → X → X    two = λX. λs:X→X. λz:X. s (s z)
csucc = λn:CNat. λX. λs:X→X. λz:X. s (n [X] s z)
cplus = λm:CNat. λn:CNat. m [CNat] csucc n
Pair X Y = ∀R. (X → Y → R) → R
~~~

The last but one instantiates a numeral at the type of numerals, the step that simple types forbid.

### Encoding lists

A list is its own fold:

~~~text
List X = ∀R. (X → R → R) → R → R
nil    = λX. λR. λc:X→R→R. λn:R. n
cons   = λX. λhd:X. λtl:List X. λR. λc. λn. c hd (tl [R] c n)
~~~

~~~python
nil = lambda cons_case: lambda nil_case: nil_case
cons = lambda h: lambda t: lambda c: lambda n: c(h)(t(c)(n))
xs = cons(1)(cons(2)(cons(3)(nil)))
assert xs(lambda h: lambda acc: h + acc)(0) == 6             # sum
assert xs(lambda h: lambda acc: [h, *acc])([]) == [1, 2, 3]  # rebuild at another R
~~~

`head` and `tail` are awkward (tail is linear, like predecessor), because a fold gives only the recursive result, not the rest of the list. Encodings show expressive power; real languages use primitive data for efficiency.

## 23.5 Basic properties

Preservation and progress hold, by the same method with type substitution added. Surprisingly, pure System F is still **strongly normalizing** (Girard), even with self-application: the proof needs much stronger tools than Chapter 12, and all of the programs above terminate. Loops need `fix`.

## 23.6 Erasure, typability and type reconstruction

Erasing all types from a System F term gives an untyped term. Given the untyped term, can we recover the types? **No algorithm exists** (Wells, 1994): reconstruction for System F is undecidable. Practical answers: Hindley–Milner (restrict where ∀ may appear), or annotations for the advanced cases.

## 23.7 Erasure and evaluation order

`λX. t` suspends t: it is a value. Erasing the abstraction entirely would run t early. With effects this matters: `let f = λX. error in 0` returns 0, but naively erased to `let f = error in 0` it fails. A correct erasure keeps a dummy lambda for type abstractions. This is the same fact behind ML's value restriction.

**Implementation choices for generics** have the same flavor:

| strategy | how | cost |
|---|---|---|
| erasure (Java) | one compiled body; types vanish | boxing; no run-time type |
| monomorphization (Rust, C++) | a copy per instantiation | code size, compile time; fast |
| type passing (.NET, partly) | types present at run time | run-time overhead, reflection works |

## 23.8 Fragments of System F

- **Prenex (ML):** ∀ only outermost; inference decidable. No polymorphic arguments.
- **Rank-2:** a function may take a polymorphic function; inference still decidable.
- **Rank-3 and higher:** undecidable without annotations.

## 23.9 Parametricity

A polymorphic function knows nothing about X, so it can only move X values around. Therefore:

- the only total function of type `∀X. X → X` is the identity;
- `∀X. X → X → X` has exactly two: first and second;
- for `r : ∀X. List X → List X`, `r(map f xs) == map f (r xs)`: a "free theorem".

~~~python
def reverse(xs): return xs[::-1]
f = str
assert reverse(list(map(f, [1, 2, 3]))) == list(map(f, reverse([1, 2, 3])))
~~~

**It fails** if the language lets a generic function inspect types (`isinstance`, reflection) or has nontermination and exceptions. **Use it** when reviewing: a signature with a free X says the function cannot invent or modify values.

## 23.10 Impredicativity

In `∀X. T`, X ranges over all types **including** `∀X. T` itself. That is impredicative: powerful (selfApp), and the source of the difficulty in the metatheory and inference. ML is predicative: variables range over types without ∀.

## 23.11 Notes

System F was found twice: by Girard in logic (1972) and Reynolds in programming languages (1974).

### Experiments to run with your AI

1. *"Write `csucc` and `cplus` in Haskell with `RankNTypes`."* **Predict first** where an annotation is required.
2. *"Give me every function of type `def f(x: T, y: T) -> list[T]` behaviors that parametricity allows, then break it with `isinstance`."* Predict the list.
3. *"Compare binary size for a Rust generic used with ten types against a `dyn` version."* Predict the direction and magnitude.

## Exam practice and answers

1. Give the type of `double [Nat]`.
2. How many total functions have type `∀X. X → X → X`?
3. Why can simple types not check `selfApp`?
4. What goes wrong if a compiler erases `λX.` in a language with effects?

**Answers:** 1. `(Nat → Nat) → Nat → Nat`. 2. Two. 3. x would need a type containing itself; ∀ lets x be used at two different instances. 4. The suspended body runs at definition time, changing behavior.

**Questions to ask when reviewing AI-written generics:** Does the function inspect the type parameter? Is a type variable used only once (a sign it adds nothing)? Is `Any` standing where a variable should relate input to output?
