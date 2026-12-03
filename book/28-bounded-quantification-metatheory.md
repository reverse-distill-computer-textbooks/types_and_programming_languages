# Book 28. Checking bounded polymorphism

## Expose an operator's head constructor

Under `X<:Nat→Bool, Y<:X`, an expression f of type Y is usable as a function. Follow the bound of Y to X and then to `Nat→Bool`. Exposure follows variable bounds to the first nonvariable type; it is neither arbitrary widening nor type substitution throughout the original type. In a well-formed ordered context, the bound of a variable refers only to earlier variables, so this particular walk terminates.

**Why:** An application needs to see an arrow (or a universal for a type application), while a variable's most precise type may not be an arrow. **When:** Expose at an eliminator, not for every variable lookup. Returning a variable at its bound would throw away the information that a later call needs.

## Synthesize the least justified type

A minimal type S for e is itself a type of e, and S <: T for every other type T for e in the same context. Instead of having the algorithm guess arbitrary subsumption steps, synthesize the subterms' minimal types, expose the operator, and perform a targeted subtype check.

~~~text
Application e1 e2:
  expose(Γ, synth(Γ,e1)) must be A → B
  require synth(Γ,e2) <: A under Γ
  return B

Type application e [U]:
  expose(Γ, synth(Γ,e)) must be ∀X<:A. B
  require U well formed and U <: A under Γ
  return B[U/X]
~~~

For the core calculus, correctness relates every algorithmic result to a declarative typing derivation. Completeness compares the algorithmic result with the conclusion of an arbitrary declarative derivation. This is not a principal **inference** theorem about assigning missing annotations. If the subtype predicate is only a partial procedure, the resulting checker is only partial as well.

## Kernel subtyping: compare the same domain of instantiation

With binders alpha-aligned, Kernel's universal comparison requires the **same bound** on both sides (syntactic equality in the basic calculus modulo alpha). Compare their bodies under that bound. Other cases are directed by shape: match the right-hand Top, compare arrow domains in reverse and results forward, or promote a source variable to its bound when equality does not suffice. A direct transitivity rule would require guessing a middle type; the algorithm removes it and proves it admissible. Termination can be shown by a measure accounting for bound expansion, not by naïvely counting syntax nodes.

## Full subtyping: the client's bound can be tighter

For S = `∀X<:S₁. S₂` and T = `∀X<:T₁. T₂`, Full allows S <: T if `T₁ <: S₁` in Γ and `S₂ <: T₂` in Γ extended with `X<:T₁`. A source that works for every X below Top can be used by a client that only ever chooses X below Nat. Thus `∀X<:Top. X→X <: ∀X<:Nat. X→X` is accepted by Full and rejected by basic Kernel. Reversing the direction would permit invalid type arguments.

## Why a syntax-directed presentation is not a decision procedure

Removing arbitrary transitivity guesses makes the rules more directly executable, but Full compares bodies in a context with a changed bound. Subsequent promotions can reintroduce structure that a local-size argument counted as removed. Sound and complete rules for derivability do not guarantee termination. Pierce's undecidability result rules out a total, sound and complete checker for general Full subtyping; it is not just a failure to optimize one recursive implementation. Kernel's restriction is therefore a language-design tradeoff, not merely a compiler shortcut. See [Pierce's technical treatment](https://www.cis.upenn.edu/~bcpierce/papers/thesis.pdf).

## Merge branch types using order, not guessing

A join is the least shared supertype; a meet is the greatest shared subtype. A conditional's minimal type needs a join of its branches in a calculus with conditionals and subsumption. For immutable records with compatible same-named fields, the join keeps just the common field names and joins their types; for arrows, joining flips the domain operation to a meet and joins the results. If arrow domains lack a common subtype, this structural arrow candidate is unavailable. In the basic Kernel calculus, joins exist and pairs with a common lower bound have meets. This is more precise than calling it an unrestricted lattice without Bot. Full can lack a least shared supertype even though Top is always one shared supertype.

## Existentials and bottom change the theorem statement

A bounded package with a tighter witness bound gives its client at least the bound promised by a wider existential interface. Covariantly comparing those bounds is natural, but comparing public payloads can interact with which bound is assumed under the binder and with unpacking, where a local witness must not escape. Not every such rule preserves minimal typing; [Ghelli and Pierce](https://www.sciencedirect.com/science/article/pii/S0304397596003003) distinguish formulations and recover minimal typing for a restricted variant.

With Bot, `X<:Bot` implies both X <: Bot and Bot <: X. For example, in that context `X→X` and `Bot→Bot` subtype each other, although their raw ASTs differ. Kernel's essential algorithmic results can be recovered with additional reasoning about such cases; do not reuse a no-Bot proof unchanged.

## Exam practice

1. For `Y<:X, X<:Nat→Bool` (with X declared first), f:Y, what type does f 0 synthesize? **Answer:** Bool. Expose Y to the arrow, then check the argument against Nat.
2. Does Full's undecidability mean every example with different bounds diverges? **Answer:** No. It means no total algorithm decides all instances soundly and completely.
3. With immutable fields, what is the join of `{tag:Nat, x:Bool}` and `{tag:Nat, y:Bool}`? **Answer:** `{tag:Nat}`; it retains the common contract without unnecessarily widening to Top.
