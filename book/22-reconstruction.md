# Book 22. Reconstructing type information

## Unknowns and substitutions

Consider λf.λx.f x without parameter annotations. Give f and x fresh metavariables α and β and give the application result γ. Generate α = β → γ. A substitution is a finite mapping from unknowns to types, consistently applied to all occurrences. This equation implies (β → γ) → β → γ without deciding whether β or γ is Int, Bool, or another type.

A solver unknown is flexible. A variable introduced by a universal binder can instead be rigid while checking its body: checking a definition claimed to have type ∀A.A → A must not let unification decide A = Int. At a use of that definition, instantiation can introduce a new flexible unknown for A.

## Generating constraints

Infer a variable's type from the environment, assign a fresh unknown to an unannotated parameter, and infer an abstraction's body under the extended environment. For an application f x, infer S for f and T for x. Introduce U and emit S = T → U. For a conditional, require Bool for the guard and equal types for the two branches. A constraint remembers what uses of a shared binding require; it does not resolve the requirement by itself.

~~~text
Monomorphic inference pseudocode:

infer(App(f, x), env):
    (S, cs1) = infer(f, env)
    (T, cs2) = infer(x, env)
    U = fresh()
    return (U, cs1 + cs2 + [S = Arrow(T, U)])
~~~

## Unification and principality

Delete tautologies, decompose matched arrow constructors, and orient flexible-variable equations. For α = T, substitute T throughout the remaining equations and compose it into the accumulated answer. Reject unequal constructors. Reject α = T when α occurs properly inside T: α = α → Bool has no solution as a finite type. A graph implementation can share substitutions and avoid repeated copying; it still needs to compare constructors and run the relevant occurrence and scope checks.

A most general unifier is a solution of which every other solution is a substitution instance. In the simple reconstruction setting it yields a principal type: every successful type for that term is an instance of the principal one. Guessing Int for an unconstrained unknown may produce a valid type but throws away generality. Local annotations can constrain the intended interface, give better error locations, or supply information not inferable under the chosen rules. Principality is a result for particular type systems, not a promise about every language with inference.

A tiny executable solver illustrates only the unification phase. The example uses strings starting with ? for unknowns and two-element tuples for arrows; constants are other strings.

~~~python
def unify(equations):
    solution = {}
    todo = list(equations)

    def apply(t):
        if isinstance(t, tuple):
            return tuple(apply(part) for part in t)
        return apply(solution[t]) if t in solution else t

    def unknown(t):
        return isinstance(t, str) and t.startswith("?")

    def occurs(x, t):
        return x == t or (isinstance(t, tuple)
                          and any(occurs(x, part) for part in t))

    while todo:
        s, t = map(apply, todo.pop())
        if s == t:
            continue
        if unknown(t) and not unknown(s):
            s, t = t, s
        if unknown(s):
            if occurs(s, t):
                raise TypeError("would require an infinite type")
            solution[s] = t
        elif isinstance(s, tuple) and isinstance(t, tuple):
            todo.extend(zip(s, t))
        else:
            raise TypeError("different constructors")
    return {x: apply(t) for x, t in solution.items()}


assert unify([("?f", ("?x", "?r")), ("?x", "Bool")]) == {
    "?x": "Bool", "?f": ("Bool", "?r")
}
for impossible in [("?x", ("?x", "Bool")), ("Int", "Bool")]:
    try:
        unify([impossible])
    except TypeError:
        pass
    else:
        raise AssertionError("accepted an inconsistent equation")
~~~

## Generalization is not ordinary parameter passing

In an ML-style extension, infer the right-hand side of let, solve its constraints, then quantify only variables free in the resulting type but not in the resulting environment. Each occurrence of the binding can instantiate the quantified variables freshly. An ordinary lambda parameter remains monomorphic.

~~~text
ML-style illustration:

let id x = x in (id 42, id true)
~~~

The calls instantiate id independently to Int → Int and Bool → Bool. In λy. let f = λx.y in …, the type of y remains fixed across uses of f: it is free in the environment. The argument type can be generalized without generalizing the captured result type. Effects demand care: unrestricted generalization can make two uses of the same mutable cell disagree about what is stored. An ML-style value restriction rules out common forms of that error.

**Why:** Reconstruction removes redundant annotations without arbitrary guesses. **When:** Rely on it for predictable local code, but annotate interface intent and expressions that require features beyond the inference algorithm, such as higher-rank polymorphism.

## Exam practice

1. Infer the most general type of λf.λx.f (f x).
2. Why does λx.x x fail in this finite type system?
3. Can an ML-style polymorphic let always be translated to a monomorphic lambda application without changing typing?

**Answers:** 1. (A → A) → A → A: the inner result must match the outer input. 2. The occurrence check rejects X = X → Y. 3. No. The two calls to id above instantiate a let-bound scheme differently, but would have to agree on one monomorphic parameter type.
