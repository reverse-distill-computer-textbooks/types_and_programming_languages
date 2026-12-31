# Book 15. Subtyping

In λ→, a function that reads `r.x` demands a record with **exactly** the field x, so passing `{x=0, y=1}` is rejected although nothing could go wrong. Subtyping removes that rigidity: `S <: T` means a value of type S may be used wherever a T is expected. This chapter defines the relation, its variance rules and their traps. After it you should be able to decide whether one type can safely replace another.

## 15.1 Subsumption

One new typing rule connects the relation to the old system:

~~~text
Γ ⊢ t : S      S <: T
---------------------        (T-Sub, "subsumption")
Γ ⊢ t : T
~~~

The reading is substitutability: every operation permitted on a T is permitted on an S. Everything else in this chapter defines `<:` so that this is true. Subtyping is the typing core of object-oriented languages, and it interacts with nearly every other feature.

## 15.2 The subtype relation

Reflexivity (`S <: S`) and transitivity (`S <: U` and `U <: T` give `S <: T`) hold throughout. Records have three independent rules:

| rule | allows | example |
|---|---|---|
| width | extra fields | `{x:Nat, y:Nat} <: {x:Nat}` |
| depth | a field's type may be a subtype | `{a:{x:Nat, y:Nat}} <: {a:{x:Nat}}` |
| permutation | any field order | `{y:Nat, x:Nat} <: {x:Nat, y:Nat}` |

The smaller type says **more** and therefore contains **fewer** values: more fields means a subtype. **Cost:** permutation and width mean a field's offset is no longer known from the static type, so compilers need dictionaries, or give up one of the rules (class-based languages keep width along a declared chain only, which keeps offsets fixed).

### Functions: contravariant in, covariant out

~~~text
T1 <: S1      S2 <: T2
------------------------
  S1 → S2  <:  T1 → T2
~~~

A replacement function must accept **at least** what callers will pass and return **at most** what they are prepared to receive. The argument direction flips.

~~~python
# Types: a base-type name, ("->", a, b), ("rec", {label: type}), "Top", "Bot".
def subtype(s, t):
    if s == t or t == "Top" or s == "Bot":
        return True
    match s, t:
        case ("->", s1, s2), ("->", t1, t2):
            return subtype(t1, s1) and subtype(s2, t2)      # note the flip
        case ("rec", fs), ("rec", ft):
            return all(k in fs and subtype(fs[k], ft[k]) for k in ft)
    return False

point = ("rec", {"x": "Nat"})
colored = ("rec", {"x": "Nat", "color": "String"})
assert subtype(colored, point) and not subtype(point, colored)
assert subtype(("->", point, "Nat"), ("->", colored, "Nat"))
assert not subtype(("->", colored, "Nat"), ("->", point, "Nat"))
~~~

The last line is the classic mistake: a function that needs a color cannot stand in for one that will be given plain points.

## 15.3 Properties of subtyping and typing

Safety survives, but proofs need **inversion of the subtype relation**: if `S <: T1 → T2`, then S is an arrow `S1 → S2` with `T1 <: S1` and `S2 <: T2`; if S is a subtype of a record type, S is a record with at least those fields, each a subtype. These say subsumption can never turn a number into a function. Preservation holds because a value of a smaller type also has the larger type; progress uses canonical forms derived from inversion.

The typing relation is no longer syntax-directed: T-Sub applies to any term at any time. Chapter 16 restores an algorithm.

## 15.4 Top and bottom

`Top` is above everything: any value fits, and nothing type-specific can be done with it (Java's `Object` approximates it). It costs little and gives bounded quantification its "unbounded" case.

`Bot` is below everything and has **no values**. A term of type Bot never returns: it raises or loops, so it can be used anywhere. That is the clean typing for `error`. It complicates algorithms, because an application whose function has type Bot must still be typed (Chapter 16).

## 15.5 Subtyping and other features

### Ascription and casts

Ascribing **upward** (`t as T` with a supertype) is just subsumption: always safe, and it hides information. A **downcast** claims a more specific type than the checker can prove; it needs a run-time test and can fail. A language with downcasts trades static guarantees for flexibility; generics (Chapter 23) remove many of them.

### Variants

For variants the width rule **reverses**: `<circle> <: <circle, square>`. A value with fewer possible tags can be handled by code prepared for more.

### Lists

`List` is **covariant**: `S <: T` gives `List S <: List T`, sound because a list is immutable.

### References and arrays

A reference is both read and written. Reading wants covariance; writing wants contravariance; both together force **invariance**: `Ref S <: Ref T` only if `S <: T` **and** `T <: S`.

Java made arrays covariant, which is unsound and is patched by a run-time check on every store. Watch what goes wrong:

~~~python
class Animal: pass
class Dog(Animal): pass
class Cat(Animal): pass

dogs: list[Dog] = [Dog()]
animals = dogs            # allowed only if lists were covariant
animals.append(Cat())     # writing a Cat through the wider type
assert not all(isinstance(d, Dog) for d in dogs)    # dogs now holds a Cat
~~~

A static Python checker rejects the second line for exactly this reason: `list` is invariant, the read-only `Sequence` covariant.

### References again, and channels

Split the capability: `Source T` (read only) is covariant, `Sink T` (write only) contravariant, and `Ref T` is a subtype of both. Communication channels divide the same way into receive and send ends.

### Base types

Languages may declare `Bool <: Nat` or `Int <: Float`. That is where the meaning of subsumption needs a second look.

## 15.6 Coercion semantics

So far `S <: T` meant every S value **is** a T value (**subset semantics**). Machine integers and floats are not represented alike, so `Int <: Float` needs a conversion instruction. Under **coercion semantics** each subtype derivation is compiled to a function that converts; a typed program with subtyping translates into one without.

### Problems with the subset semantics, and with coercion

Subset semantics forbids cheap, representation-specific code (a field's position is unknown; an int must be boxed). Coercion allows it, but must be **coherent**: two derivations of the same judgment must produce the same behavior. With `Int <: Float <: String` and also `Int <: String`, converting 1 directly may give `"1"` and via Float `"1.0"`. The language must forbid such a diamond or prove its paths agree.

## 15.7 Intersection and union types

- `S ∧ T`: values having **both** types. It can describe overloading: `(Int→Int) ∧ (Float→Float)`. Very expressive; full inference and checking become very expensive or undecidable.
- `S ∨ T`: values of one type **or** the other, without a tag. Only operations valid for both are allowed until the program tests which it has. TypeScript and Python's `X | Y` with narrowing work this way.

Unlike a variant, a union has no tag, so `Int ∨ Int` collapses, and telling the cases apart depends on run-time type information.

## 15.8 Notes

**When to reach for subtyping:** heterogeneous collections, stable interfaces with evolving implementations. **When generics are better:** if the caller needs to get back the **same** type it passed, subsumption forgets it (Chapter 26).

### Experiments to run with your AI

1. *"In TypeScript, assign a `Dog[]` to an `Animal[]` and push a `Cat`."* **Predict first** whether the compiler objects and what happens at run time.
2. *"Find which `typing` containers are covariant, and show a mypy error for an invariant one."* Predict `Mapping`'s variance in keys and values.
3. *"Give a coercion diamond in a language with implicit conversions that changes a program's result."* Predict the two answers.

## Exam practice and answers

1. Is `{x:Nat} → Nat` a subtype of `{x:Nat, y:Nat} → Nat`?
2. Is `({a:Nat} → Nat) → Nat <: ({a:Nat, b:Nat} → Nat) → Nat`?
3. Why are mutable arrays invariant?
4. Which is more useful to a client: `f : Top → Nat` or `f : Bot → Nat`?

**Answers:** 1. Yes: it accepts more than required. 2. No. We would need the second parameter type `{a,b}→Nat` to be a subtype of `{a}→Nat`, which would need `{a} <: {a,b}`, false. Each level of parameter nesting flips the direction. 3. Reading through a wider type is fine, writing through it can store a value the narrower view cannot accept. 4. `Top → Nat`: it can be called with anything; `Bot → Nat` can never be called.

**Questions to ask when reviewing AI-written typed code:** Is a mutable container passed where a supertype container is expected? Is there a downcast, and what proves it? Do callbacks have their parameter variance the right way round?
