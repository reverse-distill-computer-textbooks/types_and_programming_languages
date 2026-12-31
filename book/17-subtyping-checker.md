# Book 17. Implementing subtyping

This chapter assembles Chapter 16's algorithm into a checker for records, functions and conditionals. The work is small; the value is seeing that exactly three places change relative to Chapter 10: application, projection and the conditional.

## 17.1 Syntax

~~~python
TOP = "Top"
def arrow(a, b): return ("->", a, b)
def record(**fields): return ("rec", tuple(sorted(fields.items())))
# Terms: ("var", x) ("lam", x, T, body) ("app", f, a) ("record", {l: t})
#        ("proj", t, l) ("true",) ("false",) ("if", c, a, b)
~~~

Record types store fields sorted, so permutation costs nothing: equal record types are equal values.

## 17.2 Subtyping

~~~python
def subtype(s, t):
    if s == t or t == TOP:
        return True
    match s, t:
        case ("->", s1, s2), ("->", t1, t2):
            return subtype(t1, s1) and subtype(s2, t2)
        case ("rec", fs), ("rec", ft):
            have = dict(fs)
            return all(l in have and subtype(have[l], ty) for l, ty in ft)
    return False
~~~

The book's version looks up each target label in the source list, which is quadratic in the number of fields; a dictionary makes it linear. Large compilers also **cache** subtype results, because the same pairs recur.

## 17.3 Typing

~~~python
def join(s, t):
    if subtype(s, t): return t
    if subtype(t, s): return s
    match s, t:
        case ("rec", fs), ("rec", ft):
            a, b = dict(fs), dict(ft)
            return record(**{l: join(a[l], b[l]) for l in a.keys() & b.keys()})
    return TOP        # arrows would need meet (chapter 16); Top is safe, not minimal

def type_of(t, ctx=None):
    ctx = ctx or {}
    match t:
        case ("var", x): return ctx[x]
        case ("lam", x, ty, body):
            return arrow(ty, type_of(body, {**ctx, x: ty}))
        case ("app", f, a):
            ft, at = type_of(f, ctx), type_of(a, ctx)
            if ft[0] != "->": raise TypeError("applying a non-function")
            if not subtype(at, ft[1]):
                raise TypeError(f"argument {at} is not a subtype of {ft[1]}")
            return ft[2]
        case ("record", fields):
            return record(**{l: type_of(v, ctx) for l, v in fields.items()})
        case ("proj", r, label):
            rt = type_of(r, ctx)
            if rt[0] != "rec" or label not in dict(rt[1]):
                raise TypeError(f"no field {label} in {rt}")
            return dict(rt[1])[label]
        case ("true",) | ("false",): return "Bool"
        case ("if", c, a, b):
            if not subtype(type_of(c, ctx), "Bool"): raise TypeError("guard")
            return join(type_of(a, ctx), type_of(b, ctx))

get_x = ("lam", "r", record(x="Bool"), ("proj", ("var", "r"), "x"))
big = ("record", {"x": ("true",), "y": ("false",)})
assert type_of(("app", get_x, big)) == "Bool"
mixed = ("if", ("true",), big, ("record", {"x": ("false",), "z": ("true",)}))
assert type_of(mixed) == record(x="Bool")
try:
    type_of(("proj", mixed, "y"))
except TypeError as error:
    assert "no field y" in str(error)
else:
    raise AssertionError("y should be gone")
~~~

The last test shows subsumption's price: after the join, field `y` is statically gone even though the branch that runs has it.

### Where this differs from a production checker

- **Messages:** "not a subtype" for two large records is useless. Return the **path** of the first failing component.
- **Coercions:** to compile with coercion semantics, `subtype` returns a conversion function instead of a boolean.

~~~python
def coerce(s, t):
    """A function converting an s value into a t value, for records represented as dicts."""
    if s == t: return lambda v: v
    if t == TOP: return lambda v: v
    match s, t:
        case ("rec", fs), ("rec", ft):
            have = dict(fs)
            parts = {l: coerce(have[l], ty) for l, ty in ft}
            return lambda v: {l: f(v[l]) for l, f in parts.items()}
        case ("->", s1, s2), ("->", t1, t2):
            arg, res = coerce(t1, s1), coerce(s2, t2)
            return lambda f: (lambda x: res(f(arg(x))))

narrow = coerce(record(x="Bool", y="Bool"), record(x="Bool"))
assert narrow({"x": True, "y": False}) == {"x": True}
~~~

The function case shows contravariance as code: convert the argument **inward**, the result outward.

### Experiments to run with your AI

1. *"Make `subtype` return the failing field path, e.g. `.addr.zip`."* **Predict first** how the arrow case should describe a parameter failure.
2. *"Benchmark this subtype check on records with 500 fields, with and without the dictionary."* Predict the ratio.
3. *"Wrap a function in `coerce` 10,000 times and call it."* Predict what fails: this is a real cost of coercion semantics.

## Exam practice and answers

1. Which three typing cases differ from the simply typed checker?
2. Why is returning `Top` for the join of two arrows safe but incomplete?
3. Why does `coerce` for functions convert the argument from t1 to s1?

**Answers:** 1. Application (subtype instead of equality), projection (new with records) and the conditional (join). 2. Top is a common supertype, so no unsafe use is permitted, but a smaller arrow exists and programs calling the result are rejected. 3. The caller supplies a t1; the wrapped function expects an s1.

**Questions to ask when reviewing AI-written subtyping code:** Is equality used anywhere subtyping is required, or the reverse? Are the arguments to `subtype` in the right order? What type does the conditional report?
