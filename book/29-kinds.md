# Book 29. Type operators and kinding

`List` is not a type: no value has type `List`. `List Nat` is. `List` is a **function from types to types**. Once types can be applied to types, writing nonsense becomes possible, so types need their own type system: **kinds**. After this chapter you should be able to kind a type expression and reduce it.

## 29.1 Intuitions

Type abbreviations like `CBool = ∀X. X → X → X` are harmless macros. Parameterized ones, `Pair Y Z = ∀X. (Y → Z → X) → X`, are **type operators**: `Pair = λY. λZ. …`. Two consequences:

- types can be written in several equivalent ways: `(λX. X) Nat`, `Nat`. The checker must treat them as equal.
- some expressions are meaningless: `Nat Bool`, or `Pair → Nat`.

Kinds classify types as types classify terms:

~~~text
*           proper types: Nat, Bool → Bool
* → *       operators on one proper type: List, Option
* → * → *   two arguments: Pair, Map
(* → *) → * takes an operator: the "F" in  Functor F
~~~

Three levels: terms have types, types have kinds.

## 29.2 Definitions

~~~text
T ::= X | λX::K. T | T T | T → T          K ::= * | K → K

X::K ∈ Γ gives X :: K
Γ, X::K1 ⊢ T :: K2                 gives  λX::K1. T :: K1 → K2
T1 :: K1→K2    T2 :: K1            gives  T1 T2 :: K2
T1 :: *        T2 :: *             gives  T1 → T2 :: *
~~~

This is simply typed lambda-calculus **one level up**.

~~~python
STAR = "*"
def karrow(a, b): return ("=>", a, b)

def kind_of(t, ctx):
    match t:
        case ("tvar", x): return ctx[x]
        case ("tlam", x, k, body): return karrow(k, kind_of(body, {**ctx, x: k}))
        case ("tapp", f, a):
            fk = kind_of(f, ctx)
            if fk == STAR or fk[1] != kind_of(a, ctx):
                raise TypeError("kind error")
            return fk[2]
        case ("->", a, b):
            if kind_of(a, ctx) != STAR or kind_of(b, ctx) != STAR:
                raise TypeError("arrow needs proper types")
            return STAR

ctx = {"Nat": STAR, "List": karrow(STAR, STAR)}
nat, lst = ("tvar", "Nat"), ("tvar", "List")
assert kind_of(("tapp", lst, nat), ctx) == STAR
for bad in [("tapp", nat, nat), ("->", lst, nat)]:
    try:
        kind_of(bad, ctx)
    except TypeError:
        pass
    else:
        raise AssertionError(bad)
~~~

### Type equivalence

A relation `S ≡ T`: reflexive, symmetric, transitive, a congruence, and containing beta: `(λX::K. T1) T2 ≡ [X ↦ T2] T1`. One new typing rule uses it:

~~~text
Γ ⊢ t : S      S ≡ T      T :: *      gives    Γ ⊢ t : T
~~~

To decide equivalence, **normalize** both sides and compare. Kinding makes this terminate, exactly by Chapter 12's theorem applied to types.

~~~python
def tsubst(t, x, s):
    match t:
        case ("tvar", y): return s if y == x else t
        case ("tlam", y, k, body): return t if y == x else ("tlam", y, k, tsubst(body, x, s))
        case ("tapp" | "->", a, b): return (t[0], tsubst(a, x, s), tsubst(b, x, s))

def normalize(t):
    match t:
        case ("tvar", _): return t
        case ("tlam", x, k, body): return ("tlam", x, k, normalize(body))
        case ("->", a, b): return ("->", normalize(a), normalize(b))
        case ("tapp", f, a):
            f, a = normalize(f), normalize(a)
            if f[0] == "tlam": return normalize(tsubst(f[3], f[1], a))
            return ("tapp", f, a)

# Arguments here are closed, so no renaming is needed.
same = ("tlam", "X", STAR, ("->", ("tvar", "X"), ("tvar", "X")))
assert normalize(("tapp", same, nat)) == ("->", nat, nat)
~~~

**Cost:** type checking now involves computation. **When this appears in practice:** Haskell's type classes over constructors (`Functor f`), Scala's higher-kinded types, TypeScript's generic aliases. Java and, directly, Rust lack abstraction over `* → *`, which is why there is no single generic `Mappable` there.

### Experiments to run with your AI

1. *"Ask GHCi for the kinds of `Maybe`, `Either`, `Either Int`, and `Functor`."* **Predict first.**
2. *"Emulate a higher-kinded `Functor` in Rust with associated types."* Predict what guarantee is lost.
3. *"Add an unkinded self-application to `normalize`."* Predict what happens and which check prevents it.

## Exam practice and answers

1. What is the kind of `λF::*→*. F Nat`?
2. Is `List → Nat` well kinded?
3. Why does kinding guarantee that equivalence checking terminates?

**Answers:** 1. `(* → *) → *`. 2. No: an arrow needs proper types. 3. The type level is a simply typed lambda-calculus, which is strongly normalizing.

**Questions to ask when reviewing AI-written type-level code:** What kind is each parameter? Is an alias expanded consistently? Would a plain generic suffice?
