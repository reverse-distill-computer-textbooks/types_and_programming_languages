# Book 18. Objects built from functions and private state

## What is the object mechanism buying?

Separate encapsulation, message dispatch, structural interfaces, and class inheritance. None logically implies the others: a closure can hide state without a class; two independently written classes can implement the same interface; sharing superclass code does not prove substitutability. **Why:** Separating the mechanisms tells you which one creates a particular coupling. **When:** Use a small capabilities interface when an otherwise unrelated client only needs one operation.

## Objects, generators and subtyping

Encode an object as a record of functions closing over one hidden store. A generator allocates a fresh store on every call. Adding a reset operation yields a wider record, which can still be passed to a client that only calls read. Hiding the cell rather than returning it lets the factory change representation later.

~~~python
def new_meter(initial):
    state = {"count": initial}

    def add(n):
        state["count"] += n

    return {"read": lambda: state["count"], "add": add}

first, second = new_meter(0), new_meter(10)
first["add"](3)
assert (first["read"](), second["read"]()) == (3, 10)
~~~

A type such as {read: Unit → Nat, add: Nat → Unit} describes method signatures, not all behavioral promises. For example, a different implementation could discard updates and satisfy those signatures while violating the expectations of a particular client.

## Group fields and separate classes from instances

A private record groups instance variables, making the shared representation explicit inside the implementation. A class can be modeled as a method-record generator parameterized by representation and, if required, by self. A subtype object exposes more capability through its final interface, while a subclass generator can extend the private record. In the extension, the base generator still needs access to the fields it reads. Extra fields may be hidden or exposed through methods; passing the entire writable record out to a client gives up control of its invariants.

## Add methods and call a superclass explicitly

To override a method, build a base record, then form an extended method record replacing selected entries. Save a reference to the base method table for explicit superclass calls. A super call selects that original implementation, while a self call selects the final object’s method. If the base implementation invokes other methods through self, those calls can still hit overrides.

## Tie self only after the method set is assembled

A method generator taking self is *open recursive*: the base implementation can call methods that the extension replaces. Build the final record and then wire the self reference. In a strict language the generator must not invoke self while constructing the method table; delay method bodies until the final object exists.

~~~python
def build_meter():
    state = {"count": 0}
    final = {}

    def base_set(n):
        state["count"] = n

    def bump():
        final["set"](state["count"] + 1)  # dynamic self call

    def even_set(n):
        base_set(n if n % 2 == 0 else n + 1)  # explicit base call

    final.update(read=lambda: state["count"], set=even_set, bump=bump)
    return final

meter = build_meter()
meter["bump"]()
assert meter["read"]() == 2
~~~

If bump used base_set directly it would produce 1. If even_set invoked final["set"] to delegate, it would recursively invoke itself. These two tempting rewrites demonstrate why the distinction matters.

## Account for allocation and dispatch costs

An encoding that rebuilds every method record on every message can be correct but slow. Allocate one self cell or table per instance and initialize it once, then reuse functions and method offsets where possible. Avoid sharing the self cell across instances. Real runtimes can share immutable class tables and store one table pointer plus private data per object. The semantic encoding shows what must be preserved; it does not dictate a concrete layout.

## Exam practice

1. Does a wider method record imply that its generator is a subclass? **Answer:** No. Structural compatibility says nothing about code reuse.
2. Why is reading self during construction dangerous? **Answer:** Its final methods may not be installed; delayed method bodies allow the recursive wiring to complete first.
3. In the example, can a caller use the result through only the read method’s interface? **Answer:** Yes, by forgetting other methods via immutable record width subtyping.
