# Book 10. Turn simple typing rules into a checker

## 10.1 Store assumptions by lexical scope

For a nameless AST, a context is a sequence of types, with index zero at the newest binder. Under `λx:Bool. λy:Nat`, context `(Nat, Bool)` makes indices 0 and 1 refer to `y` and `x`. Extending the context returns a new sequence; it must not modify the context used by a sibling subterm. The annotated lambda stores the binder's type; do not guess it during checking.

## 10.2 Separate type constructors from term constructors

A type is a base type or an arrow over two types. A term is a variable, literal, lambda, or application in the miniature below. Represent the two grammars independently even if they share a host representation. For example, an arrow is a type, while a lambda is a term. The code uses tuples for brevity; tagged variants or frozen records are a better way to make malformed AST nodes unrepresentable.

## 10.3 Implement one case per typing rule

~~~python
BOOL = "Bool"
NAT = "Nat"

def arrow(domain, codomain):
    return ("arrow", domain, codomain)

def infer(t, ctx=()):
    match t:
        case ("var", i):
            if type(i) is not int or not 0 <= i < len(ctx):
                raise TypeError("unbound index")
            return ctx[i]
        case ("true",) | ("false",):
            return BOOL
        case ("zero",):
            return NAT
        case ("lam", domain, body):
            return arrow(domain, infer(body, (domain,) + ctx))
        case ("app", fun, arg):
            match infer(fun, ctx):
                case ("arrow", domain, codomain):
                    actual = infer(arg, ctx)
                    if actual != domain:
                        raise TypeError(f"expected {domain}, got {actual}")
                    return codomain
                case _:
                    raise TypeError("function expected")
        case _:
            raise TypeError("unknown term")

choose_first = ("lam", BOOL, ("lam", NAT, ("var", 1)))
well_typed = ("app", ("app", choose_first, ("true",)), ("zero",))
assert infer(well_typed) == BOOL
assert infer(choose_first) == arrow(BOOL, arrow(NAT, BOOL))

for bad in [
    ("app", choose_first, ("zero",)),
    ("app", ("true",), ("false",)),
    ("lam", BOOL, ("var", 1)),
    ("var", -1),
]:
    try:
        infer(bad)
    except TypeError:
        pass
    else:
        raise AssertionError(f"accepted {bad}")
~~~

The snippet assumes a parser or AST constructor validated type annotations: only base types and well-formed arrow types should enter the checker. Equality is structural here. In a language with subtyping, type aliases, or inference variables, the call site may require a compatibility relation, normalization, or unification rather than equality. Adding those without specifying their rules changes which programs the checker accepts.

For an implementation argument, proceed by structural induction on the input. For soundness of an application result, the recursive calls give typing derivations for the function and argument; the domain check justifies synthesizing the final application derivation. Completeness works in reverse: invert a valid typing judgment, use completeness for its premises, and show the code takes the same rule. This is **checker** soundness/completeness relative to the declarative rules; language safety still relies on evaluation and its own theorems.

**Why:** Keeping the checker close to the typing derivation gives you both clearer diagnostics and a direct correctness argument. **When:** This compact context implementation is fine for learning; use source spans for diagnostics and a persistent or stack-based environment for production workloads. Test invalid cases as well as accepted ones.

## Exam practice

1. What does the checker return for `("lam", NAT, ("lam", BOOL, ("var", 1)))`?
2. Why does a Python implementation need an explicit nonnegative index check?
3. If a checker only checks that the function is an arrow, what bad term can it accept?

**Answers:** 1. `Nat → Bool → Nat`; the older binder has type `Nat`. 2. Python tuples accept negative offsets, which have no meaning as de Bruijn indices. 3. For example, a Boolean identity applied to `zero`; its arrow domain is `Bool` but the argument is `Nat`.
