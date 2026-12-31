# Book 19. Case study: Featherweight Java

Chapter 18 explained objects by encoding them. The other approach takes objects and classes as **primitive** and models a real language. Featherweight Java (FJ) keeps just enough of Java to study its type system on a page or two. After this chapter you should be able to distinguish nominal from structural typing and say what a safety theorem for Java-like casts can and cannot promise.

## 19.1 Introduction

A core calculus drops everything not needed for the question. FJ has no assignment, interfaces, overloading, static members, primitives or exceptions: a method body is a single `return expression`. What remains are five expression forms: variable, field access, method invocation, `new`, and cast. **Why so small?** Every extra feature multiplies proof cases and hides the interaction being studied. **The cost:** nothing is learned about the omitted features, especially mutation.

## 19.2 Overview

~~~text
class Pair extends Object {
  Object fst; Object snd;
  Pair(Object fst, Object snd) { super(); this.fst=fst; this.snd=snd; }
  Pair setfst(Object f) { return new Pair(f, this.snd); }
}
~~~

`setfst` returns a new object. A value is `new C(v1, …, vn)`: the class and field values are all there is to an object, so no store is needed.

## 19.3 Nominal and structural type systems

| | structural (Chapter 15) | nominal (Java, FJ) |
|---|---|---|
| identity of a type | its shape | its declared name |
| subtyping | computed from structure | declared with `extends` |
| recursive types | need machinery (Chapter 20) | free: names refer to names |
| run-time type test | needs extra tags | the class name is the tag |
| accidental compatibility | possible | impossible |
| combining separately written code | easy | needs declarations or adapters |

**When nominal fits:** types with invariants beyond their shape (`UserId` vs `OrderId`). **When structural fits:** data exchange and ad-hoc interfaces (TypeScript, Go interfaces, Python protocols).

## 19.4 Definitions

### Syntax

~~~text
CL ::= class C extends D { C̄ f̄; K M̄ }
M  ::= C m(C̄ x̄) { return t; }
t  ::= x | t.f | t.m(t̄) | new C(t̄) | (C) t
~~~

The **class table** CT maps names to declarations; `Object` is predefined. Subtyping is the reflexive, transitive closure of `extends`.

### Auxiliary definitions

`fields(C)` lists inherited fields first, then C's own. `mtype(m, C)` and `mbody(m, C)` look in C, then up the chain. An override must have **the same** parameter and return types.

~~~python
CT = {"A": ("Object", [], {}),
      "B": ("Object", [], {}),
      "Pair": ("Object", [("Object", "fst"), ("Object", "snd")],
               {"setfst": (["Object"], "Pair", ["f"],
                           ("new", "Pair", [("var", "f"), ("field", ("var", "this"), "snd")]))})}

def subclass(c, d):
    while c != d and c != "Object":
        c = CT[c][0]
    return c == d

def fields(c):
    return [] if c == "Object" else fields(CT[c][0]) + CT[c][1]

def method(m, c):
    while c != "Object":
        if m in CT[c][2]: return CT[c][2][m]
        c = CT[c][0]
    raise TypeError(f"no method {m}")

assert subclass("Pair", "Object") and not subclass("Object", "Pair")
~~~

### Evaluation

Field access selects the matching constructor argument. Invocation substitutes arguments for parameters and the receiver for `this` in the method body, found from the receiver's **run-time** class: that is dynamic dispatch. A cast `(D)(new C(v̄))` succeeds only if `C <: D`.

~~~python
def subst(t, env):
    match t:
        case ("var", x): return env.get(x, t)
        case ("field", r, f): return ("field", subst(r, env), f)
        case ("invoke", r, m, args): return ("invoke", subst(r, env), m, [subst(a, env) for a in args])
        case ("new", c, args): return ("new", c, [subst(a, env) for a in args])
        case ("cast", c, r): return ("cast", c, subst(r, env))

def evaluate(t):
    match t:
        case ("new", c, args): return ("new", c, [evaluate(a) for a in args])
        case ("field", r, f):
            _, c, values = evaluate(r)
            return values[[name for _, name in fields(c)].index(f)]
        case ("invoke", r, m, args):
            obj = evaluate(r)
            _, _, params, body = method(m, obj[1])
            env = {"this": obj, **dict(zip(params, map(evaluate, args)))}
            return evaluate(subst(body, env))
        case ("cast", d, r):
            obj = evaluate(r)
            if not subclass(obj[1], d): raise TypeError("cast failed")
            return obj

a, b = ("new", "A", []), ("new", "B", [])
pair = ("new", "Pair", [a, b])
assert evaluate(("field", ("invoke", pair, "setfst", [b]), "fst")) == b
assert evaluate(("cast", "A", ("field", pair, "fst"))) == a
~~~

### Typing

Field access has the declared field type. Invocation checks each argument is a subtype of the parameter type, and has the declared return type. `new C(t̄)` checks arguments against `fields(C)`. There is no subsumption rule: subtype checks are built into these places, as in Chapter 16.

Casts are typed by the relation between the static type S of the subject and the target D: **upcast** (S <: D), **downcast** (D <: S, D ≠ S), or **stupid cast** (unrelated). Java rejects stupid casts. FJ must accept them with a warning, because small-step evaluation can turn a legal program into one containing them: `(A)(Object)new B()` steps to `(A)new B()`. Without the rule, preservation would be false. That is a property of this proof style, a nice example of a formalization artifact.

## 19.5 Properties

- **Preservation:** a step keeps the term typed, possibly at a **smaller** type.
- **Progress:** a closed well-typed term is a value, can step, or is **stuck at a failing downcast**.

So the guarantee is: no missing field, no missing method; a bad cast is the only way to get stuck (Java throws `ClassCastException`). A program with only upcasts cannot.

~~~python
try:
    evaluate(("cast", "B", ("field", pair, "fst")))     # a type-correct downcast
except TypeError as error:
    assert "cast failed" in str(error)
else:
    raise AssertionError("must fail")
~~~

## 19.6 Encodings versus primitive objects

Encodings (Chapters 18, 27, 32) show what objects are made of and reuse existing theory, but the types become elaborate. Primitive objects (FJ) give direct rules and match programmers' intuition, but every feature needs new theory.

## 19.7 Notes

FJ was designed to study adding generics to Java, and has been reused to study many extensions.

### Experiments to run with your AI

1. *"Add an ill-typed-method-name check: write `type_of` for this FJ subset."* **Predict first** where subtype checks are needed.
2. *"Write Java code with an array store that type-checks and throws `ArrayStoreException`."* Predict why FJ cannot express it.
3. *"Show two Python Protocol classes that are accidentally compatible, then make them distinct."* Predict the technique.

## Exam practice and answers

1. Why does FJ need no store?
2. Which kind of cast can fail at run time?
3. Why does preservation allow the type to get smaller?
4. Give a reason nominal types make recursion easy.

**Answers:** 1. There is no assignment; object identity is unobservable. 2. A downcast (and a stupid cast, which only arises during reduction). 3. Substituting a subclass argument for a parameter gives a more precise static type. 4. A class name can be used inside its own declaration without unfolding any type.

**Questions to ask when reviewing AI-written OO code:** Is each cast justified? Does an override keep the contract, not only the signature? Is compatibility intended or accidental?
