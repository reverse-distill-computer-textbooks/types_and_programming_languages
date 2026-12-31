# Book 12. Why simply typed programs terminate

Every well-typed program of pure λ→ finishes. This is surprising (the untyped calculus loops with a few symbols) and the proof introduces a technique, **logical relations**, used throughout programming-language theory. After this chapter you should understand what is proved, why the obvious induction fails, and what breaks the property.

## 12.1 Normalization for simple types

### The claim and the failed proof

A closed well-typed term t has a finite evaluation sequence to a value. Induction on typing derivations works for variables and lambdas, and fails at application: knowing that `f` and `a` normalize says nothing about the body of the resulting lambda after substitution, which may be **larger** than the original term. Size does not decrease, so no simple measure works.

### Strengthen the hypothesis

Define, by induction on **types**, a set R_T of "reducible" terms:

- R_A (a base type): closed terms of type A that halt.
- R_{T1→T2}: closed terms of that type that halt **and**, for every s in R_{T1}, `t s` is in R_{T2}.

The second clause is the idea: a function is good not merely if it halts, but if it maps good arguments to good results. The definition is well founded because it refers only to smaller types.

Three lemmas finish the job:

1. Every member of R_T halts (by definition).
2. R_T is preserved by evaluation in both directions: if `t → t′`, then t is in R_T exactly when t′ is.
3. Every well-typed term is in R_T. This must be stated for **open** terms: if `x1:T1, …, xn:Tn ⊢ t : T` and each vᵢ is a value in R_{Tᵢ}, then `[x1 ↦ v1]…[xn ↦ vn] t` is in R_T.

The generalization in lemma 3 is what lets the lambda case go through: under the binder there is one more variable, and for any good argument the induction hypothesis applies to the body with that variable replaced.

### Watching it

~~~text
(λf:Bool→Bool. f (f true)) (λx:Bool. x)
→ (λx:Bool. x) ((λx:Bool. x) true)
→ (λx:Bool. x) true
→ true
~~~

The term grew no worse than one duplication; the relation argument handles any amount of duplication, because it never counts.

~~~python
def steps(term, step):
    count = 0
    while (next_term := step(term)) is not None:
        term, count = next_term, count + 1
    return term, count

# A measure that looks plausible, and is not: size can grow during evaluation.
def size(t):
    return 1 if isinstance(t, str) else sum(size(c) for c in t[1:]) + 1

def subst(t, x, v):
    match t:
        case str(): return v if t == x else t
        case ("lam", y, body): return t if y == x else ("lam", y, subst(body, x, v))
        case ("app", f, a): return ("app", subst(f, x, v), subst(a, x, v))

def step(t):
    match t:
        case ("app", ("lam", x, body), ("lam", _, _) as v): return subst(body, x, v)  # v closed
        case ("app", ("lam", _, _) as f, a):
            s = step(a)
            return None if s is None else ("app", f, s)
        case ("app", f, a):
            s = step(f)
            return None if s is None else ("app", s, a)
    return None

ident = ("lam", "z", "z")
dup = ("lam", "f", ("app", "f", ("app", "f", ("app", "f", "f"))))
start = ("app", dup, ident)
assert size(step(start)) > size(start)          # grew
assert steps(start, step)[0] == ident           # still finished
~~~

### What it buys and what it does not

- **Buys:** evaluation of types in richer systems (Chapter 29 uses exactly this to make type equality decidable); logical consistency under Curry–Howard; languages where nontermination would be a disaster, such as configuration or packet-filter languages, lean on the same idea.
- **Does not buy:** a time bound you would like. Normalizing programs can take astronomically long.
- **Lost by:** `fix`, recursive types (Chapter 20) and, in general, mutable references holding functions (Chapter 13).

## 12.2 Notes

The method is due to Tait; Girard extended it to System F, where the definition can no longer go by induction on types and needs "reducibility candidates". The same relational technique proves program equivalences and, later, parametricity (Chapter 23).

### Experiments to run with your AI

1. *"Find a small simply typed term whose size grows for several steps before shrinking."* **Predict first** which combinator causes growth.
2. *"Use a reference cell holding a function to write a loop in a typed subset of Python or OCaml without recursion."* Predict the lines needed (Chapter 13 explains why it works).
3. *"Write the normalization proof's application case and leave out the arrow clause of R. Show me where it breaks."* Predict the missing fact.

## Exam practice and answers

1. Why does induction on term size fail?
2. Why is R defined by induction on types and not on terms?
3. Why must lemma 3 mention open terms?
4. Does normalization imply type safety?

**Answers:** 1. Substitution can duplicate an argument and make a larger term. 2. The arrow clause refers to other terms (`t s`) that may be bigger; only the types are guaranteed smaller. 3. The body of a lambda has a free variable, so the induction needs a statement about terms with variables, closed by reducible values. 4. It implies well-typed terms reach a value rather than loop; safety also follows only with the fact that evaluation preserves typing and that normal forms of typed closed terms are values.

**Questions to ask when a design claims "this always terminates":** Which features allow self-reference, directly or through state? What measure or relation proves it? How long can the worst case take?
