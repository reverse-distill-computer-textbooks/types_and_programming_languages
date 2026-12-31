# Book 21. Metatheory of recursive types

Equi-recursive types stand for infinite trees. To compare two of them a checker must reason about something infinite in finite time. The tool is **coinduction**: instead of building a proof from axioms upward, assume the goal and check that nothing contradicts it. After this chapter you should be able to run the membership-checking algorithm by hand and explain why it terminates.

## 21.1 Induction and coinduction

A set of rules defines a **generating function** F: given a set X of judgments, F(X) is everything derivable in one step from X. F is monotone (more premises never give fewer conclusions).

- X is **F-closed** if F(X) ⊆ X; **F-consistent** if X ⊆ F(X).
- The **least fixed point** μF is the intersection of all closed sets: what has a **finite** derivation.
- The **greatest fixed point** νF is the union of all consistent sets: what is **never refuted**, including things that justify themselves in a circle.

Each gives a proof principle. **Induction:** if X is closed then μF ⊆ X. **Coinduction:** if X is consistent then X ⊆ νF. So to show a judgment is in νF, exhibit a consistent set containing it.

~~~python
def gfp(universe, support):
    """support(x): premises needed for x, or None if no rule concludes x."""
    keep = {x for x in universe if support(x) is not None}
    while True:
        smaller = {x for x in keep if support(x) <= keep}
        if smaller == keep:
            return keep
        keep = smaller

def lfp(universe, support):
    have = set()
    while True:
        more = {x for x in universe if support(x) is not None and support(x) <= have}
        if more == have:
            return have
        have = more

rules = {"a": set(), "b": {"c"}, "c": {"b"}, "d": {"e"}}
assert lfp("abcde", rules.get) == {"a"}
assert gfp("abcde", rules.get) == {"a", "b", "c"}
~~~

b and c support each other: excluded inductively, included coinductively. d depends on the unsupported e and is excluded by both.

## 21.2 Finite and infinite types

Model a type as a **tree**: a function from paths to constructors (`→`, `×`, `Top`). Finite types are the least fixed point of the type grammar; allowing infinite trees is the greatest.

## 21.3 Subtyping

Subtyping of infinite types is νS for

~~~text
(T, Top)          always
(S1×S2, T1×T2)    needs (S1,T1), (S2,T2)
(S1→S2, T1→T2)    needs (T1,S1), (S2,T2)
~~~

The inductive reading would reject any pair of infinite types, having no finite derivation.

## 21.4 A digression on transitivity

For an inductive relation one can simply add the transitivity rule. **Coinductively one cannot**: with a transitivity rule in the generating function, every pair (S, T) is justified by (S, U) and (U, T) with U = Top, going on forever, so νF becomes everything. Transitivity must instead be **proved** as a property of the greatest fixed point of the other rules.

## 21.5 Membership checking

A rule system is **invertible** if each judgment has at most one set of premises: `support(x)`. Then checking is a graph search that assumes what it is currently checking:

~~~python
def member(goal, support, assumed=frozenset()):
    if goal in assumed:
        return True
    premises = support(goal)
    if premises is None:
        return False
    assumed = assumed | {goal}
    return all(member(p, support, assumed) for p in premises)

assert member("b", rules.get) and not member("d", rules.get)
~~~

Returning true on a repeated goal is precisely the coinductive step. It terminates when only finitely many goals are reachable.

## 21.6 More efficient algorithms

The version above forgets what sibling branches assumed, and can take exponential time. **Threading** the assumption set through, so each branch starts from what the previous one collected, visits each goal once:

~~~python
def member_fast(goal, support, assumed):
    """Return the grown assumption set, or None on failure."""
    if goal in assumed:
        return assumed
    premises = support(goal)
    if premises is None:
        return None
    assumed = assumed | {goal}
    for p in premises:
        assumed = member_fast(p, support, assumed)
        if assumed is None:
            return None
    return assumed

assert member_fast("b", rules.get, frozenset()) == {"b", "c"}
~~~

Care: after a failure, assumptions collected on the failed path must be discarded. Returning `None` does that. A cache that keeps them is a classic unsoundness bug in real type checkers.

## 21.7 Regular trees

Not every infinite tree can be handled. A tree is **regular** if it has finitely many **distinct subtrees**. Trees written with μ are regular, so the reachable goals are finite and the search terminates.

## 21.8 μ-types

A finite notation: `μX. T`, required to be **contractive** (no `μX. X` or `μX. μY. X`, which denote no tree). Subtyping on μ-types unfolds either side when its head is μ.

~~~python
TOP = "Top"
def subst(t, name, value):
    match t:
        case ("var", x): return value if x == name else t
        case ("mu", x, body): return t if x == name else ("mu", x, subst(body, name, value))
        case ("->" | "*", a, b): return (t[0], subst(a, name, value), subst(b, name, value))
        case _: return t

def premises(pair):
    s, t = pair
    if t == TOP: return []
    if s[0] == "mu": return [(subst(s[2], s[1], s), t)]
    if t[0] == "mu": return [(s, subst(t[2], t[1], t))]
    if s == t and isinstance(s, str): return []
    if s[0] == t[0] == "*": return [(s[1], t[1]), (s[2], t[2])]
    if s[0] == t[0] == "->": return [(t[1], s[1]), (s[2], t[2])]
    return None

S = ("mu", "X", ("*", "Nat", ("var", "X")))
T = ("mu", "Y", ("*", "Top", ("*", "Top", ("var", "Y"))))
assert member((S, T), premises)
assert not member((T, S), premises)
~~~

S and T unfold at different periods, yet the search closes the loop.

## 21.9 Counting subexpressions

Termination needs a finite bound on the goals. All types met are among the **subexpressions** of the two inputs, defined "top-down" (unfold first, then take parts), which matches the algorithm. A "bottom-up" definition (parts of the body, then substitute) is obviously finite; the proof shows the first set is contained in the second. So the number of goals is at most the product of the two sizes.

## 21.10 An exponential algorithm

The threading-free `member` is the textbook algorithm of Amadio and Cardelli. Each branch of a `×` or `→` repeats work its sibling already did, and nesting multiplies it: exponential in the worst case, against roughly quadratic for the threaded version.

## 21.11 Subtyping iso-recursive types

With explicit fold/unfold, use the **Amber rule**: to show `μX.S <: μY.T`, assume `X <: Y` and show `S <: T`.

~~~text
Σ, X<:Y ⊢ S <: T   gives   Σ ⊢ μX.S <: μY.T
~~~

Cheaper and simpler than equi-recursive comparison, but relates fewer types: the two above with different periods are not related.

## 21.12 Notes

**When this matters in practice:** structural type checkers (TypeScript) use assumption sets with a depth limit, so a very deep or "expanding" recursive type may be accepted or rejected by the limit, not the theory.

### Experiments to run with your AI

1. *"Add the transitivity rule to the coinductive definition and show `(Nat, Nat → Nat)` becomes provable."* **Predict first** the middle type.
2. *"Count calls to `member` and `member_fast` on a family of nested product types of depth n."* Predict the growth of each.
3. *"Make `member_fast` keep assumptions after failure and find a wrong answer."* Predict what structure the failing example needs (a disjunction).

## Exam practice and answers

1. What are μF and νF for the single rule "x needs x"?
2. Why is `μX. X` excluded?
3. Why does "goal already assumed" mean success rather than failure?
4. Why does regularity guarantee termination?

**Answers:** 1. μF is empty; νF is {x}. 2. Unfolding it gives itself and never produces a constructor, so it describes no tree. 3. We seek membership in the greatest fixed point: a cycle with no failing obligation is a consistent set. 4. Only finitely many distinct subtrees exist, so only finitely many pairs can be generated before one repeats.

**Questions to ask when reviewing AI-written recursive comparisons:** Is there an assumption set? Is it rolled back on failure? Are non-contractive types rejected first?
