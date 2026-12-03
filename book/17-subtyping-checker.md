# Book 17. A structural subtype checker in code

## Represent the syntax once

Keep the representation of types distinct from the representation of terms. Here strings name rigid base types or Top, tagged triples encode arrows, and tagged records hold field-to-type dictionaries. A Python implementation is used instead of the book’s ML. Assume well-formed finite types and unique labels; the parser or AST constructor should reject duplicate source labels before building a dictionary. Names of program variables are resolved by a separate environment.

## Decide subtyping by matching constructors

~~~python
def arrow(domain, codomain):
    return ("arrow", domain, codomain)

def record(**fields):
    return ("record", fields)

def is_tag(t, name):
    return isinstance(t, tuple) and t[0] == name

def subtype(s, t):
    if s == t or t == "Top":
        return True
    if is_tag(s, "arrow") and is_tag(t, "arrow"):
        return subtype(t[1], s[1]) and subtype(s[2], t[2])
    if is_tag(s, "record") and is_tag(t, "record"):
        actual, wanted = s[1], t[1]
        return all(k in actual and subtype(actual[k], ty)
                   for k, ty in wanted.items())
    return False

assert subtype(record(x="Nat", b="Bool"), record(x="Top"))
assert not subtype(record(x="Nat"), record(x="Bool"))
assert subtype(arrow("Top", "Nat"), arrow("Nat", "Top"))
assert not subtype(arrow("Nat", "Top"), arrow("Top", "Nat"))
assert not subtype(record(x="Nat"), record(missing="Nat"))
~~~

There is no general transitivity branch, and the loop ranges over the *target* fields. Going the other way accepts too few fields and rejects some valid wide records. **Why:** Subtyping is a local comparison, so callers can assign blame at a particular field or arrow position. **When:** Use this checker only for the finite, acyclic grammar. Open types, recursive graphs, Bottom and mutable fields need different cases.

## Integrate with syntax-directed typing

For this small language, a term is a tuple with a tag. Only the annotation on a lambda is supplied; the body drives the result. Application performs a subtyping check rather than an equality check. The result keeps the callee’s codomain and is not widened merely because the argument was wider than expected.

~~~python
def infer(term, env):
    tag, *args = term
    if tag == "var":
        return env[args[0]]
    if tag == "nat":
        return "Nat"
    if tag == "lam":
        x, domain, body = args
        return arrow(domain, infer(body, env | {x: domain}))
    if tag == "app":
        f, x = args
        ft, xt = infer(f, env), infer(x, env)
        if not is_tag(ft, "arrow") or not subtype(xt, ft[1]):
            raise TypeError("argument is incompatible with the callee")
        return ft[2]
    if tag == "record":
        return record(**{k: infer(v, env) for k, v in args[0].items()})
    if tag == "field":
        rec, label = args
        rt = infer(rec, env)
        if not is_tag(rt, "record") or label not in rt[1]:
            raise TypeError("field is not available")
        return rt[1][label]
    raise ValueError(f"unknown tag: {tag}")

project_x = ("lam", "r", record(x="Nat"), ("field", ("var", "r"), "x"))
wide = ("record", {"x": ("nat", 7), "extra": ("nat", 2)})
assert infer(("app", project_x, wide), {}) == "Nat"

try:
    infer(("app", project_x, ("record", {"y": ("nat", 7)})), {})
except TypeError:
    pass
else:
    raise AssertionError("checker accepted a missing required field")
~~~

Run the two blocks together. This is a type checker, not an evaluator. A production checker should preserve each AST node’s source span, distinguish unknown variables from subtype errors, and return a comparison path such as “argument → record field x” rather than a generic exception.

## Exam practice

1. Modify the checker to accept width but not depth. **Answer:** Replace recursive field comparison with exact equality in the target-field loop.
2. Why does checking the number of fields fail even on immutable records? **Answer:** Equal cardinality is neither necessary nor sufficient for matching labels.
3. What is inferred for the identity lambda annotated with Top? **Answer:** Top → Top; it cannot recover the argument’s more precise type without polymorphism.
