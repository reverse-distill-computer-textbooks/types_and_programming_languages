# Book 32. Case study: purely functional objects

Chapters 18 and 27 modeled objects with mutable state. Here methods return **new** objects instead, which puts the difficulty entirely in the types: an update method must return "the same kind of object as me", even in a subclass. After this chapter you should be able to explain the "self type" problem and how bounds on operators solve it.

## 32.1 Simple objects

An object hides its representation behind an existential (Chapter 24):

~~~text
Counter = {∃X, {state: X, methods: {get: X → Nat, inc: X → X}}}
~~~

Writing the interface as an operator `CounterM = λR. {get: R→Nat, inc: R→R}` gives `Object M = {∃X, {state: X, methods: M X}}` for any interface M.

~~~python
def make(state, methods):
    return {"state": state, "methods": methods}

counter_methods = {"get": lambda s: s["x"], "inc": lambda s: {**s, "x": s["x"] + 1}}
c = make({"x": 1}, counter_methods)
~~~

## 32.2 Subtyping

`ResetCounterM <: CounterM` pointwise (Chapter 31), and the existential is covariant in M, so `Object ResetCounterM <: Object CounterM`.

## 32.3 Bounded quantification

A function that updates an object and returns the **same interface** needs a bound:

~~~text
sendinc : ∀M <: CounterM. Object M → Object M
~~~

With a plain `Object CounterM → Object CounterM`, a reset counter would come back without `reset`.

## 32.4 Interface types

`Object` is an operator from interfaces to object types, `Object = λM. {∃X, {state: X, methods: M X}}`, and `Counter = Object CounterM`. One definition serves all objects.

## 32.5 Sending messages to objects

To call a method: open the package, apply the method to the state, and, if the result is a new state, **repackage** it with the same methods. A getter returns the value directly, since it mentions no X.

~~~python
def send_get(obj):
    return obj["methods"]["get"](obj["state"])

def send_inc(obj):
    return make(obj["methods"]["inc"](obj["state"]), obj["methods"])

assert send_get(send_inc(c)) == 2 and send_get(c) == 1      # the old object is unchanged
~~~

The repackaging cannot be skipped: the raw new state has the hidden type X and may not leave the `open`.

## 32.6 Simple classes

A class is a record of methods written against **any** representation that contains what it needs. It is polymorphic in R with a bound: `counterClass : ∀R <: CounterRep. CounterM R`, plus, for methods that update, a way to write the new field **back into an R**.

## 32.7 Polymorphic update

Here simple records fail. `λR <: {x: Nat}. λr:R. {x = succ r.x}` has type `{x: Nat}`, not R: the extra fields are lost. Record **update** `r ← x = v` cannot be typed by subtyping alone, because depth subtyping allows R's `x` to be a proper subtype of Nat.

The fix is to mark fields that may be updated as **invariant** (`#x`) and add a typed update operator that preserves R. In a language the same thing is `dataclasses.replace`, Rust's `..old` syntax, or JavaScript spread:

~~~python
def lossy_inc(s):
    return {"x": s["x"] + 1}                     # forgets other fields

def keeping_inc(s):
    return {**s, "x": s["x"] + 1}                # polymorphic update

sub_state = {"x": 1, "saved": 9}
assert "saved" not in lossy_inc(sub_state)
assert keeping_inc(sub_state) == {"x": 2, "saved": 9}
~~~

## 32.8 Adding instance variables

A subclass with more state instantiates the parent at its **larger** representation; the parent's updates preserve the new fields.

~~~python
reset_methods = {**counter_methods, "reset": lambda s: {**s, "x": s["saved"]},
                 "backup": lambda s: {**s, "saved": s["x"]}}
r = make({"x": 5, "saved": 0}, reset_methods)
r = send_inc(r)                                   # inherited inc keeps `saved`
assert r["state"] == {"x": 6, "saved": 0}
~~~

## 32.9 Classes with self

For open recursion a class also takes `self : Unit → M R` and calls methods through it; `fix` ties the knot when the object is created, as in Chapter 18. In the functional setting, `self` methods receive the current state as an argument, so a method always sees the newest one:

~~~python
def cls(self_):
    return {"get": lambda s: s["x"],
            "set": lambda s, v: {**s, "x": v},
            "inc": lambda s: self_()["set"](s, self_()["get"](s) + 1)}

def capped(self_):
    parent = cls(self_)
    return {**parent, "set": lambda s, v: parent["set"](s, min(v, 3))}

def build(c):
    table = {}
    table.update(c(lambda: table))
    return table

m = build(capped)
s = {"x": 2}
assert m["inc"](m["inc"](s))["x"] == 3            # inherited inc used the override
~~~

## 32.10 Notes

The development is due to Pierce and Turner and others. It shows how much type machinery (existentials, operators, bounds, invariant fields) "return my own type" requires, which is why many languages build in a **self type** (`Self` in Rust, `this` types in TypeScript).

### Experiments to run with your AI

1. *"Write a fluent builder base class in Java and subclass it."* **Predict first** where the chain loses the subclass type, then ask for the recursive-generic fix.
2. *"Do the same with `typing.Self` in Python and run mypy."* Predict the difference.
3. *"Implement `merge(other)` in this object encoding."* Predict why it cannot use the other object's state.

## Exam practice and answers

1. Why must `send_inc` repackage?
2. What is lost by `lossy_inc`, and why can plain subtyping not express the right type?
3. Why is the old object unchanged after `send_inc`?
4. What does the bound `M <: CounterM` give over using `CounterM` directly?

**Answers:** 1. The new state has the hidden type and cannot escape without its methods. 2. All extra fields; the result must be typed as the input's R, and building a fresh record only yields `{x: Nat}`. 3. Update creates a new state value; nothing is mutated. 4. The result keeps the caller's full interface.

**Questions to ask when reviewing AI-written immutable updates:** Are all fields carried over, including ones added by subclasses? Does a chained method return the precise type? Is shared nested data mutated through a shallow copy?
