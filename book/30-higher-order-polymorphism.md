# Book 30. Higher-order polymorphism: Fω

Combine System F's "for all types" with Chapter 29's type operators and you can quantify over **operators**: write code generic in `F :: * → *`. The system is **Fω**. After this chapter you should be able to read its rules, state why it is still safe and terminating, and place it relative to dependent types.

## 30.1 Definitions

~~~text
terms: x | λx:T. t | t t | λX::K. t | t [T]
types: X | T → T | ∀X::K. T | λX::K. T | T T
kinds: * | K → K

(λX::K. t) [T] → [X ↦ T] t
Γ ⊢ t : ∀X::K. T2     T :: K     gives    t [T] : [X ↦ T] T2
~~~

Plus the equivalence rule of Chapter 29.

## 30.2 Example

Existential pairs with a swappable representation of the pair type itself:

~~~text
PairSig = {∃Pair :: * → * → *,
            {pair : ∀X. ∀Y. X → Y → Pair X Y,
             fst  : ∀X. ∀Y. Pair X Y → X,
             snd  : ∀X. ∀Y. Pair X Y → Y}}
~~~

The hidden thing is not a type but a type **operator**: the client knows `Pair Nat Bool` exists, not how it is built. That is an abstract generic data type, such as a map whose implementation is private.

~~~python
def pairs_as_tuples():
    return {"pair": lambda x, y: (x, y), "fst": lambda p: p[0], "snd": lambda p: p[1]}

def pairs_as_closures():
    return {"pair": lambda x, y: lambda pick: pick(x, y),
            "fst": lambda p: p(lambda a, _: a), "snd": lambda p: p(lambda _, b: b)}

def client(P):
    p = P["pair"](1, True)
    return P["snd"](p), P["fst"](p)

assert client(pairs_as_tuples()) == client(pairs_as_closures()) == (True, 1)
~~~

## 30.3 Properties

The proofs have a new difficulty: types are only equal **up to equivalence**, so inversion cannot read a type's shape off directly. The method: orient equivalence as **parallel reduction**, show it is **confluent** (two reduction sequences can be joined), and conclude that equivalent types have a common reduct. Then, for example, two arrow types can be equivalent only if their parts are.

### Preservation

If `Γ ⊢ t : T` and `t → t′` then `Γ ⊢ t′ : T`. Needs term and type substitution lemmas, and the arrow and ∀ inversion facts above.

### Progress

A closed well-typed term is a value or steps. Canonical forms: a value of a type equivalent to an arrow is a term abstraction; equivalent to a ∀, a type abstraction.

### Kinding

`Γ ⊢ t : T` implies `Γ ⊢ T :: *`: terms only ever have proper types. The type level is safe and strongly normalizing, so checking is **decidable** (with annotations). Terms are also strongly normalizing without `fix`.

~~~python
def whnf(t):
    """Reduce only until the outer constructor is exposed."""
    while t[0] == "tapp":
        f = whnf(t[1])
        if f[0] != "tlam":
            return ("tapp", f, t[2])
        t = subst_ty(f[2], f[1], t[2])
    return t

def subst_ty(t, x, s):
    match t:
        case ("tvar", y): return s if y == x else t
        case ("tlam", y, body): return t if y == x else ("tlam", y, subst_ty(body, x, s))
        case ("tapp" | "->", a, b): return (t[0], subst_ty(a, x, s), subst_ty(b, x, s))

arrow_of = ("tlam", "X", ("->", ("tvar", "X"), ("tvar", "X")))
assert whnf(("tapp", arrow_of, ("tvar", "Nat"))) == ("->", ("tvar", "Nat"), ("tvar", "Nat"))
~~~

Real checkers do this: expose the head, compare, recurse, instead of fully normalizing.

## 30.4 Fragments of Fω

| system | kinds allowed for quantified variables |
|---|---|
| F1 = λ→ | none |
| F2 = System F | `*` |
| F3 | `*` and operators `* → … → *` |
| Fω | any |

Most practical programs need no more than F3.

## 30.5 Going further: dependent types

The abstractions so far: terms on terms (λ→), terms on types (F), types on types (ω). The missing corner is **types depending on terms**: `Vector n`, the type of vectors of length n.

~~~text
append : ∀n m. Vector n → Vector m → Vector (n + m)
~~~

Now checking equality of types requires evaluating **programs**, so the term language must terminate for checking to be decidable. That is the trade: much stronger specifications (and, via Curry–Howard, proofs) against annotation and proof effort. Lean, Agda, Idris and Coq live here; TypeScript's literal types and C++ non-type template parameters are small slices.

### Experiments to run with your AI

1. *"Write `append` with length in the type in Lean."* **Predict first** whether `n + m` or `m + n` needs a proof.
2. *"Express the Pair signature as a Rust trait with a generic associated type."* Predict how much is hidden.
3. *"Make `whnf` loop by feeding it an ill-kinded term."* Predict the term.

## Exam practice and answers

1. What does Fω add to F?
2. Why is confluence needed in the safety proof?
3. Why must terms terminate in a dependently typed checker?

**Answers:** 1. Type operators, application at the type level, and quantification over any kind. 2. To invert type equivalence: to know equivalent arrows have equivalent parts. 3. Checking types may require evaluating terms; nontermination would make checking undecidable.

**Questions to ask when reviewing advanced generic code:** Which fragment does it really need? Are errors understandable to users of the API? Is a run-time check simpler than the type-level encoding?
