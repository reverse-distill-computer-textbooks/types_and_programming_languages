# 7. Subtyping, variance and object interfaces

## 1. Substitutability

S <: T means an S can be used where T is expected under the rules of a type system. Width subtyping of immutable records permits a record containing additional fields to satisfy an interface requiring fewer fields.

~~~typescript
type Named = { name: string };
function greet(x: Named): string { return "Hello " + x.name; }
const user = { name: "Ada", id: 42 };
console.log(greet(user));
~~~

**Why:** Clients often depend on a small interface rather than full implementation details. **When:** Use subtyping for heterogeneous values sharing a contract. Nominal subtyping relies on declarations; structural subtyping relies on shape. Neither alone proves behavioral contracts.

## 2. Function variance

If B <: A and R <: S, then A → R <: B → S. A substitute function can accept at least the requested inputs and return at least as specific a result. Parameter positions are contravariant; result positions covariant.

~~~python
class Animal: pass
class Dog(Animal): pass
def accept_animal(x: Animal) -> Dog:
    return Dog()
# A caller requiring Dog -> Animal may use accept_animal.
~~~

**Why:** Narrower parameters can reject arguments the client is entitled to pass. **When:** Check callback assignments, container interfaces and generic APIs.

## 3. Declarative versus algorithmic subtyping

Reflexivity and transitivity express useful mathematical properties, but a naive recursive implementation of transitivity would have to guess an intermediate type. Syntax-directed algorithms instead compare constructors directly and prove equivalence to declarative rules when possible.

~~~python
def record_subtype(s, t):
    # Simplified immutable records with exact field types.
    return all(k in s and s[k] == v for k, v in t.items())
assert record_subtype({"name": "Str", "id": "Int"}, {"name": "Str"})
~~~

**Why:** A declarative relation need not be a practical algorithm. **When:** Design algorithmic rules when implementing a checker.

## 4. Objects

Objects combine state and behavior; method interfaces can expose operations while hiding representation. Dynamic dispatch selects behavior at runtime. Inheritance can reuse implementation, but is not identical to subtyping.

**Why:** Encapsulation limits coupling. **When:** Choose interfaces and composition where implementation inheritance would create fragile dependencies.

## Exam practice

If Dog <: Animal, is (Dog→Dog) <: (Animal→Animal)? **Answer:** Not in general: a caller could supply a Cat. (Animal→Dog) is a subtype under the standard function rule.
