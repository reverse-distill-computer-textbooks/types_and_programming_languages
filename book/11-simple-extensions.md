# Book 11. Extend the core without losing the rules

Use this chapter as a design checklist. For each new feature, distinguish syntax, values, evaluation, and typing. Most features require an introduction form and an elimination form; some merely translate into constructions that already exist.

## 11.1 Base types

A base type represents values whose structure the core calculus does not expose directly, such as `Int` or `String`. Specify the type and evaluation behavior of primitives separately. For checked integer division, decide whether division by zero returns an error, signals an exception, or lies outside the model; otherwise a well-typed primitive call could be stuck.

## 11.2 Unit as meaningful absence of data

`Unit` has one canonical value, `unit`. A function returning `Unit` signals that no informative result is returned; it may still effect state when effects exist. Unit differs from an empty type, whose values cannot be constructed, and from a zero-field computation that need not return at all.

## 11.3 Sequence and wildcard binders

In a left-to-right call-by-value core, `s; t` with `s : Unit` can elaborate to `(λunused:Unit.t) s` when the generated name is fresh. The evaluator must finish `s` before running `t`; call by name would omit an unused argument. A wildcard binder still consumes one argument but introduces no usable source name.

## 11.4 Ascribe a type at a boundary

The surface term `t as T` checks that `t` has the specified type `T` in this core; it evaluates like `t`. It is a compile-time boundary, not a runtime conversion. A diagnostic can point at the ascription rather than a later failing operation.

## 11.5 Name an intermediate result

A nonrecursive, monomorphic `let x = s in t` checks `s : A`, then checks `t` under `x:A`. Its call-by-value evaluation first computes `s`. Translation to `(λx:A.t) s` depends on being able to determine `A` for the generated annotation. A polymorphic let that generalizes its binding does not have the same typing rule as this lambda expansion.

## 11.6 Pairs and projections

The introduction rule for `(s,t) : A × B` requires `s:A` and `t:B`. The eliminators `fst` and `snd` pick an already evaluated component in a strict semantics. Thus `fst (0, s)` is not a license to skip evaluating `s`.

## 11.7 Tuple positions scale products

Tuples extend products to more positions. If tuples elaborate to nested pairs, pick one association and translate projections consistently. In a right-nested 3-tuple, the middle component is selected by `fst (snd triple)`.

## 11.8 Records give positions names

Records use labels, so `sensor.reading` says more than a numeric projection. Require unique field labels and choose a field evaluation order if effects are possible. Having additional fields does not automatically create a subtype relation; that rule is introduced later.

## 11.9 A sum needs a choice of side

`inl(s) : A + B` provides an `A` witness; the type of the unused side may need annotation. Case analysis binds the chosen payload and checks that both arms return the same type. A sum differs from a pair by supplying one alternative, not two components.

## 11.10 Variants give alternatives labels

A labeled variant extends sums. For example, a `Reading` type might have `data : Nat` and `unavailable : Unit`. A case covering only `data` is incomplete regardless of which constructor a specific test happens to produce. This example translates tagged alternatives to Python; Python itself does not enforce exhaustiveness statically:

~~~python
def render(sample):
    match sample:
        case ("data", n):
            return f"{n} units"
        case ("unavailable", None):
            return "missing"
        case _:
            raise ValueError("not a Reading")

assert render(("data", 7)) == "7 units"
assert render(("unavailable", None)) == "missing"
~~~

## 11.11 Add a typed fixed point deliberately

`fix f : A` requires `f : A → A`. For a value `λx:A.t`, a direct unfolding rule replaces `x` with `fix (λx:A.t)` in `t`; it does not first evaluate that recursive argument to a value. This distinction lets a useful recursive function produce a lambda, rather than forcing an infinite strict call before reaching the body. It also admits divergence, such as `fix (λx:Nat.x)`.

## 11.12 Homogeneous lists

`nil[A]` represents an empty list with an explicit element type; `cons` combines an `A` with a `List A`. A typed nonempty case or an option-returning head avoids getting stuck on empty input. If a calculus instead has partial `head`, specify its behavior on `nil` and revise the safety statement accordingly.

**Why:** A predictable core is easier to prove correct than a large surface language. **When:** Desugar a feature when the translation preserves typing, scope and evaluation order; extend the core when those properties cannot be recovered with the old constructs.

## Exam practice

1. Why does call by name invalidate the proposed sequencing translation?
2. Give the type of `{name="A", reading=0}.reading`.
3. Why does typing `fix (λx:Nat.x)` not contradict normalization of the previous core?

**Answers:** 1. The ignored argument might not be evaluated. 2. `Nat`, by the field-projection rule. 3. The previous normalization theorem did not include a fixed-point operator.
