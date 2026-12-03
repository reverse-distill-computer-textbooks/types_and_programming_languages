# Book 1. What a type system buys you

**Reading companion:** Pierce, chapter 1. For the short version, see [topic guide 1](../chapters/01-foundations.md).

## Types as contracts on computations

A type system classifies expressions so some behaviors can be ruled out before execution. Read Γ ⊢ e : T as “under the assumptions Γ, expression e has type T.” This is a claim made using rules and a particular semantics, not a prediction about every physical machine. For example, if Γ assigns n the type Nat, a rule for successor can conclude Γ ⊢ succ n : Nat without knowing which number n denotes. A rule requiring a Bool condition for an if expression prevents successor results from being used as conditions in that language.

Separate this static judgment from a dynamic step e → e′. A checker works on terms and assumptions. An evaluator works on the term and, when relevant, runtime inputs or state. Static and dynamic mechanisms can coexist: a checker establishes that a value is a list, while a bounds check establishes that an index is valid for the actual length of that list.

## Safety, interfaces, and implementation

A useful guarantee starts with a precise description of the errors you mean to exclude. If the language forbids adding a number to a procedure, safety should prevent the evaluator from encountering that mismatch on a well-typed program. It need not prevent division by zero, nontermination, failure to deliver an email, or a computation that produces the wrong total. Some languages model a failure as a defined result or exception; that is different from having no applicable evaluation rule.

The interface List[Sample] → List[Sample] documents the shape of a sorting operation but not that it returns a sorted permutation. To demand both properties you need a stronger specification, such as a postcondition checked in tests or a proof against the implementation. Conversely, a signature DeviceId → Reading is already valuable if it prevents a caller from supplying a timestamp in place of an identifier.

**Why:** Types make selected constraints local and checkable, and let implementers rely on those constraints when representing values or specializing code. **When:** Put recurring structural requirements into types. Use explicit validation for external inputs and stronger tests or proofs for properties the type does not express.

## Choosing language rules

Designers trade expressiveness, predictability, and checking cost. A branch guarded by a condition the checker cannot prove false still usually needs to type-check. Requiring a convincing static derivation gives repeatable and tractable diagnostics, at the cost of rejecting some programs whose bad operations would never run. Inference removes boilerplate only if the language offers a practical way of reconstructing types; an annotation is not itself a safety mechanism unless a checker validates it.

~~~python
def twice(n: int) -> int:
    return n + n

assert twice(4) == 8
# Python annotations alone do not enforce the written contract at runtime.
assert twice("ab") == "abab"
~~~

In Python, a static analyzer can flag the second call; executing the script does not. This illustrates the difference between annotated source, an actual checker, and runtime behavior.

## Historical perspective and a path forward

Types served as a way to restrict formal systems before they became an everyday programming tool. Modern uses include ruling out representation errors, describing reusable interfaces, and expressing invariants. The rest of this guide develops these ideas in small calculi: first define a computation, then add a checker, then show how the two fit together. The accompanying [textbook-order syllabus](../syllabus.md) links those steps.

## Exam practice

1. Does an accurate static type guarantee that an operation succeeds on every input?
2. Why can a checker reject a program that never fails when executed?
3. What test would supplement a type checker for a function intended to sort a list?

**Answers:** 1. No; the guarantee is limited to the modeled type errors and need not imply termination or a valid result. 2. Its rules may conservatively reject code that is unreachable but not proved unreachable by those rules. 3. Check that output is sorted and has the same multiset of items as the input, including duplicates.
