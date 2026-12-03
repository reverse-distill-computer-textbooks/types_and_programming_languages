# 4. Constructing a type checker and proving safety

## 1. Simple function types

Types include Bool, Int and A → B. Function typing checks the body under a parameter assumption; application checks that the argument matches the domain.

~~~text
Γ, x:A ⊢ e:B                 Γ ⊢ f:A→B    Γ ⊢ v:A
-----------------------       -----------------------
Γ ⊢ λx:A.e : A→B                 Γ ⊢ f v:B
~~~

**Why:** Untyped application can attempt to call nonfunctions. **When:** Use simple types as a minimal foundation for checking function interfaces.

## 2. Implement the syntax-directed rules

~~~python
def infer(e, env):
    tag, *a = e
    if tag == "int":
        return "Int"
    if tag == "bool":
        return "Bool"
    if tag == "var":
        return env[a[0]]
    if tag == "lam":
        name, domain, body = a
        return ("arrow", domain, infer(body, env | {name: domain}))
    if tag == "app":
        fn, arg = a
        t = infer(fn, env)
        actual = infer(arg, env)
        if isinstance(t, tuple) and t[0] == "arrow" and t[1] == actual:
            return t[2]
        raise TypeError("incompatible application")
    if tag == "if":
        c, x, y = a
        if infer(c, env) != "Bool":
            raise TypeError("condition")
        tx, ty = infer(x, env), infer(y, env)
        if tx != ty:
            raise TypeError("branches disagree")
        return tx
    raise ValueError(tag)

identity = ("lam", "x", "Int", ("var", "x"))
assert infer(("app", identity, ("int", 7)), {}) == "Int"
try:
    infer(("app", identity, ("bool", True)), {})
except TypeError:
    pass
else:
    raise AssertionError("bad program accepted")
~~~

**Why:** Rules map to recursive algorithms when each syntactic form determines the rule. **When:** A syntax-directed checker is a good initial compiler pass.

## 3. Progress and preservation

Progress: a closed well-typed term is a value or can step. Preservation: if Γ ⊢ e:T and e → e', then Γ ⊢ e':T. Together, for the specified semantics, well-typed closed programs do not get stuck on modeled type errors.

For beta reduction, preservation requires a substitution lemma: if Γ,x:A ⊢ e:B and Γ ⊢ v:A, then Γ ⊢ e[x:=v]:B (with the usual binding conditions). For progress of application, canonical forms show that a closed value of arrow type is an abstraction.

![Safety argument](../images/safety.svg)

**Why:** Running examples is insufficient to establish soundness. **When:** Prove these properties when changing a language's type rules or evaluator.

Safety does not by itself guarantee termination. [Book chapter 12](../book/12-normalization.md) proves termination for a pure simply typed fragment.

## Exam practice

1. Why is closedness needed for the usual progress theorem?
2. Does preservation alone imply safety?
3. Derive the type of λf:Int→Bool.λx:Int.f x.

**Answers:** 1. A free variable may be stuck. 2. No; a stuck term might never step. 3. (Int→Bool)→(Int→Bool).
