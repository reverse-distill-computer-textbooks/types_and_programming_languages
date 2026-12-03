# Book 31. Subtyping at higher kinds

## Motivation: preserve an interface across a family of types

Ordinary subtyping compares types such as records. Higher-order subtyping also compares constructors. In a pure structural record calculus with immutable fields, let Rich = λX::★.{get:X, tag:Bool} and Plain = λX::★.{get:X}. For every well-formed X, Rich X has the field expected by Plain X, plus an extra field. A higher-order bound can express the relationship once, rather than insist on spelling out separate comparisons at Bool, Nat, and every other element type. It also lets a client keep the precise abstract family F for results while using a known interface for observations.

**Why:** One bound on a constructor transfers across consistently indexed instantiations. **When:** Use it to model interfaces for an entire family, particularly when types must preserve class or object-family identity. If you only need one element type, a proper-type bound is simpler. If you only need higher-kinded equality and no substitutability constraints, Fω is enough.

## A small rule set to reason with

Read Fω<: as a calculus combining Fω's type operators and kinding with bounded quantification and subtyping. The following fragment illustrates the idea, not every rule or variant of the full calculus. Compare type operators of the same kind. When comparing two abstraction bodies, extend the context with the same fresh type variable of the domain kind. At kind ★ the body comparison may use ordinary record width, depth for immutable fields, and function domain contravariance.

~~~text
Δ, X::K ⊢ S <: T :: J
-----------------------------------------------
Δ ⊢ (λX::K.S) <: (λX::K.T) :: (K ⇒ J)

Δ ⊢ F <: G :: (K ⇒ J)      Δ ⊢ U :: K
--------------------------------------
Δ ⊢ F U <: G U :: J
~~~

The second rule uses the *same argument*. It is not the rule that from U <: V one may infer F U <: F V. For example, choose F = λX::★. X → Bool: this constructor reverses its input order in the ordinary function subtype relation. Under a mutable-field type even the corresponding covariance of immutable record fields may fail. Read off variance from the operations the constructor exposes, not just from its kind.

Bounds can themselves have arrow kind. A context entry F <: Plain at ★ ⇒ ★ authorizes promoting F to its declared upper bound when checking a relation such as F Bool <: {get:Bool}. F Bool isn't definitionally *equal* to Plain Bool: it might have extra fields. Some presentations use a greatest bound at every kind; at arrow kind the pointwise greatest operator can be represented by a lambda whose result is the greatest bound at the result kind. It is not well-kinded to use the proper-type Top as an operator.

## Metatheory and implementation cautions

A useful separation is (1) kind-check the types and operands; (2) reduce type-level redexes as needed to expose their heads; (3) compare constructors or consult bounds; and (4) apply the rules for the resulting proper types. One example:

~~~text
F <: Plain                         context assumption
F Bool <: Plain Bool               same-argument application
Plain Bool = {get:Bool}            type-level beta conversion
F Bool <: {get:Bool}                subtype up to conversion
~~~

A second comparison begins with Rich and Plain as lambdas, reduces their bodies at a common fresh X, and discharges record width inside the binder. The essential substitution invariant is that substituting the same well-kinded argument into both sides of a judgment preserves the relevant relationship. Term preservation also has to account for using a value at a known supertype; replacing definitional equality with arbitrary subtyping would erase the direction of this argument.

Declarative rules with transitivity explain what relationships mean, but they do not give a terminating algorithm by themselves. A rule that guesses an intermediate type to prove transitivity can search forever. Be explicit about which quantified subtyping is supported by any algorithm or decidability statement. In particular, a language containing Full F<: as an unrestricted fragment inherits its undecidability; a terminating checker for a restricted variant is not a general decision procedure for that language.

## Exam practice

1. Derive Rich Nat <: {get:Nat} using the rules above.
2. Given Dog <: Animal and F X = X → Bool, which of F Dog and F Animal is the subtype?
3. If F <: Plain at constructor kind, can a client assume that F Nat has a tag field?

**Answers:** 1. In a fresh X context, record width gives {get:X, tag:Bool} <: {get:X}; lift through λ, apply to Nat on both sides, and reduce the applications. 2. F Animal <: F Dog by contravariance. 3. No. The bound only guarantees get; a subtype might have tag but need not have it.
