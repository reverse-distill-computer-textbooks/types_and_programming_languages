# Book 29. Kinds and type constructors

## Why a type expression needs its own checker

A term-level function such as successor takes a term and computes another term. A type operator such as Maybe takes a type and produces another type. Evaluating successor 2 can affect a running program. Forming Maybe Bool describes a type; it doesn't create a term of that type, allocate a tag, or inspect a runtime Boolean. Keeping these operations separate is the first step toward using polymorphism over an entire family of types.

A *kind* classifies a type expression. Use ★ for the kind of ordinary types and K₁ ⇒ K₂ for operators from one kind to another. For instance, List by itself is an operator of kind ★ ⇒ ★; List Bool has kind ★; applying List to List is a mistake in this setting, because the second List is an operator rather than a ★-kinded argument. Applying List to (List Bool) is fine. Pair can be curried: Pair :: ★ ⇒ ★ ⇒ ★, so Pair Bool still expects one argument.

**Why:** Separating type formation from term typing keeps ill-formed type expressions out of checking and normalization. **When:** Introduce arrow kinds once abstractions manipulate constructors such as List and Maybe, not just proper types like Bool. For a language that only has predetermined type forms, separate kind inference may be unnecessary.

## Formal rules and type-level computation

Let Δ map type variables to kinds. Type-level abstraction λX::K.T binds a type variable in a *type expression*. This is different from term-level type abstraction ΛX::K.t, which will appear in chapter 30. The two key formation rules are:

~~~text
Δ, X::K ⊢ T :: J                 Δ ⊢ F :: K ⇒ J    Δ ⊢ U :: K
-------------------                ---------------------------
Δ ⊢ λX::K.T :: K ⇒ J                     Δ ⊢ F U :: J
~~~

Type-level beta reduction computes (λX::K.T) U → T[X := U] by capture-avoiding substitution. Reduction can be useful even without first-class operator values: expanding a type abbreviation and comparing its result with an explicit type is a form of type-level computation.

Let Endo = λX::★. X → X. Endo :: ★ ⇒ ★, and Endo Bool computes to Bool → Bool. A composition operator on unary constructors has kind (★ ⇒ ★) ⇒ (★ ⇒ ★) ⇒ ★ ⇒ ★. This is higher-order: it takes operators, not just types. Applying it to List and Maybe yields a constructor that takes X to List (Maybe X). Preserve the parentheses: Maybe (List X) expresses optional presence of an entire list rather than optional presence of each list element.

The following runnable Python model checks the kind of applications. Arrow kinds ending in arrow kinds represent partially applicable constructors; Python tuples model kind syntax, not actual runtime type objects.

~~~python
STAR = "*"
env = {"Bool": STAR, "List": (STAR, STAR), "Maybe": (STAR, STAR),
       "Pair": (STAR, (STAR, STAR))}

def kind(expr):
    if isinstance(expr, str):
        return env[expr]
    fn, arg = expr
    operator = kind(fn)
    if not isinstance(operator, tuple) or operator[0] != kind(arg):
        raise TypeError("kind mismatch in application")
    return operator[1]

assert kind(("Pair", "Bool")) == (STAR, STAR)
assert kind(("List", ("Maybe", "Bool"))) == STAR
try:
    kind(("List", "List"))
except TypeError:
    pass
else:
    raise AssertionError("a unary constructor is not a proper type")
~~~

A real kind checker also handles type abstractions and local kind environments, and uses the resulting kinds to verify binder annotations and type applications.

## Exam practice

1. What is the kind of λF::(★ ⇒ ★). λX::★. F (F X)?
2. Give a well-kinded use and an ill-kinded use of Pair Bool.
3. Can two expressions have the same kind without being definitionally equal?

**Answers:** 1. (★ ⇒ ★) ⇒ ★ ⇒ ★. 2. (Pair Bool) Bool is valid; (Pair Bool) List is not. 3. Yes. List and Maybe occupy the same kind but need not compute to identical types; kind equality classifies well-formedness, not type identity.
