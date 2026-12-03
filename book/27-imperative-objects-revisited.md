# Book 27. Sharing imperative method tables

## Move state out of the method closures

A closure-based object is easy to explain: allocate references for its state and make one closure per method, each capturing those references. That can build the same table of method code repeatedly. A different encoding stores the mutable representation per instance and shares a class-level table whose methods take the receiver explicitly. A call becomes “look up this method in the receiver's table, then pass that receiver.”

**Why:** Sharing puts one table of behaviors behind many independent objects. **When:** The split is useful when many objects share code or when explaining dispatch tables and instance layout. For a small library without open extension, direct closures may be clearer. This model illustrates an implementation technique, not an allocation guarantee about any compiler.

## Tie self and the representation to their actual types

Use original example objects for a packet meter. Write `Rep = {packets: Ref Nat}`, and arrange for a method table to include an operation `add : Self → Nat → Unit` and an accessor. The exact self type may contain more representation fields or more methods in another class. An inherited method should be written polymorphically over an admissible representation and a compatible self/dispatch type: it needs the packet-state and operation interfaces, not a promise that every receiver is exactly a base object. Bounded abstraction expresses this requirement and preserves the more specific receiver type. Concretely, one can use separate bounded knobs: an immutable record of accessible references and a record of operations that accept that same representation.

A writable cell of integers is not a subtype of a writable cell of arbitrary values. Adding an extra field `dropped: Ref Nat` can give width subtyping between the *records*, without changing the type of the existing cell `packets`. Keep this distinction separate from function parameter variance. A table specialized to the extended representation is not automatically a subtype of a table that promised to accept every base receiver. Instantiate the inherited implementation at the actual receiver type when assembling the subclass table; do not try to coerce a function that demands more state into one that promises less.

## Keep late-bound and superclass calls straight

Suppose `add_two` invokes `add` through self twice. An instrumented meter overrides `add` to update an audit count as well as the packet count. Using self in the inherited `add_two` then invokes the override twice. A deliberate superclass call, by contrast, chooses the base implementation while passing the same receiver with its actual compatible representation. Choosing the right table and choosing the right receiver are separate decisions.

~~~python
# Executable illustration of the allocation and dispatch model, not a static checker.
def base_add(self, n):
    self["packets"] += n

def add_two(self):
    self["methods"]["add"](self, 1)
    self["methods"]["add"](self, 1)

def audited_add(self, n):
    base_add(self, n)  # explicit superclass call on the same receiver
    self["audit"] += 1

def new_meter(table):
    return {"packets": 0, "audit": 0, "methods": table}

audited = {"add": audited_add, "add_two": add_two}
left, right = new_meter(audited), new_meter(audited)
left["methods"]["add_two"](left)
assert (left["packets"], left["audit"]) == (2, 2)
assert (right["packets"], right["audit"]) == (0, 0)
assert left["methods"] is right["methods"]
~~~

Do not mutate the shared table in an individual object to implement an override. Assemble the subclass table separately, then use it for that subclass's instances. No method need run while the receiver's state and table are being initialized.

## Separate subclass implementation from the public object interface

Two meter implementations can expose the same operations without exposing the same fields. A bounded existential is one way to package a hidden representation with its operations, enforcing that eliminating the package cannot confuse the state of one implementation with that of another. If the public interface simply wraps a table-and-state pair, clients need not manipulate the application of the inherited generics directly. These are two uses of quantification: universal abstraction for reusable class implementation, existential abstraction for a hidden implementation choice. Neither requires that subclassing, structural subtyping, and code inheritance be interchangeable.

## Exam practice

1. Why does base `add_two` call the overridden `add` in the example? **Answer:** It consults the actual receiver's table for each add instead of naming base_add directly.
2. What can be shared between instances, and what must not be shared accidentally? **Answer:** The method table can be shared; mutable per-instance fields must be independently allocated.
3. Would passing a bare base receiver to an override that increments audit be safe? **Answer:** No. The override needs extra representation. Assemble its table for compatible receivers and hide that detail behind a public interface.
