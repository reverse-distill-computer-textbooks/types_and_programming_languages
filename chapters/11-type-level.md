# 11. Bounds, kinds and type-level functions

## 1. Bounded polymorphism

A universal parameter can be restricted by a bound, such as ∀A <: Named.T. Within the function, the bound justifies operations on A while preserving its specific type for clients.

~~~typescript
function keep<T extends {name: string}>(x: T): T {
    console.log(x.name);
    return x;
}
const item = keep({name: "motor", rpm: 1200});
console.log(item.rpm);
~~~

**Why:** Unbounded parametric code cannot assume specific operations. **When:** Use constrained generics when code needs an interface but should retain the concrete argument type. This is an analogy to bounded quantification, not an equivalence to every TypeScript rule.

## 2. Kinds

Kinds classify types and type constructors. If * denotes ordinary inhabited-or-uninhabited value types, then List has kind *→*. Applying List to Int yields a type of kind *. Applying Int to Bool is ill-kinded.

~~~haskell
-- GHCi
-- :kind Maybe
-- Maybe :: Type -> Type
-- :kind Maybe Int
-- Maybe Int :: Type
~~~

**Why:** Type-level application needs well-formedness checks too. **When:** Use kind checking when type constructors are abstracted over or combined.

## 3. Type operators

A type-level function maps types to types. For example, λA:*.A×A maps Int to Int×Int. Distinguish term-level evaluation from type-level reduction. Higher-order type operators and bounded quantification combine into richer calculi, often with more difficult subtyping and checking problems.

~~~haskell
type Pair a = (a, a)
duplicate :: a -> Pair a
duplicate x = (x, x)
~~~

**Why:** Repeated type patterns benefit from abstraction just as repeated expressions do. **When:** Use type aliases and higher-kinded abstractions to make reusable interfaces.

## Exam practice

1. Give the kind of a constructor taking two ordinary types and producing one.
2. Why does keeping a generic parameter rather than returning its upper bound preserve information?

**Answers:** 1. *→*→*. 2. The caller retains additional operations and fields of the concrete type.
