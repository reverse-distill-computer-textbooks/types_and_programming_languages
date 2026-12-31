# Book 18. Case study: imperative objects

What do "object", "class", "inheritance" and `self` mean? This chapter rebuilds them from parts already studied: functions, records, references, subtyping and `fix`. Nothing new is added to the type system. After it you should be able to explain what each object-oriented mechanism buys, what it costs, and why `self` is delicate.

## 18.1 What is object-oriented programming?

Five ingredients: **multiple representations** behind one interface (dynamic dispatch); **encapsulation** of state; **subtyping** of interfaces; **inheritance** of implementation; and **open recursion** through `self`, where a method's call to another method can be redirected by a subclass.

The first contrast is with an abstract data type (Chapter 24): an ADT has one representation and many values; two objects with the same interface may be implemented completely differently.

## 18.2 Objects

An object is a record of functions that share hidden state:

~~~python
def new_counter():
    x = [1]                                  # the hidden cell
    return {"get": lambda: x[0],
            "inc": lambda: x.__setitem__(0, x[0] + 1)}

def inc3(c):
    c["inc"](); c["inc"](); c["inc"]()

c = new_counter()
inc3(c)
assert c["get"]() == 4
~~~

Type: `Counter = {get: Unit → Nat, inc: Unit → Unit}`. The state is not part of the type, so clients cannot depend on it.

## 18.3 Object generators

A function such as `newCounter : Unit → Counter` produces fresh objects with fresh state. That is a constructor.

## 18.4 Subtyping

A `ResetCounter` has `get`, `inc` and `reset`. By width subtyping `ResetCounter <: Counter`, so `inc3` accepts it unchanged. This is polymorphism without any declaration of kinship.

## 18.5 Grouping instance variables

Put all state in one record of references, the object's **representation** r: `{x = ref 1, backup = ref 1}`. Methods take it as a unit, which is what lets a subclass reuse them.

## 18.6 Simple classes

A **class** separates the method definitions from instance creation. It is a function from a representation to a method record:

~~~python
def counter_class(r):
    return {"get": lambda: r["x"],
            "inc": lambda: r.__setitem__("x", r["x"] + 1)}

def reset_class(r):
    parent = counter_class(r)
    return {**parent, "reset": lambda: r.__setitem__("x", 1)}
~~~

`new ResetCounter` is `reset_class({"x": 1})`. **Inheritance** is calling the parent's class on the same representation and copying its methods.

## 18.7 Adding instance variables

A subclass may need more state. The parent's class is applied to the **larger** record, which works by width subtyping: the parent sees only the fields it knows.

~~~python
def backup_class(r):
    parent = reset_class(r)
    return {**parent,
            "backup": lambda: r.__setitem__("saved", r["x"]),
            "reset": lambda: r.__setitem__("x", r["saved"])}   # override

o = backup_class({"x": 1, "saved": 1})
o["inc"](); o["backup"](); o["inc"](); o["reset"]()
assert o["get"]() == 2
~~~

## 18.8 Calling superclass methods

A new method may extend the old one rather than replace it: `super` is just the parent record.

~~~python
def logged_class(r):
    super_ = counter_class(r)
    def inc():
        r["log"] += 1
        super_["inc"]()
    return {**super_, "inc": inc}
~~~

## 18.9 Classes with self

Methods often call each other. If `inc` is defined as `set(get() + 1)` and a subclass overrides `set`, `inc` should use the new one. That means the class cannot refer to "my own methods" directly; it must receive them as a parameter, **self**, and the knot is tied at instance creation with `fix`.

## 18.10 Open recursion through self

The class abstracts over self; `fix` is applied only when the object is built, after all overrides are in place. That **open** recursion is late binding:

~~~python
def set_counter_class(r, self_):
    return {"get": lambda: r["x"],
            "set": lambda v: r.__setitem__("x", v),
            "inc": lambda: self_()["set"](self_()["get"]() + 1)}

def instr_class(r, self_):
    super_ = set_counter_class(r, self_)
    def set_(v):
        r["accesses"] += 1
        super_["set"](v)
    return {**super_, "set": set_, "accesses": lambda: r["accesses"]}

def new(cls, r):
    obj = {}
    obj.update(cls(r, lambda: obj))
    return obj

o = new(instr_class, {"x": 0, "accesses": 0})
o["inc"]()
assert o["accesses"]() == 1     # the inherited inc called the overriding set
~~~

## 18.11 Open recursion and evaluation order

`self` is passed as a **thunk** (`self_()`) rather than a value. In a call-by-value language `fix` applied to a function that immediately reads its argument would loop: it would need the finished object to build the object. The delay postpones the read until a method runs. It also exposes a real hazard: calling a method **during construction** may see a half-built object, the familiar virtual-call-in-constructor bug of C++ and Java.

## 18.12 A more efficient implementation

With thunked `fix`, the method record is rebuilt on each use of self. The fix is to allocate a **reference** to the method table first, give methods that reference, and fill it afterwards: the self pointer. `new` above does this with a mutable dictionary. For typing, the reference must be read-only (`Source`) for subclasses to be subtypes, since `Ref` is invariant (Chapter 15).

A further step builds the method table **once per class** and passes the representation at each call, which is the vtable of real implementations (developed with types in Chapter 27).

## 18.13 Recap

| mechanism | encoded as |
|---|---|
| object | record of functions closing over state |
| encapsulation | lexical scope |
| class | function from representation (and self) to methods |
| inheritance | reuse of the parent's record |
| super | the parent's record |
| late binding | self as parameter, tied by fix or a cell |

## 18.14 Notes

**When to use inheritance:** when subclasses must alter behavior that the parent invokes internally. **When not:** if you only need reuse, composition avoids the **fragile base class** problem: a parent that changes which methods call which silently changes subclass behavior. In the example, a parent `inc` that wrote `r["x"]` directly would make `accesses` report 0.

### Experiments to run with your AI

1. *"Change the parent's `inc` to assign the field directly. What happens to the instrumented counter?"* **Predict first.**
2. *"Call an overridable method from a constructor in Java and in C++."* Predict which calls the override and what it observes.
3. *"Rewrite these classes with composition."* Predict which behavior cannot be reproduced without the parent's cooperation.

## Exam practice and answers

1. Where is encapsulation enforced in this encoding?
2. Why does passing a larger representation to the parent class type-check?
3. Why is self delayed?
4. What is the difference between `super.m()` and `self.m()`?

**Answers:** 1. By scope: only the closures can name the state. 2. Width subtyping of records (with read and write through the same cells). 3. Under strict evaluation the fixed point would try to use the object while creating it and diverge. 4. `super` is statically the parent's method; `self` resolves to the final object's method, including overrides.

**Questions to ask when reviewing AI-written class hierarchies:** Which self-calls does a subclass depend on? Is anything virtual called during construction? Would a function or composition do?
