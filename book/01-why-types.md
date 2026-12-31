# Book 1. What a type system buys you

A program can be grammatical and still ask for something meaningless: add a flag to a function, call a number, read a field that a record does not have. A type system is a way to reject a whole family of such programs before they run, by looking only at their text. After this chapter you should be able to say what a particular type system promises, what it does not promise, and whether a proposed language feature strengthens or weakens the promise.

## 1.1 Types as a lightweight formal method

"Formal methods" covers every technique for establishing that a program meets a specification. At the heavy end are program logics and proof assistants: they can express "this function returns a sorted permutation of its input", but someone has to construct the proof. Testing and run-time assertions are at the light end of effort, but they speak only about the executions you tried. A type system sits in between: it expresses modest properties, and in exchange the compiler checks them for **all** executions, automatically, on every build.

A useful working definition: a type system is a tractable, syntax-driven method for proving that certain program behaviors cannot happen, by classifying each phrase according to the kind of value it computes. Each word matters.

- **Tractable**: the checker finishes, usually quickly. A method that needs a theorem prover to search is a verification tool, not (in this sense) a type checker.
- **Syntax-driven**: the type of a phrase is derived from the types of its parts. That is what lets you check one module against another's interface without reading its body.
- **Certain behaviors**: every type system has a list of errors it excludes and, implicitly, a much longer list it ignores.
- **Cannot happen**: an absence guarantee, not a presence guarantee.

### Static means conservative

No automatic checker can decide exactly which programs misbehave, because that would decide what an arbitrary program computes. So a sound checker must err on the side of rejection:

~~~python
def pick(flag):
    if flag or not flag:          # always true
        return 1
    return "never" + 1            # would be an error, is never run

assert pick(True) == pick(False) == 1
~~~

A static type checker for a typed version of this language rejects `pick`: it types both branches without knowing which run. This is the central trade-off of the subject. Much research on richer types is about rejecting fewer good programs while still rejecting the bad ones.

**Why accept false rejections?** Because the alternative is to find the error when the branch finally runs, perhaps in production. **When is it the wrong trade?** When the code is a short exploratory script whose every path you execute immediately.

## 1.2 What type systems are good for

### Detecting errors early

Many ordinary mistakes are type inconsistencies: swapped arguments, a forgotten unit conversion, a case nobody handled after adding a new variant. Types find these at the point of the mistake instead of at a distant failure. They are most valuable during refactoring: change one declaration and the checker lists every use that no longer fits. How much is caught depends on how much you encode. If distance and duration are both `float`, mixing them is type-correct. Give them distinct types and the same mistake is rejected.

~~~python
from typing import NewType

Meters = NewType("Meters", float)
Seconds = NewType("Seconds", float)

def speed(d: Meters, t: Seconds) -> float:
    return d / t

# A static checker rejects speed(Seconds(2), Meters(10)).
# Python itself does not: the annotations are not enforced at run time.
assert speed(Seconds(2.0), Meters(10.0)) == 0.2
~~~

### Abstraction

Types are the language of module interfaces. A signature says what a client may do, and hides everything else, so the implementation can change without breaking clients. This is a design tool even before any code exists: two teams can agree on types and work independently. Chapter 24 shows that "hide the representation" has a precise typing rule.

### Documentation

A signature is documentation that cannot silently go stale, because the build fails when it lies. It records the shape of data, not the intent: `transfer(Account, Account, Money)` does not say which account is debited.

### Language safety

A **safe** language protects its own abstractions: an array behaves like an array, a variable cannot be altered through some unrelated pointer, a failed operation has a defined outcome. Safety is not the same as static typing.

| | statically checked | dynamically checked |
|---|---|---|
| **safe** | OCaml, Haskell, Java | Python, Scheme |
| **unsafe** | C, C++ | (rare; raw machine code is the extreme) |

Python is safe and dynamically checked: `len(3)` raises an exception and damages nothing. C has static types but an out-of-bounds write can corrupt any object, so its types guarantee much less than their spelling suggests. Safety is usually achieved by a combination: the static checker handles what it can, and run-time checks (array bounds, checked downcasts) handle the rest.

### Efficiency

Types tell a compiler which instructions to emit, how values are laid out and which run-time checks can be removed. Historically this came first: early Fortran distinguished integers from reals to pick arithmetic instructions. It is still why optimizers, garbage collectors and even partitioning for parallel hardware use type information.

### Further applications

The same machinery checks security properties (information from secret inputs must not flow to public outputs), analyzes program effects and memory regions, validates structured documents against schemas, and, through the correspondence of Chapter 9, is the foundation of proof assistants.

## 1.3 Type systems and language design

Adding a type checker to a finished language is hard. Features chosen without the checker in mind (implicit conversions, arbitrary pointer arithmetic, reflection over everything) are often exactly the ones that are difficult to check. Designing both together lets syntax carry the information the checker needs, and lets the designer drop features that cannot be made sound.

The main design dial is **annotations**. More annotations give better error messages, simpler checkers and richer types; fewer annotations give less noise. Chapter 22 shows how far inference can go without any, and Chapter 23 shows where it stops.

## 1.4 A capsule history

| period | development | the problem it answered |
|---|---|---|
| 1900s–1930s | type theory in logic (Russell, then the simply typed lambda-calculus) | paradoxes of unrestricted self-reference |
| 1950s | numeric types in Fortran | choosing machine arithmetic |
| 1960s | Simula, Algol 68 | records, classes, structured types |
| 1970s | ML type inference, data abstraction, System F | reuse without casts; hiding representations |
| 1980s | subtyping, objects, dependent types | typing object-oriented code; programs as proofs |
| 1990s on | typed intermediate languages, ownership and effect systems | checking compiler output and resource use |

Two communities met here: logicians, for whom types prevent nonsense in formal systems, and language designers, who wanted fewer crashes. Chapter 9's Curry–Howard correspondence is where the two turn out to be the same subject.

## 1.5 Related reading

The book builds up from tiny calculi on purpose: each feature is added to a core small enough to prove things about. These notes follow the same order. For an overview by topic instead, see the [foundations guide](../chapters/01-foundations.md).

### Experiments to run with your AI

1. *"Write a Python function with type hints that passes `mypy --strict` but still raises at run time. Then explain which guarantee was missing."* **Predict first:** name the category of failure you expect (empty list, key lookup, division, `Any` or a cast). Look for whether the failure is outside the type system or an escape hatch inside it.
2. *"Give me a program that is guaranteed to run correctly but that mypy rejects. Show three different reasons."* Predict which of your own programming habits would appear.
3. *"Take these functions that pass money amounts, user ids and order ids as `int`, and introduce `NewType` wrappers. Run the checker before and after I swap two arguments."* Predict whether the unwrapped version reports anything.

## Exam practice and answers

1. A language checks every operation at run time and never corrupts memory. Is it safe? Is it statically typed?
2. Why must a sound, decidable checker reject some programs that would never fail?
3. A colleague says "it type-checks, so the refactoring is correct." Give the strongest version of the claim that is actually true.
4. Which of these can a conventional type system exclude: calling a non-function; dividing by zero; reading a misspelled field; an infinite loop?

**Answers:** 1. Safe, yes; statically typed, not necessarily: the checks may all happen during execution. 2. Deciding exactly which programs reach an error would require deciding the behavior of arbitrary programs, so the checker approximates, and soundness forces the approximation to err toward rejection. 3. Provided the checker is sound and no escape hatch was used, the program will not exhibit the specific errors the type system excludes; it may still compute the wrong result. 4. Conventionally the first and third. Division by zero needs richer (refinement or dependent) types or a run-time check; most languages deliberately allow nontermination.

**Questions to ask when reviewing AI-written code:** Did it add `Any`, a cast or an ignore comment to silence the checker? Does a primitive type stand for two different meanings? Which of the errors you care about does this type system not cover at all, and where are they tested?
