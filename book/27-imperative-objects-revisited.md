# Book 27. Case study: imperative objects, revisited

Chapter 18 built classes with open recursion but paid for it: the method table was rebuilt for each object, or each use of `self`. With bounded quantification available, the class can be built **once** and typed so that subclasses extend the representation. After this chapter you should be able to explain what a vtable is and why its type needs `X <: Representation`.

## Sharing one method table

The shape of the problem: methods need the instance state r and `self`. In Chapter 18, `class = λr. λself. {…}` closes over r, so every object needs its own method record. Flip the arguments so the table is independent of the instance:

~~~text
class = λself: Source (Rep → Counter). λr: Rep. {get = …, inc = λ_. (self r).set (succ ((self r).get unit))}
~~~

`self` is now a function from a representation to a method record. One reference cell per **class** is allocated and back-patched once; `new` only allocates fields.

~~~python
def counter_class(vtable):
    def get(r): return r["x"]
    def set_(r, v): r["x"] = v
    def inc(r): vtable["set"](r, vtable["get"](r) + 1)     # late bound, one table
    return {"get": get, "set": set_, "inc": inc}

def make_class(cls):
    table = {}
    table.update(cls(table))        # back-patch: done once per class
    return table

COUNTER = make_class(counter_class)
a, b = {"x": 0}, {"x": 10}
COUNTER["inc"](a); COUNTER["inc"](b)
assert (a["x"], b["x"]) == (1, 11)
~~~

## Why the types need a bound

A subclass stores more fields, so the parent's methods must accept **any representation that extends** the parent's:

~~~text
class = λR <: CounterRep. λself: Source (R → Counter). λr: R. {…}
~~~

The bound says the methods may read `r.x`; the variable R says they must pass the whole r, extra fields included, back to `self`. Plain subtyping would fail: `self` expects the subclass representation, and a parent holding only `CounterRep` could not call it. `Source` (read-only) is used so that the table's type is covariant; `Ref` would be invariant and block subclass tables.

~~~python
def instr_class(vtable):
    super_ = counter_class(vtable)
    def set_(r, v):
        r["accesses"] += 1
        super_["set"](r, v)
    return {**super_, "set": set_, "accesses": lambda r: r["accesses"]}

INSTR = make_class(instr_class)
obj = {"x": 0, "accesses": 0}
INSTR["inc"](obj)
assert (obj["x"], obj["accesses"]) == (1, 1)     # inherited inc saw the override
~~~

## Late-bound and superclass calls

`vtable["set"]` reaches the final class's method; `super_["set"]` is fixed to the parent's. Note what would break it: capturing `get = vtable["get"]` while the class is being built reads the table before it is filled (`KeyError`), the same construction-order hazard as Chapter 18.

## Object interface versus class implementation

Clients should see `get`, `set`, `inc`, not the representation. Pair a representation with its table and hide the representation (an existential, Chapter 24):

~~~python
def new(table, r):
    return {name: (lambda m: lambda *args: m(r, *args))(method) for name, method in table.items()}

c = new(INSTR, {"x": 5, "accesses": 0})
c["inc"]()
assert c["get"]() == 6
~~~

This `new` builds bound methods per object for convenience; real implementations pass the object as an argument at each call instead, which is exactly the table-plus-representation above.

**Exercise in the book:** this chapter is mostly one long construction, ending in an exercise that asks you to push it further. The questions below cover the ideas it tests.

### Experiments to run with your AI

1. *"Measure memory for a million objects with per-object method records versus a shared table."* **Predict first** the factor.
2. *"Print the vtable layout of a C++ class and its subclass."* Predict which entries are shared.
3. *"Type this in TypeScript with a generic `R extends CounterRep`, then remove the bound."* Predict the error.

## Exam practice and answers

1. What is shared per class and what per object?
2. Why must the representation be a type variable rather than the parent's record type?
3. Why is the table accessed through a read-only reference type?

**Answers:** 1. The method table per class; the field record per object. 2. So that inherited methods pass the full subclass representation to overriding methods. 3. To keep subtyping between table types; a writable reference is invariant.

**Questions to ask when reviewing AI-written object systems:** Are methods bound early or looked up late? Is anything read from the table during construction? Can a client reach the representation?
