# Book 32. Immutable objects and self-returning methods

## A functional object and its subtype interface

An object can expose observations and operations without allowing clients to update its representation directly. A functional operation that appears to update the object instead returns another object. Suppose a ticket book stores a next number. Reading it is an observation; advancing it returns another ticket book. Keeping both values should preserve both observations, which is different from sharing a mutable reference.

A read-only view may hide advance and retain only the observation. Structural record width supports that projection without changing the object. When an updater returns a value at the wider interface, its implementation can be used wherever a caller only needs the narrower result, provided parameter types and effects are compatible. Replacing immutable record fields with writable fields generally invalidates this sort of depth argument.

## Bounds, interfaces, and message sending

A first interface for the object is the recursive shape Ticket ≅ {number: Unit → Nat, advance: Unit → Ticket}. This says what the caller can ask for, but it forgets extra methods of a particular implementation after advance. A parameterized interface gives an updater its own result type S: TicketOps(S) = {number: Unit → Nat, advance: Unit → S}. A self-type bound S <: TicketOps(S) connects the abstract self type to the operations that clients may call; it also explains why an expression of type S returned by advance supports another advance. In a language without bounded quantification, a recursive interface can still model repeated sends, but capturing the most precise result may need a different encoding.

Sending next to obj is method selection followed by application; in a record encoding with Unit-argument methods it looks like obj.advance(()). This is separate from representation access. An interface bound does not grant the ability to construct an object of unknown S, nor to assume the presence of methods not in the bound. A factory closes that gap by supplying the constructor explicitly.

**Why:** A precise self result lets callers chain updates while retaining subclass observations. **When:** Use it for immutable builders and persistent domain objects, not for operations intentionally returning an unrelated, narrower view.

## Classes, polymorphic updates and extra state

Use a class as a factory for a representation and methods. A base updater that constructs a concrete base object loses any state or operations added by a subclass. Instead, an updater can compute the new base state and call an overridable rebuild operation with the appropriate self result. The subclass supplies the reconstruction, so extension state survives. A similar technique in a pure record encoding is passing the reconstruction function explicitly. Avoid making the rebuild recursively call advance without changing anything; open recursion does not guarantee termination.

This runnable Python example demonstrates behavior, not a formal encoding of Fω<:. Dataclasses are frozen, and the additional instance variable is immutable.

~~~python
from dataclasses import dataclass
from typing import Self

@dataclass(frozen=True)
class Tickets:
    number: int

    def rebuild(self, number: int) -> Self:
        return type(self)(number)

    def advance(self) -> Self:
        return self.rebuild(self.number + 1)

@dataclass(frozen=True)
class LabeledTickets(Tickets):
    label: str

    def rebuild(self, number: int) -> Self:
        return type(self)(number, self.label)

old = LabeledTickets(41, "blue")
new = old.advance().advance()
assert (old.number, new.number, new.label) == (41, 43, "blue")
assert new is not old
~~~

The rebuild design defines a subclass contract: if a subclass changes construction again, it must supply a compatible rebuild that preserves its invariant. Python's Self annotation states the intended result for static clients; it does not enforce a constructor contract at runtime. A calculus can make the reconstruction capability explicit in the class interface rather than depending on this subclass discipline.

## Exam practice

1. A base implementation of advance returns Tickets(self.number + 1). What is lost when the receiver has a label?
2. Explain why a function with an argument of abstract type S <: TicketOps(S) can implement two successive advances returning S.
3. Why is a persistent update useful when two names refer to the same starting object?

**Answers:** 1. The new value has neither the label state nor the extended subtype's interface. 2. The upper bound provides advance at the receiver, and its signature returns S, so the same bound applies again. 3. Keeping the original object means the other reference continues to observe the old number; only callers retaining the returned value see the update.
