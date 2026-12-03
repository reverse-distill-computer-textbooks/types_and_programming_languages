# Book 19. A small nominal model of Java

## Why reduce a language to a core?

A tiny object calculus makes the relation between class declarations, lookup, typing and dispatch small enough to prove properties about. Featherweight Java (FJ) keeps single inheritance, fields, construction, methods, and casts. It leaves out assignment, loops, primitives and general constructor bodies. Fields in this core are set by construction and then read, which is a modeling choice rather than a statement about Java as a whole. **Why:** Each omitted feature removes proof obligations unrelated to the question of nominal dispatch. **When:** Use this model to reason about the object core, not to predict JVM behavior.

## The class table and the running example

Assume a finite well-formed class table with acyclic inheritance rooted at Object, no duplicate inherited fields, and overriding methods that preserve their declared signatures in this calculus. Constructors take all inherited fields followed by the class’s own fields. Here is an FJ-style illustration, not a standalone Java program:

~~~text
class Tag extends Object {
    Tag() { super(); }
}
class FancyTag extends Tag {
    FancyTag() { super(); }
}
class Box extends Object {
    Tag payload;
    Box(Tag p) { super(); this.payload = p; }
    Tag get() { return this.payload; }
}
class FancyBox extends Box {
    FancyBox(Tag p) { super(p); }
    Tag get() { return new FancyTag(); }
}
~~~

FancyBox <: Box follows from its declared superclass path. An unrelated class that also has payload and get is not a Box. A structural calculus might regard their public record interfaces as compatible; nominal typing preserves the programmer’s explicit class relationships.

## Write the lookup, typing and evaluation rules separately

A field-list lookup gathers declarations from ancestors through the current class, in constructor order. Method-signature lookup searches the receiver’s static class and its ancestors. Method-body lookup searches the actual receiver’s class for the most specific override. During typing, constructor arguments must be subtypes of their corresponding field types and method arguments subtypes of their declared parameter types. The expression new FancyBox(new Tag()).get() has static type Tag because that is the declared result type, and evaluates to new FancyTag() because override lookup starts at FancyBox. Invocation substitutes the receiver for this and argument terms for parameters. A field projection from a constructed object selects the constructor argument at its field’s position.

## Cast checking is not cast success

An upcast names a superclass of the source type. A downcast names a subclass and can fail: (FancyTag) new Tag() is a typed expression, but its dynamic class Tag is not a subtype of FancyTag. A cast reduces away only when the actual constructed object has a class below the cast target. FJ also retains a formal rule for casts between unrelated types, annotated as a warning; such a cast can arise inside a preservation proof when evaluation reveals a more precise source type. This modeling rule does not assert that a Java source compiler accepts arbitrary unrelated casts. Nor does the type of a cast guarantee its runtime success.

## What the theorems do and do not promise

Reduction may produce an expression of a more precise type than the original expression. The preservation statement therefore permits a result type below the original type. For example the body of the override above has type FancyTag although the call has type Tag. The progress statement must account for failed checked casts: a closed well-typed expression can be blocked by a cast whose dynamic object is incompatible. A cast-free, well-typed program inherits the usual no-stuck guarantee for this fragment; progress is not a termination theorem.

## Primitive objects versus an encoding

Making classes and casts primitives captures identity of named classes and their lookup rules directly. An encoding as records of closures, by contrast, makes private representation, dispatch machinery and object construction explicit. Use the encoding to compare semantic mechanisms and the nominal calculus to prove guarantees about declared hierarchies. A record with the “right” methods is not enough to simulate a nominal cast unless the encoding also faithfully represents class identity.

## Exam practice

1. What are the static result type and runtime result class of the FancyBox call above? **Answer:** Tag and FancyTag, respectively.
2. If FancyTag and another child of Tag share identical empty fields, does a FancyTag object pass a cast to that sibling? **Answer:** No: dynamic cast success checks the nominal subtype path, not fields.
3. Why would a preservation statement requiring the exact original type be too strong for the syntax-directed typing judgment? **Answer:** A reduction can reveal a more specific class than the original declared field or method result.
