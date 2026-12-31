# Book 11. Simple extensions

λ→ with Booleans is not a programming language. This chapter adds the features every practical language has, each with its syntax, evaluation and typing rules, and teaches a method for deciding whether a feature needs new rules at all. After it you should be able to choose between tuples, records, sums and variants, and say what each costs a checker.

## 11.1 Base types

Numbers, strings and floats are **base types**: atomic, with their own constants and primitive operations. For studying the type system it is enough to have uninterpreted ones, `A`, `B`, `C`, about which nothing is known. `λx:A. x : A → A` is then checkable without knowing what A contains. That ignorance is the seed of polymorphism.

## 11.2 The unit type

`Unit` has exactly one value, `unit`. It is what `void` approximates: a result that carries no information, returned by expressions evaluated for effect. Making it a real type means functions returning nothing still compose with everything else.

## 11.3 Derived forms: sequencing and wildcards

Sequencing `t1; t2` could be added with its own evaluation and typing rules. Or it can be **defined** as `(λx:Unit. t2) t1`, with x not free in t2. The second way is a **derived form** (syntactic sugar): a front end rewrites it before checking, so the core, and its safety proof, do not grow. The two definitions agree in both typing and evaluation.

The **wildcard** `λ_:T. t` is likewise a lambda with an unused, fresh name.

**When to desugar:** whenever the meaning is expressible in the core. **The cost:** error messages refer to code the programmer did not write unless the front end maps them back.

## 11.4 Ascription

`t as T` states the expected type of t. It evaluates to t's value and typechecks only if t has type T. Uses: documentation inside an expression, naming a long type abbreviation in messages, guiding a checker that cannot find a type alone. It is a compile-time **check**, not a run-time **cast**: it cannot change what the value is.

## 11.5 Let bindings

~~~text
let x = t1 in t2          Γ ⊢ t1 : T1    Γ, x:T1 ⊢ t2 : T2   gives  Γ ⊢ let x = t1 in t2 : T2
~~~

t1 is evaluated to a value, then substituted into t2. It resembles `(λx:T1. t2) t1`, except that the annotation T1 must come from typechecking t1, so desugaring happens on the typing derivation, not on the bare syntax. Chapter 22 gives `let` a further power: polymorphism.

## 11.6 Pairs

`{t1, t2} : T1 × T2`, with projections `p.1` and `p.2`. Components are evaluated left to right, and a pair is a value only when both are. Projection waits for that, so `{pred 4, succ 1}.1` first evaluates **both** components.

## 11.7 Tuples

The n-ary generalization `{t1, …, tn} : {T1, …, Tn}`. The empty tuple is another spelling of unit. Positions are fine for two or three closely related results and unreadable beyond that.

## 11.8 Records

`{name = "Ada", year = 1843} : {name: String, year: Nat}`, projected by label. Here field order is part of the type; subtyping can relax that (Chapter 15). **Pattern matching** `let {name = n, year = y} = r in …` is a derived form over projections.

## 11.9 Sums

A value that is **either** of two things has a sum type.

~~~text
inl t : T1 + T2   (t : T1)       inr t : T1 + T2   (t : T2)
case t of inl x ⇒ a | inr y ⇒ b      both branches must have the same type
~~~

The tag records which side was chosen, and `case` is the only way to use the value, forcing both possibilities to be handled. This is what a nullable reference or an untagged C union fails to do.

**Sums and uniqueness of types.** `inl 5` could be `Nat + Bool` or `Nat + String`. Without help a checker cannot pick. Options: annotate the injection (`inl 5 as Nat + Bool`), infer with type variables (Chapter 22), or allow subtyping (Chapter 15).

## 11.10 Variants

Variants are labeled sums: `<physical = addr> as <physical: PAddr, virtual: VAddr>`. They are what Rust calls `enum` and ML calls datatypes. Three special cases are worth knowing by name:

- **Options**: `<none: Unit, some: T>`. "Maybe absent" becomes visible in the type.
- **Enumerations**: every field is `Unit`, e.g. weekdays.
- **Single-field variants**: `<dollars: Float>` and `<euros: Float>` make two incompatible types from one representation, at no run-time cost beyond the tag (which compilers often remove).

~~~python
from dataclasses import dataclass

@dataclass(frozen=True)
class Circle: radius: float
@dataclass(frozen=True)
class Rect: w: float; h: float

Shape = Circle | Rect

def area(s: Shape) -> float:
    match s:
        case Circle(r): return 3.14159 * r * r
        case Rect(w, h): return w * h
    raise AssertionError("unreachable: a static checker proves this")

assert area(Rect(2, 3)) == 6
~~~

**Variants vs. subclasses:** variants make adding an *operation* easy (write one more `case`) and adding an *alternative* laborious (visit every `case`, with the compiler listing them). Objects (Chapter 18) are the reverse.

## 11.11 General recursion

λ→ cannot type self-application, so `fix` cannot be written inside it. It is added as a primitive:

~~~text
fix (λx:T. t)  →  [x ↦ fix (λx:T. t)] t          Γ ⊢ f : T → T   gives  Γ ⊢ fix f : T
~~~

~~~python
def fix(f):
    return lambda *args: f(fix(f))(*args)

is_even = fix(lambda again: lambda n: True if n == 0 else not again(n - 1))
assert is_even(10) and not is_even(7)
~~~

`letrec x:T = t1 in t2` is sugar for `let x = fix (λx:T. t1) in t2`; mutual recursion takes the fixed point of a record of functions. The price is large: every type T is now inhabited by `fix (λx:T. x)`, which loops. Termination is lost, and with it the reading of types as theorems.

## 11.12 Lists

`List T` with `nil[T]`, `cons[T] h t`, `isnil`, `head`, `tail`. The explicit `[T]` annotations are there so that even `nil` has a unique type. Note what safety then says: `head` of `nil` is stuck unless the language defines it to raise an error (Chapter 14). Matching with two cases, as for variants, avoids the partial operations altogether.

~~~python
NIL = None
def cons(h, t): return (h, t)

def total(xs):
    match xs:
        case None: return 0
        case (h, t): return h + total(t)

assert total(cons(1, cons(2, cons(3, NIL)))) == 6
~~~

### Choosing a type former

| you need | use | avoid |
|---|---|---|
| several values at once, meaning obvious | pair/tuple | long tuples |
| several values with names | record | parallel variables |
| one of several shapes | variant | flag plus nullable fields |
| zero or more of one shape | list | fixed tuple |
| nothing | Unit | a magic sentinel value |

### Experiments to run with your AI

1. *"Model a payment as a record with nullable fields, then as a variant. List the invalid states each allows."* **Predict first** how many the record admits.
2. *"Add `let` to the checker from chapter 10 both as a primitive and as sugar. Compare the error for a wrong body."* Predict which message is worse.
3. *"Add a new variant to this `Shape` code and run `mypy --strict`."* Predict whether the missing case is reported, and what annotation makes it so.

## Exam practice and answers

1. Why is `let` not quite a derived form of application?
2. What is the type problem with a bare `inl 5`?
3. Give a term showing that adding `fix` destroys strong normalization.
4. Why do compilers not need the variant tag to cost memory for `<dollars: Float>`?

**Answers:** 1. The lambda needs a parameter type that the source `let` does not state; it is known only after checking the bound term. 2. The other side of the sum is undetermined, so the type is not unique. 3. `fix (λx:Nat. x)`. 4. There is only one possible tag, so it carries no information and can be erased.

**Questions to ask when reviewing AI-written data models:** Can the type represent states that must never occur? Is every variant handled, or is there a catch-all that will swallow new ones? Are partial operations like `head` guarded?
