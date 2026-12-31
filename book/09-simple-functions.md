# Book 9. Function types and the simply typed calculus

Adding functions to a typed language raises a new question: what type does `λx. t` have, when nothing has told us what x is? The answer, the **simply typed lambda-calculus** (λ→), is the base that nearly every later type system extends. After this chapter you should be able to type higher-order terms under a context, state the safety argument with its substitution lemma, and say what annotations are for.

## 9.1 Function types

~~~text
T ::= Bool | T → T
~~~

`T1 → T2` is the type of functions accepting a T1 and returning a T2. The arrow associates to the right: `Bool → Bool → Bool` is `Bool → (Bool → Bool)`, a curried two-argument function, while `(Bool → Bool) → Bool` takes a function.

**Why not a single type `→` for "some function"?** Because then an application `f a` could not be checked (does f accept a Bool?) and its result would have no type. The checker must know both sides.

We need at least one base type: with arrows only, there would be no finite types at all.

## 9.2 The typing relation

To type a body we must record an assumption about its parameter. Either the programmer writes it (**explicit**, `λx:T1. t`) or the system infers it. We use annotations here. A **typing context** Γ is a list of bindings `x:T`, and the judgment is `Γ ⊢ t : T`.

~~~text
  x:T ∈ Γ            Γ, x:T1 ⊢ t : T2              Γ ⊢ f : T1 → T2    Γ ⊢ a : T1
 -----------      -------------------------       ---------------------------------
 Γ ⊢ x : T        Γ ⊢ λx:T1. t : T1 → T2                  Γ ⊢ f a : T2
~~~

The variable, abstraction and application rules are **T-Var**, **T-Abs** (introduces an arrow) and **T-App** (eliminates it). That introduction/elimination pairing recurs for every type former.

For `(λx:Bool. x) true`: under `x:Bool`, T-Var gives `x : Bool`; T-Abs gives `Bool → Bool`; T-App with `true : Bool` gives `Bool`.

~~~python
# Types: "Bool" or ("->", domain, codomain).  Terms: ("var", x), ("lam", x, T, body),
# ("app", f, a), ("true",), ("false",), ("if", c, a, b).
def arrow(a, b): return ("->", a, b)

def type_of(t, ctx=None):
    ctx = ctx or {}
    match t:
        case ("var", x):
            if x not in ctx: raise TypeError(f"unbound {x}")
            return ctx[x]
        case ("lam", x, ty, body):
            return arrow(ty, type_of(body, {**ctx, x: ty}))
        case ("app", f, a):
            ft, at = type_of(f, ctx), type_of(a, ctx)
            if ft[0] != "->": raise TypeError("applying a non-function")
            if ft[1] != at: raise TypeError(f"expected {ft[1]}, got {at}")
            return ft[2]
        case ("true",) | ("false",):
            return "Bool"
        case ("if", c, a, b):
            if type_of(c, ctx) != "Bool": raise TypeError("guard must be Bool")
            result = type_of(a, ctx)
            if type_of(b, ctx) != result: raise TypeError("branches differ")
            return result

ident = ("lam", "x", "Bool", ("var", "x"))
assert type_of(("app", ident, ("true",))) == "Bool"
twice = ("lam", "f", arrow("Bool", "Bool"),
         ("lam", "x", "Bool", ("app", ("var", "f"), ("app", ("var", "f"), ("var", "x")))))
assert type_of(twice) == arrow(arrow("Bool", "Bool"), arrow("Bool", "Bool"))
~~~

The context is extended by copying (`{**ctx, x: ty}`), so bindings vanish on leaving the lambda and shadowing works.

## 9.3 Properties of typing

The safety proof follows Chapter 8, with two new lemmas about contexts.

- **Inversion**: each term form's type determines facts about its subterms.
- **Uniqueness**: in a given context an annotated term has at most one type.
- **Canonical forms**: a value of type `T1 → T2` is a lambda.
- **Progress** (for **closed** terms): a well-typed closed term is a value or steps. Closedness matters: `x true` is a normal form, not a value.
- **Permutation** and **weakening**: reordering Γ, or adding an unused binding, keeps derivations valid.
- **Substitution**: if `Γ, x:S ⊢ t : T` and `Γ ⊢ s : S` then `Γ ⊢ [x ↦ s]t : T`.
- **Preservation**: if `Γ ⊢ t : T` and `t → t′` then `Γ ⊢ t′ : T`.

Substitution is the heart: the beta rule replaces a variable by a value, and the lemma says a placeholder of type S may be filled by anything of type S. Its proof inducts on the derivation of t; the lambda case needs weakening, because s must still be typable after passing under another binder. Many unsound features are exactly ones that break this lemma.

## 9.4 The Curry–Howard correspondence

Read `→` as "implies" and the typing rules become the rules of intuitionistic logic:

| logic | programming |
|---|---|
| proposition | type |
| proof | program |
| P implies Q | function P → Q |
| P and Q | pair P × Q |
| P or Q | sum P + Q |
| simplifying a proof | evaluating |

`λf. λg. λx. g (f x)` has type `(P→Q) → (Q→R) → P → R`: it is the proof that implication is transitive. Some classical tautologies, such as `((P→Q)→P)→P`, have no program in this calculus; they correspond to control operators. Proof assistants (Coq, Lean, Agda) are this correspondence with a much richer type language. The practical caveat: a language with general recursion can "prove" anything, by writing a function that never returns.

## 9.5 Erasure and typability

Evaluation never looks at annotations, so a compiler can check types and then **erase** them:

~~~python
def erase(t):
    match t:
        case ("lam", x, _, body): return ("lam", x, erase(body))
        case ("app", f, a): return ("app", erase(f), erase(a))
        case ("if", c, a, b): return ("if", erase(c), erase(a), erase(b))
        case _: return t

assert erase(("app", ident, ("true",))) == ("app", ("lam", "x", ("var", "x")), ("true",))
~~~

Evaluating then erasing gives the same result as erasing then evaluating. A bare term is **typable** if some annotated term erases to it. Finding the annotations is type reconstruction (Chapter 22). `λx. x x` is not typable: x would need a type T equal to T → something, and no finite type satisfies that.

## 9.6 Curry style and Church style

| | Curry style | Church style |
|---|---|---|
| what comes first | evaluation of all terms | typing |
| ill-typed terms | have behavior; types describe some of them | have no meaning |
| annotations | optional decoration | part of the term |

**When the difference matters:** if types influence behavior (overloading resolved by type, or specialization), you are in Church style and erasure is no longer harmless.

## 9.7 Notes

λ→ is strongly normalizing (Chapter 12): every well-typed program terminates. That is a sign of weakness as much as strength, and Chapter 11 adds recursion back.

### Experiments to run with your AI

1. *"Add a rule that allows `if` branches of different types and returns the first. Construct a well-typed program that gets stuck."* **Predict first** where the stuck application appears.
2. *"Implement contexts as a mutable dictionary without restoring on exit. Show a program that now type-checks wrongly."* Predict which shape needs shadowing.
3. *"Write terms inhabiting `(A→B→C) → (A→B) → A → C`. Then try `((A→B)→A)→A` and explain why you fail."* Predict the first answer's shape before asking.

## Exam practice and answers

1. Type `λf:Bool→Bool. λx:Bool. f (f x)`.
2. Is there a context making `x x` typable?
3. Why is progress stated for closed terms but preservation for any context?
4. Where does the substitution lemma get used?

**Answers:** 1. `(Bool→Bool) → Bool → Bool`. 2. No: x would need `T1→T2` and also T1, so T1 would contain itself. 3. An open term such as a free variable applied to something is irreducible without being a value; but stepping never introduces new unbound variables, so preservation holds in any context. 4. In the beta-reduction case of preservation.

**Questions to ask when reviewing AI-written typing code:** Is the context restored after a binder? Does application compare the argument with the parameter in the right direction? Are annotations checked for well-formedness?
