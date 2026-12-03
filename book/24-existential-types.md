# Book 24. Existential types and representation hiding

## Who chooses the type?

The client of ∀X.T chooses an instantiation. A value of ∃X.T instead contains an implementation that has chosen a witness type R and supplies a payload at T[X := R]. A client can use the payload only through the interface T; opening the package does not give the client the concrete witness. This is useful when multiple implementations have the same operations, but internal values must not be confused or examined directly.

## Packaging and opening an abstract data type

To introduce ∃X.T, pack a witness R and a payload p, checking p : T[X := R]. To use it, unpack the pair into a fresh abstract type name and a payload variable. The result type of the unpack body must not mention the fresh type name free, and it must be fresh for the surrounding typing context. These conditions prevent an abstract representation from leaking out as if it were a known public type. They do not prevent repackaging a hidden value with the operations needed to use it.

~~~text
Typed pseudocode:

Counter = ∃S.{zero:S, advance:S→S, report:S→Int}

linear = pack [Int, {
    zero = 0,
    advance = λs:Int. s+1,
    report = λs:Int. s
}] as Counter

encoded = pack [Int, {
    zero = 5,
    advance = λs:Int. s+2,
    report = λs:Int. (s-5)/2
}] as Counter

unpack [S,c] = encoded in c.report (c.advance (c.advance c.zero))
~~~

The client gets 2 from either package. The encodings share an implementation type in this example but use different representations and invariants. Each package produces states on which its own methods are meaningful. Two independently unpacked Counter values supply independently scoped abstract types, so one package's report cannot accept the other's state. Keeping the calls well typed also prevents a client from applying arithmetic directly to an abstract state.

An invariant such as s = 5 + 2n characterizes states reachable from encoded.zero. Relating that state to n in linear shows why the clients' observations agree: zero establishes the relation, advance preserves it, and report gives equal observable results on related states. The existential interface enforces abstraction but does not by itself prove that two packages behave identically.

## An encoding with a polymorphic consumer

In System F, an existential package can be represented by a continuation: ∃X.T corresponds to ∀R.(∀X.T → R) → R, with R chosen fresh. A package hides the witness by making the client supply a consumer that works no matter what X is. If the actual payload is p with witness W, an encoding of pack (W,p) is ΛR.λk:(∀X.T → R).k[W] p. Opening the package corresponds to providing the universally quantified consumer at the desired public result type. That result cannot refer to the hidden type, because R is fixed independently of the consumer's X.

**Why:** An abstraction boundary protects invariants and permits replacing a representation without recompiling client logic against its internals. **When:** Use an existential interface when the producer should own the representation choice. Use universal polymorphism when the caller should pick the type. A first-class package may require explicit runtime dispatch in a real implementation, but an existential type is not itself a promise about a particular dispatch mechanism.

## Exam practice

1. Why is unpack [S,c] = linear in c.zero rejected as a public result?
2. Could the same expression return c.report c.zero instead?
3. Why can two separately unpacked counters not safely exchange states?

**Answers:** 1. Its result type S would escape its scope. 2. Yes; the result type Int does not mention S. 3. The scope introduces distinct abstract types, even if by coincidence both hidden witnesses have the same underlying machine type. Invariants can still differ.
