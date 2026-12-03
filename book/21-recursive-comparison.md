# Book 21. Proving and checking recursive subtyping

## Induction and coinduction

To show a property of every finite derivation, induction checks each last rule using the claim for its premises. To show two indefinitely unfolding types agree to every depth, coinduction instead presents a relation closed under one observation. For a monotone operator F describing acceptable comparisons, a post-fixed witness R ⊆ F(R) is contained in the greatest fixed point of F. A cycle is evidence only if its constructors pass their local checks and all outgoing obligations are in the witness.

## Infinite trees with finite representations

The unfolded tree labels distinguish records, arrows, and base types. A finite tree has finitely many nodes; an infinite tree is *regular* if it has only finitely many distinct subtrees up to equality. The type μX.{rest:X} visits the same record state at every depth. An arbitrary nonregular infinite tree can have infinitely many distinct states and need not admit a finite graph.

## Observing subtyping and proving transitivity

In a structural fragment with arrows, immutable records and base types, compare base labels, check the target's required fields in the source, and compare the domain of an arrow in reverse while comparing its range forward. The greatest relation validated by these checks includes the extension to regular recursive types. Distinct graphs can denote identical unfolded trees, so comparing graph identifiers by equality is not enough.

Transitivity need not be a search rule. To prove it, compose the subtype relation with itself and show that this composition is post-fixed. For records, a field required by the final target exists at the middle node and hence at the initial source. In arrow domains, the composition proceeds from the final target domain through the middle to the initial source domain. Adding a direct search branch for transitivity would instead require guessing a middle type.

## Checking membership

Start with one source/target pair. Expose each root constructor, test compatibility, and enqueue all child pairs the rules require. For example, comparing arrow S₁→S₂ to T₁→T₂ enqueues (T₁,S₁) and (S₂,T₂). Repeated pairs need not be expanded again. A failed constructor check rejects the entire query; an empty worklist leaves a finite coinductive witness.

~~~text
Pseudocode for arrows and immutable structural records:

todo = [initial_pair]
seen = {}
while todo is not empty:
    pair = expose_constructors(pop(todo))
    if pair in seen: continue
    add pair to seen
    if local_shapes_incompatible(pair): reject
    append all required child pairs to todo
accept
~~~

Keep visited states as ordered pairs, not individual nodes. Reusing a provisional success while a different obligation in the same dependency cycle can still fail is unsound. For two finite graphs with m and n states, there are at most 2mn cross-graph ordered pairs when arrow domains can reverse orientation; field processing adds cost per comparison.

## Sharing subexpressions and handling fold/unfold

A μ expression is finite syntax. Bind recursive variables to graph pointers; do not copy their definitions into every use. Even acyclic sharing can prevent exponential growth: if each of n successive record nodes names the preceding node twice, the graph is linear while its fully expanded tree has exponentially many occurrences. When exposing constructors, require guardedness or another productive representation if the semantics assumes every tree has a root constructor. The self-alias μX.X alone never exposes a constructor.

**Why:** A coinductive witness gives a finite certificate for comparisons of regular infinite shapes. **When:** Use graph comparison for equi-recursive types. In an iso-recursive calculus explicit fold and unfold remain term operations, and comparison of recursive types needs the language's specific subtyping rule rather than silent identification with their unfoldings.

## Exam practice

1. Why is skipping a repeated pair not a proof by circular assertion?
2. Why can order matter in a visited pair?
3. What problem is caused by an early success return on the first repeat?

**Answers:** 1. Every pair in a successful witness passes its one-layer rule and every child obligation is accounted for. 2. Width subtyping is directional and function domains reverse the direction. 3. Another pending obligation may expose a finite mismatch.
