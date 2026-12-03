# Book 30. System F with type operators

## What Fω adds

System F quantifies over types of kind ★. Fω also permits quantification over variables of higher kind, such as F :: ★ ⇒ ★, and lets types contain type-level lambda expressions and applications. It still distinguishes three things: an ordinary term, a type expression classifying terms, and a kind classifying type expressions. Only a type of kind ★ can classify an ordinary term. In particular, F itself cannot type a term when F :: ★ ⇒ ★, but F Bool can.

Do not confuse these binders: λx:T.t binds a term variable; ΛX::K.t binds a type variable in a term; λX::K.T computes at the type level; ∀X::K.T forms a polymorphic type. In typing t[U], a checker first establishes that t has a universal type and that U has the declared kind, then substitutes U in the result type. A universal type itself has kind ★ when its body has kind ★, regardless of the quantified variable's kind.

**Why:** This lets one interface work for an entire type constructor. **When:** Use higher-kinded abstraction if a design must be generic over List, Option, or other families and preserve the choice of family in input and output. Use plain System F-style generics if abstracting over element types is enough.

## Example: reuse a constructor without assuming its implementation

The following explicitly typed example is pseudocode in Fω extended with Bool and products. It is a lifting combinator: the caller supplies the operation that puts elements into F, so the generic code never needs an implementation-specific constructor.

~~~text
liftBoth =
  ΛF::(★ ⇒ ★). ΛA::★. ΛB::★.
  λlift:(∀X::★. X → F X). λa:A. λb:B.
    (lift[A] a, lift[B] b)

liftBoth :
  ∀F::(★ ⇒ ★). ∀A::★. ∀B::★.
    (∀X::★. X → F X) → A → B → (F A × F B)
~~~

Instantiating F with List and lift with the polymorphic singleton operation produces a pair of singleton lists. Instantiating with an option constructor and lift with Some produces a pair of present options. Replacing F with Bool is ill-kinded, and removing lift leaves no general way to manufacture a terminating value of F A from an A alone. A kind does not promise any methods or values.

## Equality, safety, and what a checker decides

Type-level computation means checking cannot rely only on textual sameness. Under beta conversion, (λX::★. X → X) Bool and Bool → Bool can type the same term. In the standard pure calculus, type-level reduction has normal forms and is confluent, so a checker can compare normalized types up to renaming of bound variables. This statement uses beta conversion; if a presentation also uses eta, its equality procedure must account for eta as well. A reducible type expression need not be expanded at every occurrence: implementations often first expose the outer constructor, then compare subexpressions as demanded.

Kinding is preserved by well-kinded type substitution. This is needed when a type application steps via (ΛX::K.t)[U] → t[X := U]. A type-conversion rule lets typing respect type equality, whereas dynamic stepping changes a term. Explicitly annotated checking is not a claim that the same types can always be inferred from erased terms.

## Smaller systems and a dependent-type boundary

If quantified arguments are restricted to ★ and general operator abstraction and application are absent, the familiar System F core remains. You can instead keep particular constructor operators but restrict higher-kinded quantification for simpler elaboration. Fω-style kinds allow a type expression to depend on a *type parameter*, not an arbitrary runtime term. A signature Vec n whose length is a value-level natural n requires additional machinery, such as dependent types or a separate static index language. Using a particular type to encode each length is not the same as allowing arbitrary terms in types.

## Exam practice

1. Why is ∀F::(★ ⇒ ★). F not a well-formed proper type?
2. Normalize (λF::(★ ⇒ ★). F Bool) (λX::★. X → X).
3. Why isn't a term-level type application the same operation as applying a type operator?

**Answers:** 1. The body F has arrow kind, but a universal term type requires a body of kind ★. 2. First apply the outer operator to obtain (λX::★. X → X) Bool, then Bool → Bool. 3. The former specializes a term and substitutes its type argument into that term; the latter computes a type expression and does not produce a runtime value.
