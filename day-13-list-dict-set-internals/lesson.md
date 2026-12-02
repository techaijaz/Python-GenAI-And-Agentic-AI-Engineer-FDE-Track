# Day 13: List, Dict & Set Internals

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 2, Day 13
>
> **Verified on:** Windows, CPython 3.14.6 (normal, GIL wala build), uv 0.11.29, mypy 2.4.1. Saare examples chalaye hain; outputs asli hain.
> **Zaroori note:** List ka growth formula, dict/set ke table sizes aur `getsizeof` ke numbers **CPython ke implementation details** hain jo version/build ke saath badal sakte hain. Neeche ke numbers 3.14.6 ke hain. Timing numbers (ms) har machine par alag aayenge; unka **trend** (kaun kitna tezi se badhta hai) hi seekhne wali cheez hai.
> **Code files:** `day13/list_growth.py`, `day13/mini_dict.py`, `day13/hash_keys.py` (type hints ke saath, `mypy --strict` pass).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum `list`, `dict` aur `set` ko andar se dekhenge: list ek **dynamic array** hai (over-allocation, amortized O(1) `append`), dict/set **hash table** hain (`hash()`, `__hash__`/`__eq__`, compact dict aur insertion order kyun), aur keys hashable kyun honi chahiye. Saath me time complexity table.

**Kyun:** Ye teen structures Python ke 90% kaam ka base hain: chat `messages` (list), patient records (dict), already-processed document IDs (set). "Ye line itni slow kyun hai?" ka jawab aksar yahi hota hai: `x in list` jahan `x in set` hona chahiye tha. Aur "patient MRN ko dict key banana, par `list` kyun nahi" aaj ka roadmap hook hai.

---

## 2. Theory

### 2.1 List: dynamic array, over-allocation, amortized O(1) `append`

**Concept:** `list` ek **dynamic array** hai: ek continuous block jisme **objects ke pointers** hote hain (objects khud nahi). Isliye:
- `lst[i]` O(1) hai (pointer arithmetic: shuru ka address + `i` x 8 bytes).
- Beech me/shuru me daalna (`insert(0, x)`) O(n) hai, kyunki baaki saare pointers ek jagah khiskane padte hain.
- `append` aksar O(1) hai, kyunki list **extra jagah (capacity)** pehle se rakhti hai.

**JS/PHP comparison:** JS `Array` bhi dynamic array hai (V8 ke andar alag-alag representations hain). PHP ka `array` list aur dict **dono ek hi hash-map structure** hai, Python me **alag** types hain: `list` (pointer array) aur `dict` (hash table). Isliye Python me `list` me index se access PHP array se seedha aur sasta hai.

**Over-allocation ko apni aankh se dekho:** `sys.getsizeof` list ka size deta hai (Day 11: sirf pointer array, items nahi). Size se capacity nikaal sakte ho:

```python
import ctypes, sys

PTR = ctypes.sizeof(ctypes.c_void_p)     # 8 bytes (64-bit)
BASE = sys.getsizeof([])                 # 56: khaali list ka header

def capacity(lst):
    return (sys.getsizeof(lst) - BASE) // PTR

lst = []
seen = capacity(lst)
resizes = []
for i in range(1, 101):
    lst.append(i)
    cap = capacity(lst)
    if cap != seen:
        resizes.append((i, cap))        # i-th append par resize hua, nayi capacity cap
        seen = cap
print(resizes)
```
```
[(1, 4), (5, 8), (9, 16), (17, 24), (25, 32), (33, 40), (41, 52), (53, 64), (65, 76), (77, 92), (93, 108)]
```
Dekho: 1st append par capacity **4**, 5th par **8**, 9th par **16**, 17th par **24**, 25th par **32**... Har append par resize **nahi** hota; sirf kuch khaas points par.

**Under the hood:** CPython ka list resize formula (3.14.6 par maine upar ke measured numbers se match kiya, ek `assert` ke saath, `day13/list_growth.py` me):
```python
new_capacity = (newsize + (newsize >> 3) + 6) & ~3
```
Matlab: nayi size + uska **~12.5%** + 6, phir 4 ke multiple tak round down. Example: `newsize = 9` → `9 + 1 + 6 = 16` ✓; `newsize = 17` → `17 + 2 + 6 = 25` → `24` ✓. (Python 3.14.6 par ye formula measure se match hua; kisi aur version me formula/constants alag ho sakte hain.)

**Amortized O(1) kyun:** Resize par saare purane pointers naye block me copy hote hain (O(n) kaam), par ye **kabhi kabhi** hota hai. Maine 100,000 appends ke liye copies ginni (ek simulation, `copies_with_formula`):
```
100,000 appends me elements copy: formula 798,128 | +1 growth 4,999,950,000
formula me append ka average copy: 8.0 per append (O(1) amortized)
```
- Agar har append par capacity sirf **+1** badhti, to ~**5 arab** copies lagti (O(n²)).
- ~12.5% growth se average **8 copies per append**, aur ye number n badhne par bhi 8 hi rehta hai (constant): isliye "amortized O(1)". (Growth factor 1.125 ka matlab average ≈ 1/0.125 = 8; doubling karte to average ~1 hota par memory zyada barbaad hoti.)
- Ye ek **conceptual count** hai: asli `realloc` kabhi block ko jagah par hi badha deta hai, to real kaam isse kam ho sakta hai.

**List shrink bhi hoti hai:** `pop` se length capacity ke aadhe se bahut kam ho jaye to list capacity chhoti kar deti hai (mere run me 100 elements se 10 tak `pop` karne par size 856 → 184 bytes hui; `clear()` par 56). 

**List vs tuple memory:** tuple fixed size hai, uski resize ya extra capacity nahi hoti:
```
n    tuple  list
0       48     56
1       56     72
3       72     88
10     128    136
100    848    856
```
Tuple har case me chhota hai (header chhota + extra capacity nahi). Isliye jo data kabhi badlega nahi (lab values ka ek fixed record), tuple memory aur intent dono me behtar. (Aur tuple hashable bhi ho sakta hai, 2.3 dekho.)

**Common mistake / gotcha:**
1. **`lst.insert(0, x)` / `lst.pop(0)` loop me**: har baar poori list khiskti hai. Maine measure kiya (2000 baar insert+pop, ms me):
```
n=   1000 append+pop    0.92 ms | insert(0)+pop(0)     4.43 ms
n=  10000 append+pop    1.11 ms | insert(0)+pop(0)    38.57 ms
n= 100000 append+pop    0.88 ms | insert(0)+pop(0)   471.07 ms
```
`append+pop` n badhne par bhi ek jaisa (O(1)); `insert(0)` lagbhag 10x n par 10x slow (O(n)). Queue jaise kaam (shuru se nikalna) ke liye `collections.deque` (Day 23).
2. **`x in lst` O(n) hai** (neeche 2.3 me set ke saath compare).
3. **`[[0]*3]*2`** (Day 10) wahi pointer-copy ki baat: list `*` pointers ko copy karti hai, objects ko nahi.

---

### 2.2 Dict aur set: hash table, `hash()`, compact dict

**Concept:** `dict` key se value **O(1) average** me dhoondhta hai, kyunki wo **hash table** hai: key ko ek number (`hash(key)`) me badalo, us number se table ka slot nikalo, seedha wahi dekho. `set` bhi hash table hai, bas bina values ke.

**JS/PHP comparison:**
- JS object ki keys **sirf string/Symbol** hoti hain (number key bhi string ban jaati hai). `Map` kisi bhi cheez ko key bana sakta hai, par objects **reference** se compare hote hain. Python me key **value** se compare hoti hai: do alag tuples `("P1", "north")` ek hi key hain agar barabar hon.
- PHP array key sirf int/string; Python dict me koi bhi **hashable** cheez.

**`hash()` kya hai:**
```python
print(hash(1), hash(1.0), hash(True), hash(-1), hash(-2))
# 1 1 1 -2 -2
print({True: "x", 1: "y", 1.0: "z"})
# {True: 'z'}   <- teeno ek hi key! (1 == 1.0 == True, hash bhi barabar)
```
- `hash(1) == hash(1.0) == hash(True)` aur `1 == 1.0 == True`: isliye dict me teeno **ek hi key** ban jaate hain (pehli key `True` rahi, value aakhri `"z"`). Ye `hash` aur `==` ke rule ka seedha nateeja hai (neeche contract dekho).
- `hash(-1) == -2` (C ke andar `-1` error code hai, isliye `-1` ka hash `-2` kar diya jaata hai). `int` ka hash value mod `2**61 - 1` hota hai (`hash(2**61 - 1)` → `0`, maine dekha).
- **`str` ka hash har process me alag** hota hai (hash randomization, security ke liye: DoS attacks se bachne ke liye). Maine teen baar chalaya:
```
$ python -c "print(hash('abc'), list({'b','a','c'}))"
874591618552285615 ['c', 'a', 'b']
5560069786939677476 ['b', 'c', 'a']
-3680645584345919856 ['c', 'b', 'a']
```
Aur `PYTHONHASHSEED=0` set karo to hash fixed ho jaata hai. **Isliye `hash()` ki value kabhi store/persist mat karo** (DB me, file me); aur `set` ke elements ka order kabhi bharose ka nahi (strings ke liye har run me badalta hai). Pakke fingerprint ke liye `hashlib` (Day 25).

**Under the hood: compact dict.** Python 3.6+ me dict do arrays me bana hai (ise "compact dict" kehte hain, 3.7 se insertion order language ki guarantee):
```
indices (chhota hash table):  [ -, 2, -, 0, -, 1, -, - ]    <- slot -> entries ka index (ya khaali)
entries (dense, insertion order me):
   0: (hash("P001"), "P001", rec1)
   1: (hash("P002"), "P002", rec2)
   2: (hash("P003"), "P003", rec3)
```
- **Lookup `d[key]`:** `h = hash(key)`; slot = `h & (size - 1)`; `indices[slot]` se entry dhoondo; entry me **pehle hash compare**, phir **identity (`is`)**, phir `==`. Match na ho to agla slot (probing: CPython ek "perturb" formula se slots badalta hai, jisme `hash` ke upar ke bits bhi use hote hain).
- **Collision** = do alag keys ka ek hi slot par aana. Probing se handle hota hai.
- **Insertion order kyun?** Kyunki `entries` array me cheezein **daalne ke order me append** hoti hain; iteration us dense array par chalti hai (hash table ke slots par nahi). Purane (non-compact) dict me entries slots me hi bikhri thi, isliye order random tha.
- **Delete:** slot par "tombstone" (DUMMY) lagta hai taaki probe chain na tute, aur `entries` me `None`. (Dobara wahi key daalo to wo **aakhir** me aati hai.)
- **Load factor:** table ~**2/3** bhar jaye to resize (naya table ~3x used, power of 2). Maine dict ke `getsizeof` badalne ke points naape: `(0, 64), (1, 224), (6, 352), (11, 632), (22, 1168), (43, 2264), (86, 4688), (171, 9304)`. Matlab table size 8 (usable 5) 6th insert par bharta hai, 16 (usable 10) 11th par, 32 (21) 22nd par, 64 (42) 43rd par, 128 (85) 86th par, 256 (170) 171st par: **usable = table ka 2/3** ✓.

Is poore mechanism ko samajhne ke liye maine `day13/mini_dict.py` me **MiniDict** banaya (indices + entries + probing + tombstone + resize), jo asli `dict` ke saath order aur values match karta hai (assert ke saath). Sample run:
```
insertion order: ['P001', 'P003', 7, 7.5, ('a', 1), 'P004', 'P005', 'P006', 'P007', 'P002']
table size: 32 | entries array (tombstone dikhega): 11 | live: 10
MiniDict asli dict ke saath match karta hai
```
(`P002` ko delete karke dobara daala, isliye wo order me aakhir me hai. `indices` ki exact list har run me badalti hai kyunki string hash randomized hai; order nahi badalta.)

**Dict vs list memory:** `{i: i for i in range(1000)}` = **36,952** bytes, `list(range(1000))` = 8,056 bytes, `set(range(1000))` = 32,984 bytes (Day 11 ki tarah, sirf container ka size, items alag). Hash table ko extra jagah chahiye hoti hai (empty slots + hash store).

**Set:** dict jaisa hash table, par **compact nahi** (entries seedha table me): isliye set ka koi insertion order nahi. Empty set 216 bytes, 5th element par 728, 19th par 2264, 77th par 8408 (resize points).

**Common mistake / gotcha:**
1. **Dict ko iterate karte waqt size badalna** → `RuntimeError: dictionary changed size during iteration`. (Pehle `list(d)` ya `d.copy()` par iterate karo.)
2. **`set` ka order maanna** ya `dict` ko "unordered" samajhna (ab dict ordered hai, set nahi).
3. **`1`, `1.0`, `True` ko alag keys samajhna** (upar ka example).
4. **Hash randomization ko bhoolna**: kisi test me `list(some_set)` ki fixed output ki umeed.

---

### 2.3 Keys hashable kyun, `__hash__` / `__eq__`, time complexity

**Concept:** Dict key banne ke liye object **hashable** hona chahiye: uska `hash()` hona chahiye aur wo **poori zindagi me same rahe**, aur `==` ke saath **consistent** ho. Rule (**contract**): `a == b` ho to `hash(a) == hash(b)` zaroor ho.

**Immutable builtins** (`int`, `str`, `tuple` of hashables, `frozenset`, `bytes`) hashable hain. **Mutable** (`list`, `dict`, `set`) **nahi**:
```python
for o in ([], {}, set(), (1, [2])):
    try:
        hash(o)
    except TypeError as e:
        print(type(o).__name__, "->", e)
```
```
list -> unhashable type: 'list'
dict -> unhashable type: 'dict'
set -> unhashable type: 'set'
tuple -> unhashable type: 'list'
```
`(1, [2])` tuple bhi unhashable: **tuple tabhi hashable jab uske andar ke sab items hashable**. (Roadmap hook: "`list` key kyun nahi ban sakti" ka jawab yahi hai, aur kyun, neeche dikhata hoon.)

**Kyun mutable ko hashable nahi banate?** Agar key badal sakti hai to uska hash badal jayega, aur dict ne entry purane hash ke slot par rakhi thi: ab lookup galat slot dekhega aur entry **kho jayegi**. Isko apne custom class me jaan-boojh ke todke dekhte hain (`day13/hash_keys.py`):

```python
class MutableKey:
    def __init__(self, mrn): self.mrn = mrn
    def __eq__(self, other): return isinstance(other, MutableKey) and self.mrn == other.mrn
    def __hash__(self): return hash(self.mrn)        # BUG: mutable field par hash

k = MutableKey("A")
store = {k: "record"}
k.mrn = "B"
print(store.get(k), store.get(MutableKey("A")), len(store))
# None None 1     <- 'B' se bhi nahi milta, 'A' se bhi nahi, par dict me entry maujood hai (len 1)
```
- `store.get(k)` ab `hash("B")` se slot dhoondhta hai, wahan entry nahi.
- `store.get(MutableKey("A"))` sahi slot par jata hai, par wahan stored key ka `mrn` ab `"B"` hai, `==` fail.

**Custom class ko hashable banane ke rules** (maine alag alag cases chalaye):
```
1 EqOnly.__hash__: None
  TypeError: cannot use 'EqOnly' as a dict key (unhashable type: 'EqOnly')
2 default (identity): a == b: False | set size: 2
3 GoodKey: True True 1 record
4 mutable key: None None | len: 1 (key dict me hai par khoyi hui)
5 bad contract: False (equal hai par milta nahi)
```
1. **Sirf `__eq__` likho, `__hash__` nahi** → Python `__hash__ = None` kar deta hai, class unhashable. (Isliye dataclass bhi: `@dataclass` (eq=True, non-frozen) ka `__hash__` `None` hota hai.)
2. **Dono nahi likhe (default)** → identity (`id`) se hash/eq: do `Plain("A")` alag keys.
3. **Sahi tareeqa:** immutable field (`_mrn`) par `__hash__` aur `__eq__` dono.
4. **Mutable field par hash** → upar ka khoya hua key.
5. **Contract todna** (`__hash__ = id(self)` par `__eq__` value se) → `BadContract("A") in {BadContract("A")}` → `False`, jabki "equal" hain.

**Performance gotcha (constant hash):** agar `__hash__` har object ke liye `1` return kare, to sab ek hi slot par takraate hain aur dict/set **O(n) per lookup** ho jaata hai:
```
   n=  500 const-hash     68.1 ms | good hash   0.64 ms
   n= 1000 const-hash    289.5 ms | good hash   1.33 ms
   n= 2000 const-hash   1213.8 ms | good hash   3.19 ms
```
n double karo to const-hash ka time ~4x (O(n²) set banana), good hash ka ~2x (O(n)). Isiliye dict "O(1) **average**" hai, **worst case O(n)**.

**Dataclass:** `@dataclass` (non-frozen) `__hash__ = None` deta hai (mutable hai); `@dataclass(frozen=True)` hashable ban jaata hai (`hash(DataFrozen("A")) == hash(DataFrozen("A"))` → `True`). Tuple key bhi common hai: `visits = {("P001", "2025-01-05"): "enc1"}`.

**Time complexity table** (average case, CPython; `n` = elements):

| Operation | list | dict / set | Note |
|---|---|---|---|
| index `lst[i]` / key `d[k]` | O(1) | O(1) avg | worst case dict O(n) (bahut collisions) |
| `append` / `d[k] = v` / `s.add(x)` | O(1) amortized | O(1) amortized | resize kabhi kabhi O(n) |
| `x in container` | **O(n)** | **O(1) avg** | sabse bada fark |
| `insert(0, x)` / `pop(0)` | **O(n)** | - | `deque` (Day 23) O(1) |
| `pop()` (aakhri) | O(1) | `popitem()` O(1) | |
| delete (`del d[k]`, `s.remove`) | `lst.remove(x)` O(n) | O(1) avg | |
| iteration | O(n) | O(n) | dict: insertion order |
| `len()` | O(1) | O(1) | size stored hai |

`in` ka fark measure kiya (200 baar last element dhoondha):
```
n=   1000 list    6.913 ms | set   0.0653 ms
n= 100000 list  572.321 ms | set   0.0563 ms
```
n 100 guna badha to list ~83x slow hui (O(n)), set wahi ka wahi (O(1)).

**Common mistake / gotcha:**
- **List me membership check bar bar** (duplicates dhoondhna, "already seen" check). Set/dict use karo.
- Mutable field par hash, ya `__eq__` bina `__hash__` ke class ko key/set element banana.
- Dict "hamesha O(1)" samajhna: bure hash me worst case O(n).

---

## 3. Hands-on

Roadmap task: **`getsizeof` se list growth dekho; custom class ko dict key banao aur hash todo.** Hook: Patient ID/MRN ko dict key banana; kyun `list` key nahi ban sakti.

**Pehle khud try karo.** `day13/` me:
1. `list_growth.py`:
   - `capacity(lst)` jo `getsizeof` se capacity nikaale; `append` karte hue **resize points** print karo.
   - CPython ka formula `(n + (n >> 3) + 6) & ~3` likh ke dekho ki tumhare measured numbers se match karta hai (`assert`).
   - 100,000 appends me **kitni baar elements copy hue**, formula vs "+1 growth" simulate karo.
   - list vs tuple ka `getsizeof` table, aur `append+pop` vs `insert(0)+pop(0)` ka `timeit`.
2. `hash_keys.py`: ek `Patient`-jaisa class banao aur ye saare cases chalao: (a) sirf `__eq__`, (b) default, (c) sahi `__hash__`+`__eq__` (immutable MRN par), (d) mutable field par hash, (e) contract tootna, (f) constant hash ka time. Har ek ka naam lo aur batao kya hua aur kyun.
3. (Bonus) `mini_dict.py`: ek chhota hash table (indices + entries + probing) jo asli `dict` ke saath order match kare.
4. `uvx mypy --strict day13/` pass karao.

<details>
<summary>Solution: `day13/list_growth.py` (verified)</summary>

```python
import ctypes
import sys
import timeit

PTR = ctypes.sizeof(ctypes.c_void_p)  # pointer size (64-bit par 8)
BASE = sys.getsizeof([])  # khaali list ka header


def capacity(lst: list[int]) -> int:
    """getsizeof se list ki asli capacity (kitne pointers ki jagah allocate hai)."""
    return (sys.getsizeof(lst) - BASE) // PTR


def cpython_formula(newsize: int) -> int:
    """CPython ka list_resize formula (3.14.6 par measured numbers se match kiya)."""
    return (newsize + (newsize >> 3) + 6) & ~3


def growth_table(n: int = 100) -> list[tuple[int, int]]:
    lst: list[int] = []
    seen = capacity(lst)
    resizes: list[tuple[int, int]] = []
    for i in range(1, n + 1):
        lst.append(i)
        cap = capacity(lst)
        if cap != seen:
            resizes.append((i, cap))
            assert cap == cpython_formula(i), (i, cap, cpython_formula(i))
            seen = cap
    return resizes


def copies_with_formula(n: int) -> int:
    cap = 0
    copied = 0
    for size in range(1, n + 1):
        if size > cap:
            copied += size - 1  # purane elements naye block me
            cap = cpython_formula(size)
    return copied


def copies_with_plus_one(n: int) -> int:
    return sum(range(n))  # har append par poori list copy


def tuple_vs_list() -> None:
    print("n    tuple  list")
    for n in (0, 1, 3, 10, 100):
        print(f"{n:<4} {sys.getsizeof(tuple(range(n))):5}  {sys.getsizeof(list(range(n))):5}")


def append_pop(lst: list[int]) -> None:
    lst.append(0)
    lst.pop()


def insert_pop(lst: list[int]) -> None:
    lst.insert(0, 0)  # shuru me daalna: baaki saare elements ek jagah khiskte hain
    lst.pop(0)


def timing() -> None:
    for n in (1_000, 10_000, 100_000):
        lst = list(range(n))
        t_app = timeit.timeit(lambda: append_pop(lst), number=2000)
        t_ins = timeit.timeit(lambda: insert_pop(lst), number=2000)
        print(f"n={n:7} append+pop {t_app * 1e3:7.2f} ms | insert(0)+pop(0) {t_ins * 1e3:8.2f} ms")


if __name__ == "__main__":
    print("empty list:", BASE, "bytes | pointer:", PTR, "bytes")
    print("resize points (append number -> nayi capacity):", growth_table())
    n = 100_000
    print(f"{n:,} appends me elements copy: formula {copies_with_formula(n):,} | +1 growth {copies_with_plus_one(n):,}")
    print(f"formula me append ka average copy: {copies_with_formula(n) / n:.1f} per append (O(1) amortized)")
    tuple_vs_list()
    timing()
```
Output (`uv run day13/list_growth.py`; timing ms har machine par alag):
```
empty list: 56 bytes | pointer: 8 bytes
resize points (append number -> nayi capacity): [(1, 4), (5, 8), (9, 16), (17, 24), (25, 32), (33, 40), (41, 52), (53, 64), (65, 76), (77, 92), (93, 108)]
100,000 appends me elements copy: formula 798,128 | +1 growth 4,999,950,000
formula me append ka average copy: 8.0 per append (O(1) amortized)
n    tuple  list
0       48     56
1       56     72
3       72     88
10     128    136
100    848    856
n=   1000 append+pop    0.92 ms | insert(0)+pop(0)     4.43 ms
n=  10000 append+pop    1.11 ms | insert(0)+pop(0)    38.57 ms
n= 100000 append+pop    0.88 ms | insert(0)+pop(0)   471.07 ms
```
`growth_table` ke andar ka `assert` check karta hai ki formula har resize point par measured capacity se match karta hai: pass hua.
</details>

<details>
<summary>Solution: `day13/hash_keys.py` (verified)</summary>

```python
import timeit
from dataclasses import dataclass


class EqOnly:
    """__eq__ likha, __hash__ nahi: Python __hash__ = None kar deta hai."""

    def __init__(self, mrn: str) -> None:
        self.mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, EqOnly) and self.mrn == other.mrn


class Plain:
    def __init__(self, mrn: str) -> None:
        self.mrn = mrn


class GoodKey:
    """Immutable MRN par hash + eq (contract: a == b to hash(a) == hash(b))."""

    def __init__(self, mrn: str) -> None:
        self._mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, GoodKey) and self._mrn == other._mrn

    def __hash__(self) -> int:
        return hash(self._mrn)


class MutableKey:
    """Bug: hash mutable field par."""

    def __init__(self, mrn: str) -> None:
        self.mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, MutableKey) and self.mrn == other.mrn

    def __hash__(self) -> int:
        return hash(self.mrn)


class BadContract:
    """Bug: equal objects, alag hash."""

    def __init__(self, mrn: str) -> None:
        self.mrn = mrn

    def __eq__(self, other: object) -> bool:
        return isinstance(other, BadContract) and self.mrn == other.mrn

    def __hash__(self) -> int:
        return id(self)


class ConstHash:
    """Bug (performance): sab ka ek hi hash, har lookup O(n)."""

    def __init__(self, v: int) -> None:
        self.v = v

    def __eq__(self, other: object) -> bool:
        return isinstance(other, ConstHash) and self.v == other.v

    def __hash__(self) -> int:
        return 1


@dataclass
class DataDefault:
    mrn: str


@dataclass(frozen=True)
class DataFrozen:
    mrn: str


def demo() -> None:
    print("1 EqOnly.__hash__:", EqOnly.__hash__)
    try:
        {EqOnly("A"): 1}
    except TypeError as e:
        print("  TypeError:", e)

    a, b = Plain("A"), Plain("A")
    print("2 default (identity):", "a == b:", a == b, "| set size:", len({a, b}))

    x, y = GoodKey("A"), GoodKey("A")
    print("3 GoodKey:", x == y, hash(x) == hash(y), len({x, y}), {x: "record"}[y])

    k = MutableKey("A")
    store = {k: "record"}
    k.mrn = "B"
    print("4 mutable key:", store.get(k), store.get(MutableKey("A")), "| len:", len(store), "(key dict me hai par khoyi hui)")

    print("5 bad contract:", BadContract("A") in {BadContract("A")}, "(equal hai par milta nahi)")

    print("6 constant hash (set banane ka time):")
    for n in (500, 1000, 2000):
        t_bad = timeit.timeit(lambda: {ConstHash(i) for i in range(n)}, number=1)
        t_good = timeit.timeit(lambda: {GoodKey(str(i)) for i in range(n)}, number=1)
        print(f"   n={n:5} const-hash {t_bad * 1e3:8.1f} ms | good hash {t_good * 1e3:6.2f} ms")

    print("7 dataclass:", "default __hash__ =", DataDefault.__hash__,
          "| frozen hashable:", hash(DataFrozen("A")) == hash(DataFrozen("A")))

    visits = {("P001", "2025-01-05"): "enc1"}  # tuple key: immutable items to chalta hai
    print("8 tuple key:", visits[("P001", "2025-01-05")])
    try:
        {("P001", ["x"]): 1}
    except TypeError as e:
        print("   tuple me list ho to:", e)


if __name__ == "__main__":
    demo()
```
Output:
```
1 EqOnly.__hash__: None
  TypeError: cannot use 'EqOnly' as a dict key (unhashable type: 'EqOnly')
2 default (identity): a == b: False | set size: 2
3 GoodKey: True True 1 record
4 mutable key: None None | len: 1 (key dict me hai par khoyi hui)
5 bad contract: False (equal hai par milta nahi)
6 constant hash (set banane ka time):
   n=  500 const-hash     68.1 ms | good hash   0.64 ms
   n= 1000 const-hash    289.5 ms | good hash   1.33 ms
   n= 2000 const-hash   1213.8 ms | good hash   3.19 ms
7 dataclass: default __hash__ = None | frozen hashable: True
8 tuple key: enc1
   tuple me list ho to: cannot use 'tuple' as a dict key (unhashable type: 'list')
```
**Kaaran:** (1) `__eq__` define karte hi `__hash__` `None` (unhashable). (2) default me identity: do alag objects. (3) immutable `_mrn` par hash/eq: sahi. (4) hash badal gaya, entry khoyi. (5) equal objects ka alag hash: set unhe equal nahi maanta. (6) sab collide, O(n²). (7) `@dataclass` mutable hai, isliye hash nahi; `frozen=True` ke saath hashable.
</details>

<details>
<summary>Bonus: `day13/mini_dict.py` (verified)</summary>

Poora code `day13/mini_dict.py` me hai (~100 lines). Mukhya hissa:
- `indices`: chhota hash table (slot → `entries` ka index, `EMPTY = -1`, `DUMMY = -2` tombstone).
- `entries`: `(hash, key, value)` insertion order me.
- `_probe`: `i = h & mask`, phir `perturb >>= 5; i = (5*i + perturb + 1) & mask` (CPython jaisa); match = **pehle hash, phir identity, phir `==`**.
- `__setitem__`: 2/3 load se zyada ho to `_resize` (naya size ~3x live, power of 2).
- `__delitem__`: slot par `DUMMY`, `entries[ix] = None`.

`__main__` me asli `dict` ke saath `assert list(d) == list(ref)` aur values ka match check hai. Output:
```
insertion order: ['P001', 'P003', 7, 7.5, ('a', 1), 'P004', 'P005', 'P006', 'P007', 'P002']
table size: 32 | entries array (tombstone dikhega): 11 | live: 10
MiniDict asli dict ke saath match karta hai
```
Ye sirf model hai: asli `dict` C me bahut optimized hai (key-sharing dicts, chhote integer indices, specialized lookups). (`uvx mypy --strict day13/` → `Success: no issues found in 3 source files`.)
</details>

### Extra Practice 1 (Easy)
`mrns = ["P3", "P1", "P3", "P2", "P1"]` se duplicates hata ke **pehle aane ke order me** unique MRNs ki list banao (ek line). Aur set se banane par order kyun nahi bachta?

<details>
<summary>Solution</summary>

```python
mrns = ["P3", "P1", "P3", "P2", "P1"]
print(list(dict.fromkeys(mrns)))      # ['P3', 'P1', 'P2']
print(sorted(set(mrns)))              # ['P1', 'P2', 'P3']   (set ka order bharose ka nahi, isliye sorted)
```
`dict.fromkeys` keys ko insertion order me rakhta hai aur duplicate key dobara aane par naya slot nahi banata. `set` me koi insertion order nahi (strings ka order har run me badalta hai, hash randomization).
</details>

### Extra Practice 2 (Medium)
(a) `first_duplicate(items)` do tareeqon se likho: `seen` ko **list** banake, aur `seen` ko **set** banake. 5001 elements (aakhir me ek duplicate) par `timeit` karo. (b) `@dataclass(frozen=True) PatientKey(mrn, facility)` banao aur use dict key ki tarah use karo; non-frozen dataclass key banane par kya error aata hai?

<details>
<summary>Solution</summary>

```python
from dataclasses import dataclass
import timeit

def first_duplicate_set(items):
    seen = set()
    for x in items:
        if x in seen:
            return x
        seen.add(x)
    return None

def first_duplicate_list(items):
    seen = []
    for x in items:
        if x in seen:
            return x
        seen.append(x)
    return None

data = [f"MRN{i}" for i in range(5000)] + ["MRN0"]
print(first_duplicate_set(data), first_duplicate_list(data))          # MRN0 MRN0
print(f"set {timeit.timeit(lambda: first_duplicate_set(data), number=20) * 1e3:.1f} ms | "
      f"list {timeit.timeit(lambda: first_duplicate_list(data), number=20) * 1e3:.1f} ms")
# set 61.8 ms | list 9423.2 ms     (20 baar chalane ka total; ~3 ms vs ~470 ms ek call)

@dataclass(frozen=True)
class PatientKey:
    mrn: str
    facility: str

records = {PatientKey("P1", "north"): "rec-A", PatientKey("P1", "south"): "rec-B"}
print(records[PatientKey("P1", "south")], len(records))               # rec-B 2

@dataclass
class Bad:
    mrn: str
try:
    {Bad("x"): 1}
except TypeError as e:
    print(e)                                                           # cannot use 'Bad' as a dict key (unhashable type: 'Bad')
```
List wala O(n²) hai (har `in` O(n), n baar), set wala O(n): ~150x ka farak is size par. `frozen=True` dataclass ka `__hash__` fields se banta hai aur object immutable hota hai, isliye dict key ke liye safe.
</details>

---

## 4. AI Connection

**1. Chunk/document dedupe (RAG ingestion).** Same policy text kai documents me aa sakta hai. Content ka hash key bana ke dict me daalo, duplicate khud hat jaate hain:
```python
import hashlib
chunks = ["a policy text", "b policy", "a policy text"]
uniq = {hashlib.sha256(c.encode()).hexdigest(): c for c in chunks}
print(len(uniq), list(uniq.values()))      # 2 ['a policy text', 'b policy']
```
(Pakka hash `hashlib` se, `hash()` se nahi: `hash()` process ke saath badalta hai, 2.2. `hashlib` Day 25 me detail me.)

**2. Cache key.** LLM response/embedding cache ki key ek tuple hoti hai (`(prompt, model, temperature)`), jo hashable hai:
```python
cache = {("hi", "m1", 0.0): "resp"}
print(cache.get(("hi", "m1", 0.0)), cache.get(("hi", "m1", 0)), cache.get(("hi", "m1", 0.1)))
# resp resp None
```
Dhyan: `temperature` `0` aur `0.0` **ek hi key** hain (`1 == 1.0` waali baat). Aur key me kabhi `list`/`dict` (jaise messages ki list) mat rakho: unhe `tuple` ya JSON string/hash me badlo.

**3. "Already processed" set.** `processed_ids = set()`; `doc_id in processed_ids` O(1). List me rakho to jaise jaise ids badhengi har check dheema hoga (2.3 ka 83x).

**4. Chat history.** `messages.append(...)` O(1) amortized hai. Par "sabse purana message hatao" (`messages.pop(0)`) O(n) hai: lambi chat me sliding window ke liye `collections.deque(maxlen=...)` (Day 23).

**5. JSON aur dict ka order.** JSON object ki keys ka order dict me **insertion order** me bachta hai (3.7+), isliye LLM ka structured output padhte waqt keys ka order stable rehta hai. (Ye mock/concept hai; asli LLM Phase 8 me.)

---

## 5. Interview Questions

**Q1. `list.append` amortized O(1) kyun hai? List ke andar kya hota hai?**

<details>
<summary>Answer</summary>

List ek dynamic array hai: objects ke pointers ka continuous block, jisme `allocated` capacity `size` se zyada hoti hai. `append` par jagah bachi ho to bas pointer likhna (O(1)); jagah khatam ho to bada block lekar saare pointers copy karte hain (O(n)), par capacity ~12.5% (+ chhota constant) badhti hai, isliye resize kabhi kabhi hota hai aur n appends ka total copy-kaam O(n) rehta hai, yaani average per append constant (amortized O(1)). CPython 3.14.6 par maine `(n + (n >> 3) + 6) & ~3` formula measured capacities se match kiya (100,000 appends par average ~8 pointer copies). `insert(0, x)` O(n) hai kyunki saare pointers khiskte hain.
</details>

**Q2. `list` dict key kyun nahi ban sakti? Custom class ko key banane ke liye kya karna padta hai?**

<details>
<summary>Answer</summary>

Dict key ka hash poori zindagi same rehna chahiye aur `==` ke saath consistent (`a == b` ⇒ `hash(a) == hash(b)`). List mutable hai: badalne par uska content (aur hash) badal jata, aur dict ne entry purane hash ke slot par rakhi hoti, to lookup entry kho deta. Isliye `list.__hash__` `None` hai (`TypeError: unhashable type`). Custom class me `__eq__` aur `__hash__` **dono** immutable fields par likhne padte hain; sirf `__eq__` likhne par `__hash__` `None` ho jaata hai; mutable field par hash karne se key kho jaati hai (maine demo kiya: `get` dono taraf `None`). `@dataclass(frozen=True)` ye sab apne aap sahi kar deta hai.
</details>

**Q3. Dict internally kaise kaam karta hai? Insertion order kyun bachta hai, aur dict O(1) kyun hai (aur kab nahi)?**

<details>
<summary>Answer</summary>

Compact dict: ek chhota `indices` hash table (slot → entries ka index) aur ek dense `entries` array jisme `(hash, key, value)` insertion order me append hote hain. Lookup: `hash(key)` se slot, phir entry me pehle hash, phir `is`, phir `==` compare; collision par probing se agla slot. Iteration dense `entries` par chalti hai, isliye insertion order bachta hai (3.7+ me guarantee). ~2/3 load par table resize hota hai (maine `getsizeof` ke points se dekha). Average O(1), par agar bahut keys ka hash collide ho (jaise `__hash__` constant) to har lookup O(n) ho jaata hai, aur `hash` randomization (str) hone se set/dict ke bahar ka order bharose ka nahi.
</details>

---

**Agla step:** `day13/` ko `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 14 start karo"**.
