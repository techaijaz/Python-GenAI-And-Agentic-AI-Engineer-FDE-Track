# Day 04: Collections & Comprehensions

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 1, Day 4
>
> **Verified on:** Windows, Python 3.14.6. Saare examples aur exercise solutions maine chalake dekhe hain; outputs asli hain. `getsizeof` ke numbers version/machine ke hisaab se alag ho sakte hain.
> **Type hints:** Day 8 se pehle nahi use karte, isliye code me nahi hain.

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum Python ke 4 core collections (`list`, `tuple`, `dict`, `set`), unpacking, comprehensions, aur `enumerate`/`zip`/`sorted`/`any`/`all` seekhenge. Ye Python ka sabse zyada use hone wala hissa hai.

LLM apps me chat `messages` ek list of dicts hai, API responses dicts hain, aur patient/claims data records ki lists. Aaj ki cheezein har din tum likhoge.

---

## 2. Theory

### 2.1 `list`

**Concept:** Ordered, mutable collection. JS ke array jaisa.

**JS/PHP comparison:**
| JS | Python |
|---|---|
| `arr.push(x)` | `lst.append(x)` |
| `arr.length` | `len(lst)` |
| `arr.slice(1, 4)` | `lst[1:4]` |
| `arr.sort()` (array ko badalta hai, aur **string order** me sort karta hai) | `lst.sort()` (in-place, `None` return) / `sorted(lst)` (naya list) |

**Under the hood:** List ek **dynamic array** hai: ek bada block jisme objects ke *references* rakhe hote hain, aur jaroorat par badhta hai (Day 13 me over-allocation aur O(1) amortized `append` detail me). Isliye ek list me alag-alag types rakh sakte ho.

```python
nums = [3, 1, 4, 1, 5]
nums.append(9)
nums.extend([2, 6])
nums.insert(0, 7)
print(nums, len(nums), nums[1:4], nums[::-1], nums[-1])
print(nums.pop(), nums.pop(0), nums.remove(1), nums)
print(nums.index(4), nums.count(5), 5 in nums)
```
```
[7, 3, 1, 4, 1, 5, 9, 2, 6] 9 [3, 1, 4] [6, 2, 9, 5, 1, 4, 1, 3, 7] 6
6 7 None [3, 4, 1, 5, 9, 2]
1 1 True
```
`remove(x)` sirf **pehla** match hatata hai, aur `None` return karta hai.

**sort vs sorted:**
```python
nums = [3, 4, 1, 5, 9, 2]
r = nums.sort()
print(r, nums)                              # None [1, 2, 3, 4, 5, 9]
print(sorted([3, 1, 2], reverse=True))      # [3, 2, 1]
print(sorted([10, 9, 1]), sorted(["10", "9", "1"]))
```
```
None [1, 2, 3, 4, 5, 9]
[3, 2, 1]
[1, 9, 10] ['1', '10', '9']
```

**Common mistake / gotcha (2):**
1. `nums = nums.sort()` likhna: `sort()` `None` deta hai, list gayab. Naya list chahiye to `sorted()`.
2. **`[[0]*3]*3` ek trap hai:** teen rows **ek hi list object** ke references hain.
   ```python
   grid = [[0] * 3] * 3
   grid[0][0] = 1
   print(grid)               # [[1, 0, 0], [1, 0, 0], [1, 0, 0]]  (teeno badal gaye!)
   grid2 = [[0] * 3 for _ in range(3)]
   grid2[0][0] = 1
   print(grid2)              # [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
   ```
   Wajah Day 10 me detail (names vs objects). Abhi yaad rakho: mutable cheezon ko `*` se mat dohrao.

---

### 2.2 `tuple`

**Concept:** Ordered, **immutable** collection. Chhoti, fixed records ke liye (jaise `(x, y)`, ya function se kai values return karna).

**JS comparison:** JS me tuple nahi hota (TypeScript me type hai). `Object.freeze([1,2])` ke kareeb.

```python
t = (1, 2, 3)
single = (1,)
not_tuple = (1)
print(type(single), type(not_tuple), t[0], len(t))
try:
    t[0] = 9
except TypeError as e:
    print("TypeError:", e)
```
```
<class 'tuple'> <class 'int'> 1 3
TypeError: 'tuple' object does not support item assignment
```
- Ek element wale tuple me **comma zaroori** hai: `(1,)`. `(1)` sirf bracket hai, int hai.

**Under the hood:** Tuple immutable hai, isliye list se chhota aur thoda tez hota hai, aur **hashable** ho sakta hai (dict key ban sakta hai, agar andar ki cheezein bhi hashable hon):
```python
import sys
print(sys.getsizeof([1, 2, 3]), sys.getsizeof((1, 2, 3)))   # 88 72
print({(1, 2): "ok"})
```

**Common mistake / gotcha:** Tuple "immutable" ka matlab uski *apni* slots nahi badal sakti, par andar ka mutable object badal sakta hai:
```python
inner = ([1], 2)
inner[0].append(99)
print(inner)       # ([1, 99], 2)
```

---

### 2.3 `dict`

**Concept:** Key-value mapping. JS ke object/`Map` jaisa, PHP ke associative array jaisa.

**JS/PHP comparison:** JS object me key string/symbol hoti hai; Python dict me koi bhi **hashable** cheez key ban sakti hai (str, int, tuple). Python 3.7+ me dict **insertion order** yaad rakhta hai (guaranteed).

```python
d = {"role": "user", "content": "hi"}
d["id"] = 7
print(d, d["role"], d.get("x"), d.get("x", "default"), "role" in d)
try:
    d["missing"]
except KeyError as e:
    print("KeyError:", e)
print(list(d.keys()), list(d.values()), list(d.items()))
for k, v in d.items():
    print(k, "=", v)
```
```
{'role': 'user', 'content': 'hi', 'id': 7} user None default True
KeyError: 'missing'
['role', 'content', 'id'] ['user', 'hi', 7] [('role', 'user'), ('content', 'hi'), ('id', 7)]
role = user
content = hi
id = 7
```
- `d["key"]` missing par `KeyError` deta hai. `d.get("key")` `None` (ya diya hua default) deta hai.
- Merge: `{**d, "content": "bye"}` ya `d | {"x": 1}`:
```python
d.pop("id")
merged = {**d, "content": "bye"}
print(merged, d | {"x": 1})
```
```
{'role': 'user', 'content': 'bye'} {'role': 'user', 'content': 'hi', 'x': 1}
```
(Upar ke run me `d` me `lang` bhi tha; yahan sirf idea samjho: `{**a, **b}` dono ko jodta hai, baad wala jeetta hai.)

**Under the hood:** Dict ek **hash table** hai. Key ka `hash()` nikalke slot dhoondha jaata hai, isliye lookup lagbhag O(1) hai (Day 13 me detail). Isi wajah se key **hashable** honi chahiye:

```python
try:
    {[1, 2]: "v"}
except TypeError as e:
    print("TypeError:", e)
```
```
TypeError: cannot use 'list' as a dict key (unhashable type: 'list')
```
List mutable hai, uska hash badal sakta hai, isliye allowed nahi.

**Common mistake / gotcha:** `d["key"]` par bharosa karna jab key ho bhi sakti hai ya nahi. Optional fields (jaise API response me) ke liye `d.get("key")` use karo.

---

### 2.4 `set`

**Concept:** Unordered, **unique** elements ka collection. JS ke `Set` jaisa.

```python
s = {1, 2, 3, 3, 2}
print(s, type({}), type(set()))
a, b = {1, 2, 3}, {3, 4}
print(a | b, a & b, a - b, a ^ b, 2 in a, a <= {1, 2, 3, 4})
```
```
{1, 2, 3} <class 'dict'> <class 'set'>
{1, 2, 3, 4} {3} {1, 2} {1, 2, 4} True True
```
- `{}` **khali dict** hai, khali set nahi. Khali set ke liye `set()`.
- `|` union, `&` intersection, `-` difference, `^` symmetric difference, `<=` subset.
- `x in some_set` bahut tez hai (hash table), `x in some_list` dheere hai (har item dekhta hai).

**Under the hood:** Set bhi hash table hai (dict jaisa, bina values ke), isliye elements hashable hone chahiye (`{[1]}` `TypeError` deta hai).

**Common mistake / gotcha:** **Set ka order guaranteed nahi hai.** `list(set([...]))` se duplicates hat jaate hain par order badal sakta hai (maine dekha: ek check jisme order assume kiya tha, `False` aaya). Order chahiye to ye pattern:
```python
def dedupe_keep_order(items):
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result
```
(Ya dict ke keys use karo, kyunki dict ka order guaranteed hai: `list(dict.fromkeys(items))`.)

---

### 2.5 Slicing aur unpacking

Slicing `[start:stop:step]` Day 3 me dekhi, list/tuple/str sab par same. Ab **unpacking** (JS ke destructuring jaisa, par zyada powerful):

```python
a, b = 1, 2
a, b = b, a                       # swap, temp variable nahi chahiye
print(a, b)                       # 2 1

first, *rest = [10, 20, 30, 40]
print(first, rest)                # 10 [20, 30, 40]
*init, last = [10, 20, 30, 40]
print(init, last)                 # [10, 20, 30] 40
head, *mid, tail = "abcde"
print(head, mid, tail)            # a ['b', 'c', 'd'] e
x, (y, z) = 1, (2, 3)             # nested
print(x, y, z)                    # 1 2 3

print([*[1, 2], *[3]], {**{"a": 1}, **{"b": 2}})   # [1, 2, 3] {'a': 1, 'b': 2}
```
`*name` baaki sab elements ek **list** me le leta hai.

**Common mistake / gotcha:** Count match na hona:
```python
try:
    p, q = [1, 2, 3]
except ValueError as e:
    print("ValueError:", e)
# ValueError: too many values to unpack (expected 2, got 3)
```
Python me ye silent `undefined` nahi deta (JS ke destructuring jaisa), seedha error deta hai. Ye achha hai.

---

### 2.6 Comprehensions

**Concept:** Ek line me naya list/dict/set banana, loop + condition ke saath.

**JS comparison:** JS me `arr.map(...).filter(...)`. Python me comprehension zyada Pythonic mani jaati hai.

```python
print([n * n for n in range(6)])                       # [0, 1, 4, 9, 16, 25]
print([n for n in range(10) if n % 2 == 0])             # [0, 2, 4, 6, 8]
print({w: len(w) for w in ["a", "bb", "ccc"]})          # {'a': 1, 'bb': 2, 'ccc': 3}
print({n % 3 for n in range(10)})                       # {0, 1, 2}
print([(i, j) for i in range(2) for j in range(2)])     # [(0, 0), (0, 1), (1, 0), (1, 1)]
print(["even" if n % 2 == 0 else "odd" for n in range(4)])   # ['even', 'odd', 'even', 'odd']
```
Pattern: `[expression for item in iterable if condition]`. `if` condition filter karta hai (end me), `x if cond else y` expression ke andar value chunta hai (aage).

**Under the hood:** List comprehension apne **alag scope** me chalta hai, isliye loop variable bahar leak nahi hota:
```python
squares = [i for i in range(3)]
try:
    print(i)
except NameError as e:
    print("NameError:", e)        # name 'i' is not defined
```
Aur `[]` ki jagah `()` likhne par **generator expression** banta hai (lazy, memory bachata hai, Day 14):
```python
gen = (n * n for n in range(3))
print(gen, list(gen))
# <generator object <genexpr> at 0x...> [0, 1, 4]
```

**Common mistake / gotcha:** Bahut lambi ya nested comprehension likhna jo padhne me mushkil ho. Agar ek line me samajh na aaye to normal `for` loop likho.

---

### 2.7 `enumerate`, `zip`, `sorted(key=...)`, `any`/`all`

```python
for i, name in enumerate(["a", "b", "c"], start=1):
    print(i, name)                  # 1 a / 2 b / 3 c

print(list(zip([1, 2, 3], ["x", "y"])))            # [(1, 'x'), (2, 'y')]  (chhoti list par ruk jaata hai)
keys, vals = ["id", "name"], [1, "Asha"]
print(dict(zip(keys, vals)))                       # {'id': 1, 'name': 'Asha'}
pairs = [(1, "a"), (2, "b")]
nums2, letters = zip(*pairs)                       # "unzip"
print(nums2, letters)                              # (1, 2) ('a', 'b')

try:
    list(zip([1, 2, 3], ["x", "y"], strict=True))
except ValueError as e:
    print("ValueError:", e)         # zip() argument 2 is shorter than argument 1
```
- `enumerate` index + value deta hai (JS `arr.entries()` / `forEach((v, i))`).
- `zip` lists ko parallel chalata hai, **sabse chhoti par ruk jaata hai** (silent data loss ho sakta hai). Lengths barabar honi chahiye to `strict=True` lagao.

**`sorted(key=...)`:** `key` ek function hai jo har item se "sort ki value" nikalta hai (`lambda` ek chhota unnamed function hai; Day 5 me detail):

```python
words = ["banana", "fig", "apple", "kiwi"]
print(sorted(words))
print(sorted(words, key=len))
print(sorted(words, key=len, reverse=True))
people = [{"name": "Asha", "age": 31}, {"name": "Ravi", "age": 25}, {"name": "Neha", "age": 31}]
print(sorted(people, key=lambda p: (-p["age"], p["name"])))
print(sorted({"b": 2, "a": 1}.items(), key=lambda kv: kv[1], reverse=True))
print(max(words, key=len), min(words))
```
```
['apple', 'banana', 'fig', 'kiwi']
['fig', 'kiwi', 'apple', 'banana']
['banana', 'apple', 'kiwi', 'fig']
[{'name': 'Asha', 'age': 31}, {'name': 'Neha', 'age': 31}, {'name': 'Ravi', 'age': 25}]
[('b', 2), ('a', 1)]
banana apple
```
- Sort **stable** hai: barabar wale items apna original order rakhte hain.
- Tuple key `(-age, name)` se "age ghatta, phir naam badhta" jaisa multi-level sort milta hai.

**`any` / `all`:**
```python
print(any([]), all([]), any([0, "", 3]), all([1, "a", []]))   # False True True False
print(any(w.startswith("k") for w in words), all(len(w) > 2 for w in words))   # True True
```
Gotcha: `all([])` **True** hota hai (koi counter-example nahi), aur `any([])` False.

---

### 2.8 Do aur bade gotchas

**1. Copy nahi hota, alias banta hai:**
```python
a1 = [1, 2]
a2 = a1            # naya list nahi, wahi list ka doosra naam
a3 = a1.copy()     # sach me alag list (shallow copy)
a1.append(3)
print(a2, a3)      # [1, 2, 3] [1, 2]
```
(Names vs objects ka poora concept Day 10 me.)

**2. Loop ke dauraan list badalna:**
```python
items = [2, 4, 6, 8]
for it in items:
    if it % 2 == 0:
        items.remove(it)
print(items)       # [4, 8]   (sab hatna chahiye tha!)

print([it for it in [2, 4, 6, 8] if it % 2 != 0])   # [] (sahi tareeka: nayi list banao)
```
Loop ke beech me list se hatane par index khisak jaata hai aur kuch items skip ho jaate hain. Nayi list banao (comprehension).

---

## 3. Hands-on

**Task (roadmap):** Ek paragraph se word frequency counter + top 10 words.

### Pehle khud try karo
`day04/word_freq.py` me `word_frequency(text, top_n=10)` likho:
1. Text ko lowercase karo, punctuation ko space se badlo.
2. Words ko `split()` se alag karo.
3. Plain `dict` me ginti rakho (`dict.get(word, 0) + 1`), abhi `Counter` mat use karo (wo Day 23 me).
4. Result `(word, count)` tuples ki list ho, **count ghatte order me, barabar count par alphabetical**, aur sirf `top_n`.

Test text: `"The cat and the hat. The cat sat; the hat sat! A cat? A hat!"`

<details>
<summary>Full solution dekho (pehle khud try karo!)</summary>

```python
# day04/word_freq.py
def word_frequency(text, top_n=10):
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in text)
    freq = {}
    for word in cleaned.split():
        freq[word] = freq.get(word, 0) + 1
    return sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]


if __name__ == "__main__":
    text = "The cat and the hat. The cat sat; the hat sat! A cat? A hat!"
    for word, count in word_frequency(text, top_n=5):
        print(f"{word:<5} {count}")
    print(word_frequency(""))
```

Run: `uv run day04/word_freq.py`

Output:
```
the   4
cat   3
hat   3
a     2
sat   2
[]
```

**Kya hua andar:**
- `freq.get(word, 0) + 1`: key na ho to 0 se shuru, warna purani ginti me 1 jodo.
- `freq.items()` `(word, count)` tuples deta hai, `sorted(..., key=...)` unhe sort karta hai.
- Key `(-count, word)`: count bade se chhote (minus se ulta), barabar par naam A-Z.
- `[:top_n]` slicing se pehle n.
- Khali text par `[]` aata hai (edge case sahi).
</details>

### Extra Practice 1 (Easy)
`dedupe_keep_order(items)` likho jo duplicates hataye par **order na badle**. `["I10", "E11.9", "I10", "J45.909", "E11.9"]` → `["I10", "E11.9", "J45.909"]`.

<details>
<summary>Solution</summary>

```python
def dedupe_keep_order(items):
    seen = set()
    result = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


print(dedupe_keep_order(["I10", "E11.9", "I10", "J45.909", "E11.9"]))
# ['I10', 'E11.9', 'J45.909']
```
Chhota version: `list(dict.fromkeys(items))`, kyunki dict ka order guaranteed hai.
</details>

### Extra Practice 2 (Medium)
Synthetic claims ki list di hai: har claim `{"id", "payer", "amount"}`. `totals_by_payer(claims)` likho jo har payer ka total amount nikale aur **bade se chhote** sort karke `(payer, total)` list de.

<details>
<summary>Solution</summary>

```python
def totals_by_payer(claims):
    totals = {}
    for claim in claims:
        payer = claim["payer"]
        totals[payer] = totals.get(payer, 0) + claim["amount"]
    return sorted(totals.items(), key=lambda kv: -kv[1])


claims = [
    {"id": 1, "payer": "Alpha Health", "amount": 120.0},
    {"id": 2, "payer": "Beta Care", "amount": 80.5},
    {"id": 3, "payer": "Alpha Health", "amount": 30.0},
]
print(totals_by_payer(claims))
# [('Alpha Health', 150.0), ('Beta Care', 80.5)]
```
Note: yahan amounts float hain, isliye real billing me `Decimal` ya integer cents behtar hain (Day 3 ka gotcha).
</details>

---

## 4. AI Connection

**1. Chat `messages` ek list of dicts hai.** LLM API me yehi bhejte ho, aur comprehension se filter karte ho:
```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": "Summarize this note."},
]
user_texts = [m["content"] for m in messages if m["role"] == "user"]
print(user_texts)        # ['Summarize this note.']
```

**2. Medical data me frequency count (ICD-10 codes, synthetic):**
```python
encounters = [
    {"id": 1, "codes": ["I10", "E11.9"]},
    {"id": 2, "codes": ["I10"]},
    {"id": 3, "codes": ["J45.909", "I10"]},
    {"id": 4, "codes": []},
]
code_freq = {}
for enc in encounters:
    for code in enc["codes"]:
        code_freq[code] = code_freq.get(code, 0) + 1
print(sorted(code_freq.items(), key=lambda kv: (-kv[1], kv[0])))
# [('I10', 3), ('E11.9', 1), ('J45.909', 1)]
print([e["id"] for e in encounters if e["codes"]], any(not e["codes"] for e in encounters))
# [1, 2, 3] True
by_id = {e["id"]: e for e in encounters}    # dict comprehension se lookup table
print(by_id[3]["codes"])                    # ['J45.909', 'I10']
```

**3. Embedding/API batching (Phase 4, Day 23):** `zip` aur slicing se texts ko batches me todna. **4. Sets:** duplicate chunks ya already-processed document IDs track karna (RAG ingestion, Phase 9).

---

## 5. Interview Questions

**Q1. List aur tuple me kya farak hai? Tuple kab use karoge?**

<details>
<summary>Answer</summary>

List mutable hai, tuple immutable. Tuple chhoti fixed records, multiple return values, aur dict keys (agar andar ki cheezein hashable ho) ke liye use hota hai, aur thoda chhota/tez hota hai. Dhyan: tuple ke andar mutable object badal sakta hai.
</details>

**Q2. Dict ki key hashable kyun honi chahiye? `list` key kyun nahi ban sakti?**

<details>
<summary>Answer</summary>

Dict hash table hai: key ka `hash()` nikalke storage slot milta hai. List mutable hai, uski value badalne par hash badal jaata, isliye Python use unhashable rakhta hai (`TypeError: unhashable type: 'list'`). Tuple (hashable elements ke saath), str, int jaise immutable types key ban sakte hain.
</details>

**Q3. `sorted(list)` aur `list.sort()` me kya farak? Aur `zip` ka ek gotcha?**

<details>
<summary>Answer</summary>

`sorted()` naya list return karta hai aur original nahi badalta; `list.sort()` in-place sort karta hai aur `None` return karta hai. `zip` sabse chhoti iterable par ruk jaata hai, isliye lengths mismatch par data chupke se chhoot sakta hai; `zip(..., strict=True)` mismatch par `ValueError` deta hai.
</details>

---

**Agla step:** `day04/` ka code `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 5 start karo"**.
