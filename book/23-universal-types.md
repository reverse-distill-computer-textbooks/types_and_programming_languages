# Book 23. Universal types and System F

## What it means to work at every type

A single annotated function λx:Int.x does not work directly at Bool. Rather than making dynamic type tests, express the guarantee that one implementation works uniformly at every chosen type. In System F, the type ∀A.T binds A in T, the term ΛA.t abstracts over a type, and t[S] supplies a type argument. This is *parametric* polymorphism. It is not subtyping, which gives one value a wider usable interface, nor overloading, which may choose different implementations for different types.

## Introducing, eliminating, and using a universal

If t has type T with A as a type variable in scope, then ΛA.t has type ∀A.T. From f : ∀A.T, the term f[S] has T[A := S]. Annotated System F makes the instantiation explicit, so checking can follow syntax: check a type argument is well formed, then compute the substituted result. Reduction at a type application substitutes into the term's annotations and type arguments, as well as into its resulting type.

~~~text
System F derivation sketch:

dup = ΛA. λx:A. λk:(A → A → Bool). k x x
dup : ∀A. A → (A → A → Bool) → Bool
dup[Bool] : Bool → (Bool → Bool → Bool) → Bool
dup[Bool] true (λp:Bool. λq:Bool. if p then q else false) →* true
~~~

Booleans can be primitives as above or encoded with a universal selector type ∀A.A → A → A. Pairs and finite data can also be encoded by giving consumers an interface for eliminating the data. For example, a pair is represented by a value that can feed both components to a chosen consumer, at any result type. Encodings explain expressive power but primitive data often gives clearer notation and better implementation choices.

## Checking, erasing, and choosing a fragment

Subject reduction uses term and type substitution lemmas. Pure System F also normalizes; merely having universal types is not a license to assume totality in a language that additionally admits effects or unrestricted recursion. Explicit System F type checking is decidable; reconstructing a System F typing from arbitrary erased terms is undecidable. Those are different input problems. Restricting quantification to outermost type schemes and controlling generalization at let yields the practical ML-style fragment, while higher-rank interfaces can put universals in argument types and commonly require annotations.

Type erasure drops term-level type abstractions and type applications, as well as annotations, leaving computational structure. Do not confuse erasure with preservation of every small-step trace. In a semantics where ΛA.t counts as a value, it can delay evaluation of t until type application. Erasing that wrapper changes when the body runs. Relate strategies explicitly, especially before applying such an erasure to a language with divergence or effects.

## Parametric reasoning and impredicativity

Parametricity formalizes the constraint that a generic implementation has no way to inspect an arbitrary abstract type. In a pure total setting, a closed inhabitant of ∀A.A → A returns its argument; reflection, failure or unrestricted recursion can invalidate related conclusions in an extended language. A consequence is that clients can reason from a polymorphic type rather than guess what the implementation does for each concrete instance.

Impredicativity allows a bound type variable to be instantiated with a type that is itself universally quantified. For I = ∀A.A → A, id[I] has type I → I. This does not say I = I → I: we chose I as the argument supplied to id. A predicative calculus restricts such instantiation, often by stratifying universes or disallowing polymorphic types in the relevant positions.

**Why:** Universal types express reuse with uniformity guarantees that ordinary subtyping does not provide. **When:** Use explicit polymorphism for first-class or higher-rank interfaces; use an inferable let-polymorphic fragment when source simplicity and predictable inference matter more.

## Exam practice

1. Give the type of ΛA.λf:(A→A).λx:A.f (f x).
2. Can an erased term's lack of annotations establish that its System F type is inferable?
3. If c : ∀A.A → A → A, what can a pure total implementation do with the two inputs?

**Answers:** 1. ∀A.(A→A) → A → A. 2. No. Explicit type checking and reconstruction are different problems. 3. It can return one of the two supplied values uniformly; the abstract A offers no inspection operation with which to select differently by type or by the inputs.
