# Book 24. Existential types

You want to hand out a counter and keep the freedom to change how it is stored. Universal types say "this works for **every** type"; existential types say "there is **some** type here, and you may not know which". They are the typing rule for modules and abstract data types. After this chapter you should be able to pack and open a package and compare ADTs with objects.

## 24.1 Motivation

A value of type `{∃X, T}` is a pair of a hidden **witness type** S and a term of type `[X ↦ S]T`.

~~~text
Γ ⊢ t : [X ↦ U]T
-----------------------------------------
Γ ⊢ {*U, t} as {∃X, T}  :  {∃X, T}            (pack)

Γ ⊢ t1 : {∃X, T12}      Γ, X, x:T12 ⊢ t2 : T2      X not free in T2
--------------------------------------------------------------------
Γ ⊢ let {X, x} = t1 in t2 : T2                (open)

let {X, x} = ({*U, v} as T1) in t2  →  [X ↦ U][x ↦ v] t2
~~~

The annotation `as {∃X, T}` is required: the same pair could be packaged with different interfaces (which occurrences of U should become X?).

Who chooses the type? For `∀X. T` the **user** chooses. For `{∃X, T}` the **provider** chose, and the user must work for any choice.

## 24.2 Data abstraction with existentials

~~~text
counterADT = {*Nat, {new = 1, get = λi:Nat. i, inc = λi:Nat. succ i}}
             as {∃Counter, {new: Counter, get: Counter→Nat, inc: Counter→Counter}}

let {Counter, c} = counterADT in c.get (c.inc c.new)
~~~

Inside the body, `succ c.new` is a type error, although the witness is Nat: the checker knows only the abstract name X. So the implementation can be replaced by a record, without rechecking clients. Python can only ask politely:

~~~python
def counter_as_int():
    return {"new": 1, "get": lambda i: i, "inc": lambda i: i + 1}

def counter_as_record():
    return {"new": {"x": 1}, "get": lambda r: r["x"],
            "inc": lambda r: {"x": r["x"] + 1}}

def client(c):
    return c["get"](c["inc"](c["new"]))     # uses only the interface

assert client(counter_as_int()) == client(counter_as_record()) == 2
~~~

A client that wrote `c["new"] + 1` would run with one implementation and crash with the other; an existential type rejects it in both. This is **representation independence**.

Why the side condition "X not free in T2"? The result would mention a type that does not exist outside the `open`. A Counter value cannot escape its package's scope.

### Existential objects

The same type former gives objects, packaged the other way: each object hides **its own** representation:

~~~text
Counter = {∃X, {state: X, methods: {get: X→Nat, inc: X→X}}}
~~~

~~~python
def send_get(obj):
    state, methods = obj
    return methods["get"](state)

def send_inc(obj):
    state, methods = obj
    return (methods["inc"](state), methods)      # repackage

as_int = (1, {"get": lambda i: i, "inc": lambda i: i + 1})
as_list = ([0], {"get": len, "inc": lambda s: [*s, 0]})
assert [send_get(send_inc(o)) for o in (as_int, as_list)] == [2, 2]
~~~

Objects with different representations fit in one list. The price: a **binary** method (merge two sets) is awkward, because the two objects' hidden types may differ. An ADT shares one hidden type among all values, so `union : X → X → X` is easy.

| | ADT | existential object |
|---|---|---|
| implementations in one program | one per opened package | one per object |
| binary operations | natural | need extra interface |
| adding an implementation | a new module | just another object |
| seen in | ML modules, C opaque types | Rust `dyn Trait`, Go interfaces |

## 24.3 Encoding existentials

System F needs no new primitive: a package is a function that accepts a **polymorphic consumer**.

~~~text
{∃X, T}  =  ∀Y. (∀X. T → Y) → Y
{*U, t}  =  λY. λf:(∀X. T→Y). f [U] t
let {X, x} = p in t2  =  p [T2] (λX. λx:T. t2)
~~~

The consumer must be polymorphic in X, which is exactly "cannot depend on the witness"; Y is chosen before X is known, which is the escape condition.

~~~python
def pack(value):
    return lambda consumer: consumer(value)

package = pack(counter_as_record())
assert package(client) == 2
~~~

## 24.4 Notes

Mitchell and Plotkin's slogan: abstract types have existential type. **When to use:** module boundaries, heterogeneous collections behind an interface. **When not:** if clients need the representation or binary operations across implementations.

### Experiments to run with your AI

1. *"In Rust, return `impl Trait` from a function and try to use the concrete type outside."* **Predict first** the error.
2. *"Put two different `impl Trait` values in one `Vec`, then use `Box<dyn Trait>`."* Predict which corresponds to which column of the table.
3. *"Add a `merge` operation to the object-style counter."* Predict what you must add to the interface.

## Exam practice and answers

1. Why must `pack` carry an annotation?
2. Why can `open`'s result type not mention X?
3. Which style makes set union efficient, and why?
4. In the encoding, what stops a consumer from relying on the witness?

**Answers:** 1. The interface type cannot be recovered from the witness and term: many are consistent. 2. X is meaningful only inside the body. 3. An ADT: both arguments are known to share the representation. 4. It has type `∀X. T → Y`, so it must be typed without knowing X.

**Questions to ask when reviewing AI-written interfaces:** Does a client reach into the representation? Can two implementations be swapped with no client change? Does a binary operation assume both sides are the same class?
