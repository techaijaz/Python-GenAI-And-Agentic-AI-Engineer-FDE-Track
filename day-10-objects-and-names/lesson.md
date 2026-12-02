# Day 10: Everything is an Object + Names vs Objects

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 2, Day 10
>
> **Verified on:** Windows, CPython 3.14.6, uv 0.11.29, mypy 2.4.1. Saare examples chalaye hain; outputs asli hain.
> **Note:** `id()`, `getsizeof` aur refcount ke numbers CPython ke implementation details hain (version/platform ke hisaab se badalte hain). Classes ka sirf `type()` se zikr hai; poori OOP Phase 3 me.
> **Code files:** `day10/prove_objects.py`, `day10/puzzles.py` (type hints ke saath, `mypy --strict` pass).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum seekhenge ki Python me har cheez object hai (`PyObject`: refcount, type, value), `id()`/`type()`/`type(type)`, `is` vs `==`, **assignment = binding** (variable ek naam hai, box nahi), aliasing, mutable vs immutable, shallow vs deep copy, aur "pass by object reference".

**Kyun:** Python ke sabse mehenge bugs yahin se aate hain: ek patient record dict do encounters ne share kar liya aur ek ka edit doosre me dikh gaya. Agents me `messages`/`state` dicts ka galat copy, ya default list ka share hona wahi bug hai. Ye samajh Day 11-12 (memory, refcount, GC) ki buniyaad bhi hai.

---

## 2. Theory

### 2.1 Everything is an object: `PyObject`, `id()`, `type()`, `type(type)`

**Concept:** Python me jo bhi tum use karte ho (number, string, function, class, module, `None`) wo ek **object** hai jiske paas teen cheezein hoti hain: **identity** (`id`), **type**, aur **value**.

**JS/PHP comparison:** JS me primitives (`number`, `string`) objects nahi hain (unke "wrapper" objects hote hain), aur functions special hain. PHP me int/string scalar hain; objects sirf class instances. Python me `5` bhi object hai aur uspar methods hain: `(42).bit_length()` → `6`, `"abc".upper()`. Yahan primitive/object ka farak hi nahi.

```python
import math

def greet(): return "hi"
class Encounter: pass

for label, o in [("int", 42), ("function", greet), ("class", Encounter),
                 ("module", math), ("builtin", len), ("None", None)]:
    print(label, type(o), isinstance(o, object))

print(type(type), type(type) is type)
greet.note = "hi"                  # function par attribute: kyunki function ek object hai
print(greet.__dict__)
```
```
int <class 'int'> True
function <class 'function'> True
class <class 'type'> True
module <class 'module'> True
builtin <class 'builtin_function_or_method'> True
None <class 'NoneType'> True
<class 'type'> True
{'note': 'hi'}
```
- `type(42)` = `int` (ek class), aur `type(int)` = `type`, aur `type(type)` = `type` bhi (`type` apna hi type hai: yahan chain ruk jaati hai).
- Class `Encounter` khud ek object hai jiska type `type` hai (isliye "classes bhi objects hain").
- `int.__mro__` → `(int, object)`: har type ultimately `object` se inherit karta hai.

**Under the hood:** CPython me har object C struct `PyObject` se shuru hota hai, jisme do cheezein hoti hain: **`ob_refcnt`** (reference count) aur **`ob_type`** (type object ka pointer). Uske baad object-specific data (`int` ka digits, `list` ke item pointers...). Maine 3.14.6 (normal build) par ye seedha ctypes se padh ke dekha:
```python
import ctypes, sys
a = []
print(sys.getrefcount(a), ctypes.c_uint32.from_address(id(a)).value)      # 2 1
b = a
print(sys.getrefcount(a), ctypes.c_uint32.from_address(id(a)).value)      # 3 2
tp = ctypes.c_void_p.from_address(id(a) + 8).value
print(tp == id(list))                                                      # True
```
- `id(a)` CPython me object ka **memory address** hota hai (ye implementation detail hai, language ka vaada nahi).
- Address ka pehla hissa refcount (`1` jab sirf `a` naam hai, `2` jab `b = a` bhi). `sys.getrefcount` ek zyada dikhata hai kyunki function call me argument ek aur temporary reference hai.
- Address + 8 par type pointer: `list` ka hi object. (Ye sirf dekhne ke liye hai; ctypes se aise pokh-poke production me mat karo, aur ye layout free-threaded build me alag hai.)

Kuch cheezein bahut "bhaari" hain: `sys.getsizeof(object())` → 16 bytes, `getsizeof(42)` → 28, `getsizeof(1.5)` → 24, `getsizeof(None)` → 16, `getsizeof([])` → 56. Ye **object overhead** hai jo C ke 4 byte `int` se bahut zyada hai (Day 11 me detail).

**Common mistake / gotcha:** `sys.getrefcount(None)` ya chhoti ints ka bada number (`3221225472`) dekh ke ghabrana. 3.12+ me `None`, `True`, chhoti ints jaise **immortal objects** ka refcount fixed hota hai (kabhi 0 nahi hota), isliye number asli count nahi. Refcount ke asli numbers par rely mat karo (Day 12).

---

### 2.2 Names vs objects: assignment = binding, aliasing

**Concept:** `a = [1, 2]` ka matlab "a naam ke dabbe me list rakhi" **nahi**. Matlab: **ek list object banao aur `a` naam ko usse bind (jodo) karo**. Variable ek **naam (label/sticker)** hai jo object ki taraf ishara karta hai. `b = a` naya object nahi banata, **ek aur naam** usi object par laga deta hai (**aliasing**).

```python
a = [1, 2]
b = a
print(a is b, id(a) == id(b))      # True True   -> ek hi object, do naam
b.append(3)
print(a)                           # [1, 2, 3]   -> a me bhi dikha
b = b + [4]                        # + ne NAYA list banaya, b ko usse bind kiya
print(a, b, a is b)                # [1, 2, 3] [1, 2, 3, 4] False
```
Analogy: object ek patient ka **chart (file)** hai; `a` aur `b` do doctors ke paas wahi file ka pointer. Ek ne file me likha to doosre ko dikhega. `b = b + [4]` ka matlab: nayi file banai aur sirf `b` us par shift hua.

**JS/PHP comparison:** JS me objects/arrays ke liye bilkul yahi (reference semantics): `const b = a` dono same array. Farak: JS me primitives value copy lagte hain; Python me **sab kuch binding** hai, par immutable objects me farak dikhta nahi (neeche). PHP arrays **value-copy** (copy-on-write) hote hain, isliye `$b = $a` independent copy deta hai; Python lists me aisa nahi, ye PHP developers ko chaunkata hai.

**Under the hood:** Naam sirf ek dict entry hai (module/class level par `__dict__`, function me fast array slot, Day 9). `a = obj` ka bytecode `STORE_NAME/STORE_FAST`: naam ko object ke pointer se jodo, aur us object ka **refcount +1**. `b = a` bhi refcount badhata hai. Naam hatane (`del a`) ya rebind karne par refcount ghat'ta hai (Day 12). Object naam ke andar "rehta" nahi, naam object ko **point** karta hai.

**Common mistake / gotcha:** `l2 = l1` ko "copy" samajhna. Wo copy nahi, alias hai.

---

### 2.3 `is` vs `==`

**Concept:** `==` **value barabar** hai? (`__eq__`). `is` **same object** hai? (`id` barabar). `is` ko dhaka-chhupa pointer comparison samjho.

```python
l1 = [1, 2]; l2 = [1, 2]
print(l1 == l2, l1 is l2)              # True False   (value same, object alag)
print(None is None)                    # True  -> None ek hi singleton object hai
```
**Kab `is` use karo:** sirf singletons ke liye: `x is None`, `x is True/False` (jarurat kam), `x is not None`. Baaki sab me `==`.

**Under the hood:** `is` ek tez pointer comparison (`id` barabar?) hai aur override nahi ho sakta. `==` method `__eq__` chalata hai jise class badal sakti hai:
```python
class Weird:
    def __eq__(self, other): return True

w = Weird()
print(w == 5, w == None, w is None)    # True True False
```
Isliye `x == None` unreliable hai aur `x is None` sahi (linters bhi yahi kehte hain).

Do ajeeb cheezein jo `==`/`is` ke farak se samajh aati hain:
```python
n = float("nan")
print(n == n, n is n, [n] == [n])      # False True True
```
`nan == nan` hamesha `False` (float ki spec), par `n is n` `True` (wahi object), aur list comparison pehle `is` dekhti hai, isliye `[n] == [n]` `True` aa jaata hai. 

**Common mistake / gotcha:** `is` se value compare karna (`if x is 5`, `if s is "abc"`). Kabhi chal jaata hai kabhi nahi (kyunki chhote ints/strings cache hote hain, Day 11). Python 3.14 literal ke saath `is` par `SyntaxWarning: "is" with 'tuple' literal. Did you mean "=="?` deta hai (maine tuple literal par dekha). Rule: **value ke liye `==`, `None` ke liye `is`**.

---

### 2.4 Mutable vs immutable, shallow vs deep copy

**Concept:**
- **Immutable** (value badal nahi sakti): `int`, `float`, `str`, `tuple`, `bool`, `frozenset`, `bytes`, `None`.
- **Mutable** (jagah par badal sakti hai): `list`, `dict`, `set`, aur aam class instances.

```python
s = "hi"; s2 = s; s += "!"; print(s, s2)      # hi! hi     (str immutable: += ne NAYA string banaya)
i = 5; j = i; i += 1; print(i, j)             # 6 5
li = [1]; lj = li; li += [2]; print(li, lj)   # [1, 2] [1, 2]   (list: += IN-PLACE, alias dikha)
```
Dhyan do: `+=` immutable par naya object banata hai, mutable list par **`__iadd__` in-place** (`list.extend`) chalata hai. Isliye `a += b` aur `a = a + b` list ke liye **alag** cheezein hain.

**Tuple ka mazedaar gotcha:** tuple immutable hai, par uske **andar ki cheezein** nahi:
```python
t = (1, [2, 3])
t[1].append(4); print(t)                # (1, [2, 3, 4])  -> andar wali list badli, tuple ka "identity-wise" content wahi
try:
    t[1] += [5]                         # += pehle list badalta hai, phir tuple me wapas bind karne ki koshish karta hai
except TypeError as e:
    print(e)                            # 'tuple' object does not support item assignment
print(t)                                # (1, [2, 3, 4, 5])  <- error aaya, phir bhi list badal chuki!
```
Immutable ka matlab hai tuple ke **references** nahi badal sakte; jo cheez wo point karta hai wo mutable ho to badal sakti hai.

**Shallow vs deep copy:** (`copy` module)
```python
import copy
rec = {"mrn": "P001", "meds": ["aspirin"], "vitals": {"bp": "120/80"}}
alias   = rec                       # copy nahi, same object
shallow = rec.copy()                # ya copy.copy(rec), dict(rec), {**rec}: upar ka level naya, andar wale SAME objects
deep    = copy.deepcopy(rec)        # poora tree naya

rec["meds"].append("statin")        # andar ki list badli
rec["mrn"] = "P999"                 # upar ka (immutable str) value rebind
print(alias["mrn"], shallow["mrn"], deep["mrn"])        # P999 P001 P001
print(shallow["meds"], deep["meds"])                    # ['aspirin', 'statin'] ['aspirin']
print(shallow["meds"] is rec["meds"], deep["meds"] is rec["meds"])   # True False
```
- **Shallow copy**: container naya, par andar ke elements **wahi objects** (referenced). Upar ka level independent, nested mutable shared.
- **Deep copy**: recursively sab kuch naya. (Memo dict se cycles bhi handle karta hai: `x = []; x.append(x); copy.deepcopy(x)` chalta hai.)
- Slicing `a[:]`, `list(a)`, `a.copy()` sab **shallow** hain.

**Under the hood:** `copy.copy` container ke naye shell me purane items ke references bharta hai (refcounts +1). `deepcopy` har object ke liye `__deepcopy__`/`__reduce_ex__` protocol use karta hai aur ek `memo` dict rakhta hai (id → copy) taaki ek hi object do jagah ho to dubara copy na ho aur cycles na atkein. Immutable objects (`tuple` of immutables, `str`) ko copy karne par **wahi object wapas** milta hai (`copy.copy("abc") is "abc"` → True; optimization).

**Common mistake / gotcha:**
1. **Shallow copy se patient record clone karna** (neeche hands-on ka #3).
2. **`[[0] * 3] * 2`**: andar wali list ke `2` references, **ek hi** list:
```python
grid = [[0] * 2] * 3; grid[0][0] = 1; print(grid)     # [[1, 0], [1, 0], [1, 0]]
grid = [[0] * 2 for _ in range(3)]; grid[0][0] = 1; print(grid)   # [[1, 0], [0, 0], [0, 0]]
```
3. `dict.fromkeys(keys, [])` sab keys ke liye **ek hi** list.
4. `deepcopy` mehenga hai (bade structures par slow); har baar mat chalao, aur sochna ki kya sach me copy chahiye ya naya object banana (`{**rec, "meds": [...]}`).

---

### 2.5 Argument passing: "pass by object reference"

**Concept:** Function ko argument milta hai to **parameter naam usi object se bind hota hai** (na value copy, na C++ jaisa reference-to-variable). Isko "**pass by object reference**" (ya "call by sharing") kehte hain.

```python
def append_x(lst): lst.append("x")          # object ko MUTATE karta hai -> caller ko dikhega
def rebind(lst):   lst = [9]                # sirf local naam ko naye object se bind kiya -> caller par asar nahi
def incr(n):       n += 1                   # int immutable -> naya int, local naam par

v = [1]; append_x(v); print(v)              # [1, 'x']
rebind(v); print(v)                         # [1, 'x']   (badla nahi)
n = 5; incr(n); print(n)                    # 5
```
Aur `+=` vs `+` ka farak function ke andar bhi:
```python
def iadd(lst):     lst += ["new"]           # IN-PLACE: caller ki list badal gayi
def plus(lst):     lst = lst + ["new"]      # naya object, caller safe

a = [1]; iadd(a); print(a)                  # [1, 'new']
b = [1]; plus(b); print(b)                  # [1]
```
Function ke andar `id(o)` bahar ke `id(o)` ke barabar hota hai (`True`): same object, naya naam.

**JS/PHP comparison:** JS me bilkul yahi (objects references ki tarah pass hote hain, primitives immutable): `function f(arr){ arr.push(1) }` caller ko dikhta hai, `arr = []` nahi. PHP me arrays by-value (copy) aur objects by-handle, isliye Python ka sahi mental model "JS jaisa" hai, "PHP arrays jaisa" nahi.

**Under the hood:** Call par parameter ek local variable hai jo caller ke object ko point karta hai (refcount +1). Mutation (`append`) usi object par kaam karta hai jo dono dekhte hain; rebinding (`lst = ...`) sirf local naam ka pointer badalta hai. Isliye Day 5 ka **mutable default bug** bhi isi ka rishtedar hai: default value ek hi object hai jo function object (`__defaults__`) me rehta hai aur har call par usi se bind hota hai.

**Common mistake / gotcha:** Ye sochna ki "pass by value hai, safe hoga". **Function arguments ko mutate karna** side-effect bug ka sabse bada source hai. Ya to naya object return karo (`xs + [1]`), ya function ke naam/docstring me saaf likho ki wo mutate karta hai (jaise `list.sort()` mutate karta hai aur `None` return karta hai, jabki `sorted()` naya list deta hai).

---

## 3. Hands-on

Roadmap task: **Functions/classes/modules sab objects hain, prove karo; aliasing/mutation wale 5 "bug dhundho" puzzles.** Hook: do encounters ne ek hi patient record dict share kar liya, ek ka edit doosre me dikha (copy bug).

### Part A: "Sab kuch object hai" prove karo
**Pehle khud try karo:** `day10/prove_objects.py` me ek `describe(label, obj)` banao jo `type(obj)` aur `isinstance(obj, object)` print kare; usse `42`, ek function, ek class, `math` module, `len`, `None`, `type` par chalao. Phir function par attribute lagao (`greet.note = ...`), `type(type) is type` print karo, aur `sys.getrefcount` dekho.

<details>
<summary>Solution (`day10/prove_objects.py`, verified)</summary>

```python
import math
import sys
from typing import Any


def describe(label: str, obj: Any) -> None:
    print(f"{label:10} type={type(obj).__name__:28} isinstance(object)={isinstance(obj, object)}")


def greet() -> str:
    return "hi"


class Encounter:
    pass


if __name__ == "__main__":
    describe("int", 42)
    describe("function", greet)
    describe("class", Encounter)
    describe("module", math)
    describe("builtin", len)
    describe("None", None)
    describe("type", type)
    print("type(type) is type:", type(type) is type)
    greet.note = "functions par attribute lag sakta hai"  # type: ignore[attr-defined]
    print(greet.__dict__)
    a: list[int] = []
    print("refcount:", sys.getrefcount(a), "(1 variable + 1 getrefcount ka argument)")
```
Output:
```
int        type=int                          isinstance(object)=True
function   type=function                     isinstance(object)=True
class      type=type                         isinstance(object)=True
module     type=module                       isinstance(object)=True
builtin    type=builtin_function_or_method   isinstance(object)=True
None       type=NoneType                     isinstance(object)=True
type       type=type                         isinstance(object)=True
type(type) is type: True
{'note': 'functions par attribute lag sakta hai'}
refcount: 2 (1 variable + 1 getrefcount ka argument)
```
`# type: ignore[attr-defined]` isliye ki `mypy --strict` function par naya attribute pasand nahi karta; runtime me ye chalta hai kyunki function object hai.
</details>

### Part B: 5 "bug dhundho" puzzles
**Pehle khud try karo.** Neeche har snippet ka output **chalaye bina** guess karo, bug batao, aur fix likho:

```python
# 1
def add_note(note, notes=[]):
    notes.append(note); return notes
add_note("pt A: headache"); print(add_note("pt B: cough"))

# 2
grid = [[0] * 3] * 2; grid[0][0] = 1; print(grid)

# 3  (hook)
base = {"mrn": "SYN-001", "allergies": []}
enc1, enc2 = base.copy(), base.copy()
enc1["allergies"].append("penicillin"); print(enc2["allergies"])

# 4
def extend(xs): xs += [1]
mine = [0]; extend(mine); print(mine)

# 5
d = dict.fromkeys(["a", "b"], []); d["a"].append(1); print(d)
```

<details>
<summary>Solution (`day10/puzzles.py`, verified)</summary>

```python
import copy
from typing import Any

type Record = dict[str, Any]


def add_note_buggy(note: str, notes: list[str] = []) -> list[str]:  # noqa: B006  (jaan-boojh ke bug)
    notes.append(note)
    return notes


def add_note_fixed(note: str, notes: list[str] | None = None) -> list[str]:
    notes = [] if notes is None else notes
    notes.append(note)
    return notes


def make_grid_buggy(rows: int, cols: int) -> list[list[int]]:
    return [[0] * cols] * rows


def make_grid_fixed(rows: int, cols: int) -> list[list[int]]:
    return [[0] * cols for _ in range(rows)]


def new_encounter_buggy(base: Record) -> Record:
    return base.copy()  # shallow: allergies list shared


def new_encounter_fixed(base: Record) -> Record:
    return copy.deepcopy(base)


def extend_buggy(xs: list[int]) -> list[int]:
    xs += [1]  # in-place: caller ki list badal gayi
    return xs


def extend_fixed(xs: list[int]) -> list[int]:
    return xs + [1]  # naya object


def defaults_buggy(keys: list[str]) -> dict[str, list[int]]:
    return dict.fromkeys(keys, [])  # sab keys ek hi list


def defaults_fixed(keys: list[str]) -> dict[str, list[int]]:
    return {k: [] for k in keys}


if __name__ == "__main__":
    # 1 mutable default
    add_note_buggy("pt A: headache")
    print("1 buggy:", add_note_buggy("pt B: cough"), "| fixed:", add_note_fixed("pt B: cough"))
    # 2 grid
    g = make_grid_buggy(2, 3)
    g[0][0] = 1
    h = make_grid_fixed(2, 3)
    h[0][0] = 1
    print("2 buggy:", g, "| fixed:", h)
    # 3 patient record shared (copy bug)
    base: Record = {"mrn": "SYN-001", "allergies": []}
    e1, e2 = new_encounter_buggy(base), new_encounter_buggy(base)
    e1["allergies"].append("penicillin")
    print("   (base bhi dirty ho gaya:", base["allergies"], ")")
    base = {"mrn": "SYN-001", "allergies": []}  # fresh record
    f1, f2 = new_encounter_fixed(base), new_encounter_fixed(base)
    f1["allergies"].append("penicillin")
    print("3 buggy e2:", e2["allergies"], "| fixed f2:", f2["allergies"])
    # 4 += in function
    mine = [0]
    extend_buggy(mine)
    other = [0]
    extend_fixed(other)
    print("4 buggy caller list:", mine, "| fixed caller list:", other)
    # 5 dict.fromkeys
    d = defaults_buggy(["a", "b"])
    d["a"].append(1)
    ok = defaults_fixed(["a", "b"])
    ok["a"].append(1)
    print("5 buggy:", d, "| fixed:", ok)
```
Output (`uv run day10/puzzles.py`; type check: `uvx mypy --strict day10/` → `Success: no issues found in 2 source files`):
```
1 buggy: ['pt A: headache', 'pt B: cough'] | fixed: ['pt B: cough']
2 buggy: [[1, 0, 0], [1, 0, 0]] | fixed: [[1, 0, 0], [0, 0, 0]]
   (base bhi dirty ho gaya: ['penicillin'] )
3 buggy e2: ['penicillin'] | fixed f2: []
4 buggy caller list: [0, 1] | fixed caller list: [0]
5 buggy: {'a': [1], 'b': [1]} | fixed: {'a': [1], 'b': []}
```
**Kaaran:**
1. Default list ek hi object (Day 5): `None` default + andar naya list.
2. `[[0]*3] * 2` me andar ki list ke **2 references**: list comprehension se har row alag banao.
3. `dict.copy()` shallow: `allergies` list `base`, `enc1`, `enc2` teeno ke paas **ek hi object**. Ek encounter me allergy likhi, doosre me aur original me bhi dikhi (dekho: `base` bhi dirty ho gaya). Fix: `copy.deepcopy(base)`, ya nested cheez khud nayi banao.
4. `xs += [1]` list ko in-place badalta hai, caller ki list mutate. Fix: `xs + [1]` (naya object).
5. `dict.fromkeys(keys, [])` ek hi `[]` object sab keys ko deta hai. Fix: dict comprehension.

**Dhyan:** puzzle #3 me jab `base` khud dirty ho gaya, to `deepcopy` bhi dirty copy deta hai, isliye fixed test ke liye maine `base` fresh banaya. **Deep copy bug ko rok nahi sakta jo pehle hi ho chuka.** Asli fix shuru se hi sahi copy karna hai.
</details>

### Extra Practice 1 (Easy)
Bina chalaye batao output kya aayega (aur kyun):
```python
a = [1, 2]; b = a; a = a + [3]; print(b)
s = "abc"; s.upper(); print(s)
```

<details>
<summary>Solution</summary>

```
[1, 2]
abc
```
`a = a + [3]` naya list banata hai aur sirf naam `a` ko uspar bind karta hai; `b` purani list ko hi point karta hai. `s.upper()` naya string return karta hai (strings immutable); result kisi naam me nahi gaya, isliye `s` waisa hi.
</details>

### Extra Practice 2 (Medium)
Neeche ka class `Encounter` ke saare objects ke liye ek hi `tags` list banata hai. Bug dhundho, fix likho (`__init__` ka use karna theek hai; classes ka poora detail Phase 3 me).
```python
class Enc:
    tags = []
    def add(self, t): self.tags.append(t)

e1, e2 = Enc(), Enc(); e1.add("x"); print(e2.tags)
```

<details>
<summary>Solution</summary>

Output (bug): `['x']`. Class attribute `tags` ek hi list object hai jo sab instances ke liye shared hai (`Enc.tags is e1.tags` → `True`), bilkul mutable default jaisa. Fix: har instance ko apni list:
```python
class Enc:
    def __init__(self):
        self.tags = []          # har instance ka apna naya list
    def add(self, t): self.tags.append(t)

e1, e2 = Enc(), Enc(); e1.add("x"); print(e2.tags)    # []
```
</details>

---

## 4. AI Connection

**Chat history / agent state ka copy bug.** Agents me ek `messages` list ya `state` dict hota hai jo kai steps/branches me jaata hai. Agar do branches ek hi list/dict share karein (aliasing/shallow copy), to ek branch ka message doosre me chala jaata hai, ya ek user ki history doosre user me leak (Day 5 jaisa). Pattern:
```python
import copy
history = [{"role": "user", "content": "Find patient 7"}]
branch_a = history                       # alias: sirf naam
branch_b = copy.deepcopy(history)        # alag, poora independent
branch_a.append({"role": "assistant", "content": "ok"})
print(len(history), len(branch_b))       # 2 1
```
Isi liye frameworks state ko immutable/nayi copy ke roop me rakhte hain, aur Pydantic models me `model_copy(deep=True)` jaisi cheezein hoti hain (Pydantic yahan install nahi kiya, isliye "not verified"; Phase 5+ me aayega). Aur tools ko arguments dete waqt: function apne arguments ko mutate na kare (`{**args, ...}`), warna LLM ke bheje `args` dict ka dubara log/retry karte waqt purana state bigad jata hai.

---

## 5. Interview Questions

**Q1. `a = b` ke baad `a is b` True kyun? Aliasing bug ka example do.**

<details>
<summary>Answer</summary>

Python me assignment binding hai: `a = b` naya object nahi banata, `a` naam ko usi object se bind kar deta hai jis se `b` bind hai, isliye `id` barabar (`is` True). Mutable object (list/dict) me ek naam se badlaav doosre naam se dikhta hai: `b = a; b.append(3)` se `a` bhi `[..., 3]`. Real example: `enc2 = enc1.copy()` shallow copy hai, nested `allergies` list shared rehti hai, ek encounter ka edit doosre me dikhta hai. Fix: `copy.deepcopy` ya nested cheez nayi banao.
</details>

**Q2. `is` aur `==` me farak? Python pass-by-value hai ya pass-by-reference?**

<details>
<summary>Answer</summary>

`==` value barabar check karta hai (`__eq__`, override ho sakta hai); `is` identity (same object) check karta hai. `is` ko `None` ke liye use karo, values ke liye nahi. Argument passing "pass by object reference" (call by sharing) hai: parameter naam caller ke object se bind hota hai. Mutation (`lst.append`) caller ko dikhta hai, rebinding (`lst = [...]`) nahi. Na ye C jaisa pass-by-value hai, na C++ jaisa pass-by-reference (naam alias nahi hota).
</details>

**Q3. Shallow vs deep copy kya hai? `t = (1, [2]); t[1].append(3)` kyun chalta hai jabki tuple immutable hai?**

<details>
<summary>Answer</summary>

Shallow copy (`copy.copy`, `.copy()`, `a[:]`) naya container banata hai par andar ke elements wahi objects (references) rehte hain; deep copy recursively sab kuch copy karta hai (memo dict se cycles handle). Tuple immutable ka matlab uske **references** nahi badal sakte (kisi position par doosra object nahi daal sakte); par jo list wo point karta hai wo khud mutable hai aur badal sakti hai. (Isi wajah se `t[1] += [4]` error deta hai par list phir bhi badal jaati hai.)
</details>

---

**Agla step:** `day10/` ko `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 11 start karo"**.
