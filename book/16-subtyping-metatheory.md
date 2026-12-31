# Book 16. Making subtyping algorithmic

Chapter 15's rules define what is true but not how to decide it: transitivity asks you to guess a middle type, and subsumption can be applied anywhere. This chapter replaces both with rules that are driven by the shape of the input, and proves nothing was lost. After it you should be able to implement a subtype check and compute the type of a conditional.

## 16.1 Algorithmic subtyping

A rule set is **algorithmic** (syntax-directed) when at most one rule can produce a given conclusion shape and every premise is made of parts of the conclusion.

Two offenders. **Transitivity** `S <: U, U <: T` mentions U, which appears nowhere in the conclusion. **Reflexivity** and the three record rules overlap. The fixes:

- merge width, depth and permutation into one record rule: every label of the target appears in the source, with a subtype;
- drop transitivity and general reflexivity, keeping reflexivity only for base types.

~~~text
                 T <: Top           A <: A (base)
T1 <: S1   S2 <: T2            { labels of T } ⊆ { labels of S },  S.l <: T.l
S1→S2 <: T1→T2                       {l:S…} <: {l:T…}
~~~

The obligation is to show the removed rules are **admissible**: whenever the premises are derivable algorithmically, so is the conclusion. Reflexivity is by induction on the type, transitivity by induction on the sizes of the two derivations.

~~~python
TOP, BOT = "Top", "Bot"
def arrow(a, b): return ("->", a, b)
def record(**fields): return ("rec", tuple(sorted(fields.items())))

def subtype(s, t):
    if t == TOP or s == BOT:
        return True
    match s, t:
        case str(), str():
            return s == t
        case ("->", s1, s2), ("->", t1, t2):
            return subtype(t1, s1) and subtype(s2, t2)
        case ("rec", fs), ("rec", ft):
            have = dict(fs)
            return all(l in have and subtype(have[l], ty) for l, ty in ft)
    return False

types = [TOP, BOT, "Nat", record(), record(x="Nat"), record(x="Nat", y=TOP),
         arrow(TOP, "Nat"), arrow("Nat", TOP), arrow(BOT, BOT)]
assert all(subtype(t, t) for t in types)                       # reflexivity
assert all(subtype(a, c) for a in types for b in types for c in types
           if subtype(a, b) and subtype(b, c))                 # transitivity
~~~

Those two assertions test the admissibility claims on samples. Every recursive call is on smaller types, so the function terminates.

## 16.2 Algorithmic typing

Subsumption can be inserted anywhere, but it is only **needed** in one place: at an application, where the argument's type must fit the parameter. So fold the check into application and delete T-Sub:

~~~text
Γ ⊢ f : T11 → T12      Γ ⊢ a : T2      T2 <: T11
-------------------------------------------------
                 Γ ⊢ f a : T12
~~~

The algorithm now synthesizes each term's **minimal type**: the smallest type the declarative system could give it.

- **Soundness:** whatever the algorithm derives, the declarative system derives too.
- **Completeness (minimal typing):** if the declarative system gives t type T, the algorithm gives some S with `S <: T`.

Minimality matters: inferring too high a type throws away fields a later projection needs.

## 16.3 Joins and meets

Without subsumption, what type does `if c then a else b` get when the branches differ? The **join** (least common supertype) of the two. For records, the join keeps the **common** labels and joins their types. For arrows, the parameter needs the **meet** (greatest common subtype) and the result the join.

~~~python
def join(s, t):
    if subtype(s, t): return t
    if subtype(t, s): return s
    match s, t:
        case ("rec", fs), ("rec", ft):
            a, b = dict(fs), dict(ft)
            return record(**{l: join(a[l], b[l]) for l in a.keys() & b.keys()})
        case ("->", s1, s2), ("->", t1, t2):
            m = meet(s1, t1)
            return TOP if m is None else arrow(m, join(s2, t2))
    return TOP

def meet(s, t):
    """Greatest common subtype, or None (this toy version ignores Bot as an answer)."""
    if subtype(s, t): return s
    if subtype(t, s): return t
    match s, t:
        case ("rec", fs), ("rec", ft):
            a, b = dict(fs), dict(ft)
            out = {}
            for l in a.keys() | b.keys():
                out[l] = meet(a[l], b[l]) if l in a and l in b else a.get(l, b.get(l))
                if out[l] is None: return None
            return record(**out)
        case ("->", s1, s2), ("->", t1, t2):
            m = meet(s2, t2)
            return None if m is None else arrow(join(s1, t1), m)
    return None

assert join(record(x="Nat", y="Nat"), record(x="Nat", z="Nat")) == record(x="Nat")
assert meet(record(x="Nat"), record(y="Nat")) == record(x="Nat", y="Nat")
~~~

With `Top` and without `Bot`, joins always exist; meets exist only for pairs with a common subtype (two different base types have none). With `Bot` as a type, every pair has a meet, and the `None` cases above would return Bot.

Languages often refuse instead: Java and many others ask the programmer to annotate when the join is surprising, because `Top` silently accepted is usually a bug.

## 16.4 Algorithmic typing and the bottom type

With `Bot`, a term such as `error true` has a function of type Bot. Since `Bot <: T1 → T2` for every arrow, the application is allowed, and its minimal type is `Bot`. Likewise projecting a field from Bot gives Bot. So **each elimination form needs an extra case**:

~~~text
Γ ⊢ f : Bot    Γ ⊢ a : T      gives    Γ ⊢ f a : Bot
~~~

Forgetting it rejects programs the declarative system accepts.

### Experiments to run with your AI

1. *"Delete the flip in the arrow case of `subtype` and rerun the two assertions."* **Predict first** whether reflexivity or transitivity notices.
2. *"Property-test that `join(s,t)` is a supertype of both and below every common supertype in the sample set."* Predict which pair exercises the meet.
3. *"Ask TypeScript, mypy and Java for the type of a conditional with two unrelated branches."* Predict: union, `object`, or error?

## Exam practice and answers

1. Why can transitivity not simply stay as a rule in the checker?
2. What is the join of `{x:Nat, y:Bool}` and `{x:Nat}`? Their meet?
3. What is the join of `{a:Nat} → Nat` and `{b:Nat} → Nat`?
4. Why does the algorithm still accept programs that used subsumption on a function position?

**Answers:** 1. The checker would have to search over all possible middle types. 2. Join `{x:Nat}`; meet `{x:Nat, y:Bool}`. 3. `{a:Nat, b:Nat} → Nat`: the parameter is the meet. 4. Inversion: a supertype of an arrow that is still an arrow only shrinks the parameter and grows the result, so checking the argument against the original arrow is at least as permissive.

**Questions to ask when reviewing AI-written subtype checkers:** Is there recursion on a guessed type? Do the arrow cases of join use meet? Is Bot handled at every elimination?
