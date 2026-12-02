# Day 03: Data Types & Strings

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 1, Day 3
>
> **Verified on:** Windows, Python 3.14.6. Saare code examples aur unke outputs maine chalake dekhe hain (`input()` wale example me input pipe karke). Memory sizes (`getsizeof`) Python version/machine ke hisaab se thode alag ho sakte hain.
> **Type hints:** Day 8 se pehle hum type hints use nahi karte, isliye is lesson ke code me nahi hain.

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum Python ke basic data types (`int`, `float`, `bool`, `None`), truthiness, aur strings ko JS se compare karke seekhenge. Strings isliye important hain ki LLM apps ka lagbhag sab kuch string hai: prompts, messages, JSON, patient notes, tool outputs.

Aage tum prompt templates banaoge, clinical notes saaf karoge (PHI masking), aur token/cost ka hisaab lagaoge. Un sab ki neev aaj ki cheezein hain.

---

## 2. Theory

### 2.1 Dynamic + strong typing

**Concept:** Python me variable ka koi fixed type nahi hota (**dynamic**), par **value** ka type hota hai aur Python use chupke se nahi badalta (**strong**).

**JS/PHP comparison:**
| | JS | PHP | Python |
|---|---|---|---|
| Dynamic typing | Haan | Haan | Haan |
| `"1" + 1` | `"11"` (chupke convert) | `2` | **`TypeError`** |
| `==` me coercion | Haan (`"1" == 1` true) | Haan (loose `==`) | Nahi |

Python ka rule: "galti ho to chillao, andaza mat lagao." Isse bugs jaldi pakde jaate hain, jo LLM pipelines me bahut kaam aata hai.

**Under the hood:** Python me variable ek **naam hai jo kisi object ko point karta hai** (Day 10 me detail). `x = 10` ka matlab hai "naam `x` ko int object `10` se jodo". Type object ke andar hota hai, naam ke andar nahi. Isliye `x = "ten"` baad me chal jaata hai: naam ab ek str object ko point karta hai.

**Code example:**

```python
try:
    print("1" + 1)
except TypeError as e:
    print("TypeError:", e)

print("1" + str(1), int("1") + 1, "ab" * 3)

x = 10
x = "ten"          # naam ab str object ko point karta hai
print(type(x))
```

Output:
```
TypeError: can only concatenate str (not "int") to str
11 2 ababab
<class 'str'>
```

**Common mistake / gotcha:** JS ki aadat se `"Age: " + age` likhna (jahan `age` int hai) aur `TypeError` milna. Python me `f"Age: {age}"` use karo.

---

### 2.2 `int` (arbitrary precision), `float`, `bool`, `None`

#### `int`: koi limit nahi

**Concept:** Python ka `int` kitna bhi bada ho sakta hai. Overflow nahi hota.

**JS comparison:** JS me normal number 64-bit float hai, `2**53` ke baad precision jaati hai. Bade integers ke liye alag `BigInt` chahiye. Python me wahi `int` hai.

**Under the hood:** CPython int ko **variable-length array of digits** (30-bit chunks) me store karta hai. Jitna bada number, utni zyada memory:

```python
import sys

print(2 ** 100)
print(sys.getsizeof(1), sys.getsizeof(2**30), sys.getsizeof(2**100), sys.getsizeof(2**1000))
```
```
1267650600228229401496703205376
28 32 40 160
```
Yaani chhota int bhi **28 bytes** ka object hai (C ke 4-byte int se bahut bada), kyunki har cheez ek object hai (Day 10).

Operators:
```python
print(10 / 3, 10 // 3, 10 % 3, -7 // 2, -7 % 2, 2 ** -1)
print(1_000_000, 0xFF, 0b101, int("ff", 16))
```
```
3.3333333333333335 3 1 -4 1 0.5
1000000 255 5 255
```
- `/` hamesha float deta hai. `//` floor division hai: `-7 // 2` = `-4` (neeche ki taraf round, zero ki taraf nahi, JS ke `Math.trunc` se farak).
- `1_000_000`: underscore se padhna aasan.

#### `float`: IEEE 754

**Concept:** `float` 64-bit binary floating point hai (JS ke number jaisa).

```python
import math
from decimal import Decimal

print(0.1 + 0.2, 0.1 + 0.2 == 0.3)
print(math.isclose(0.1 + 0.2, 0.3))
print(Decimal("0.1") + Decimal("0.2"))
```
```
0.30000000000000004 False
True
0.3
```
`0.1` binary me exactly store nahi hota, isliye JS jaisa hi result. Fix: `math.isclose()` se compare karo, aur **paise/billing ke liye `Decimal`** (ya integer cents) use karo, float nahi. Billing system me ye matter karta hai.

#### `bool`

`bool` actually `int` ka subclass hai: `True` ka matlab `1`, `False` ka `0`.

```python
print(True + True, isinstance(True, int), True == 1)
```
```
2 True True
```

#### `None`

`None` Python ka "kuch nahi" hai (JS ke `null` jaisa; JS ke `undefined` jaisa kuch nahi hota). Ye ek **singleton** hai: poore program me sirf ek `None` object hota hai, isliye `is None` se check karte hain.

```python
a = None
b = None
print(type(None), a is None, None == 0, a is b)
```
```
<class 'NoneType'> True False True
```

**Common mistake / gotcha:** `float` se paise ka hisaab (`0.1 + 0.2 == 0.3` False). Aur `None` ko `== None` se compare karna (kaam karta hai, par Pythonic `is None` hai).

---

### 2.3 Truthiness

**Concept:** `if value:` me Python value ko `bool` me badalta hai. Kuch values "falsy" hoti hain.

**JS/PHP comparison:** **Bada farak:** JS me `[]` aur `{}` **truthy** hain. Python me **falsy**. (PHP me empty array falsy hai, Python jaisa; PHP ka `"0"` falsy hai, par Python me truthy.)

```python
for v in [0, 0.0, "", [], {}, set(), (), None, False, "0", " ", [0], -1]:
    print(repr(v), bool(v))
```
```
0 False
0.0 False
'' False
[] False
{} False
set() False
() False
None False
False False
'0' True
' ' True
[0] True
-1 True
```
Rule: **zero, khali container/string, `None`, `False` falsy; baaki sab truthy.** Isliye `if messages:` ka matlab "list khali nahi hai".

**Under the hood:** `bool(obj)` pehle `obj.__bool__()` dhoondhta hai; na mile to `obj.__len__()` (0 = falsy); dono na hon to truthy. Tum apni class ko bhi falsy bana sakte ho:

```python
class Box:
    def __init__(self, n):
        self.n = n

    def __len__(self):
        return self.n


class Always:
    def __bool__(self):
        return False


print(bool(Box(0)), bool(Box(2)), bool(Always()))
```
```
False True False
```

**Common mistake / gotcha:** `if value:` likhna jab `0` ya `""` ek valid value ho. Jaise `temperature = 0` (valid LLM setting), par `if not temperature:` use "set nahi hua" samajh lega. Aise me `if temperature is None:` likho.

---

### 2.4 Strings: slicing, methods, immutability

**Concept:** `str` ek **immutable** sequence of Unicode characters hai.

**JS/PHP comparison:**
- JS strings bhi immutable hain. `str.length` ke bajaye Python me `len(s)`.
- **Unicode:** JS me string UTF-16 code units hai (`"😀".length` = 2). Python 3 me string **Unicode code points** ki sequence hai (`len("😀")` = 1). Hindi/emoji wale text me ye farak dikhta hai.
- Python me single aur double quotes same hain.

**Under the hood:** Immutable ka matlab har "change" naya string object banata hai:

```python
s = "Hello, Python"
try:
    s[0] = "J"
except TypeError as e:
    print("TypeError:", e)

t = s.replace("H", "J")
print(t, s, id(s) != id(t))
```
```
TypeError: 'str' object does not support item assignment
Jello, Python Hello, Python True
```

Characters aur bytes alag cheezein hain:
```python
print(len("नमस्ते"), len("नमस्ते".encode("utf-8")), len("hello".encode()), len("😀"), len("😀".encode()))
```
```
6 18 5 1 4
```
Hindi ke 6 code points UTF-8 me 18 bytes lete hain. LLM **tokens** aur API ka payload size characters se nahi, bytes/tokens se naapte hain (Phase 6, Day 39 me tokens).

**Slicing** `s[start:stop:step]` (stop shamil nahi, negative index peeche se):

```python
s = "Hello, Python"
print(s[0], s[-1], s[0:5], s[7:], s[:5], s[::-1], s[::2])
print(s[100:], s[-100:3])
```
```
H n Hello Python Hello nohtyP ,olleH Hlo yhn
 Hel
```
Out-of-range slice error nahi deta, khali ya jitna mile utna deta hai. Par **index** (`s[100]`) `IndexError` deta hai. Slice naya string banata hai (copy).

**Common methods:**
```python
print(s.upper(), s.lower(), s.title(), s.swapcase())
print("  pad ".strip(), "a,b,c".split(","), "-".join(["a", "b"]))
print(s.startswith("Hello"), "Py" in s, s.find("Py"), s.find("zzz"), s.count("l"))
try:
    s.index("zzz")
except ValueError as e:
    print("ValueError:", e)
```
```
HELLO, PYTHON hello, python Hello, Python hELLO, pYTHON
pad ['a', 'b', 'c'] a-b
True True 7 -1 2
ValueError: substring not found
```
- `find` na mile to `-1`, `index` na mile to `ValueError`.
- `"-".join(list)` seekho: ye `list.join("-")` (JS) ka ulta hai. Join separator string ka method hai.

**Common mistake / gotcha:**
1. **`s[-0:]` poori string deta hai**, kyunki `-0` aur `0` same hain:
   ```python
   s = "hello"
   print(s[-0:], s[-2:])      # hello lo
   ```
   Jab "last n characters" nikalte ho aur `n` 0 ho sakta hai, ye silent bug banta hai (Hands-on ke `mask_id` me yahi hua).
2. Loop me `result += piece` baar-baar likhna (har baar naya string banta hai). Bade text ke liye list me jama karke `"".join(parts)` use karo.

---

### 2.5 f-strings aur multiline strings

**Concept:** f-string `f"..."` ke andar `{expression}` likhke values daal sakte ho. JS ke template literals (`` `${x}` ``) jaisa.

```python
name, age = "Asha", 31
print(f"{name} is {age}", f"{age + 1}", f"{3.14159:.2f}", f"{1234567:,}", f"{age:>6}|", f"{name!r}", f"{age=}")
```
```
Asha is 31 32 3.14 1,234,567     31| 'Asha' age=31
```
- `{x:.2f}` 2 decimal places, `{x:,}` hazaar ka separator, `{x:>6}` right align 6 width.
- `{x!r}` `repr()` dikhata hai (debugging ke liye achha).
- `{x=}` variable ka naam aur value dono dikhata hai (debugging).

**Multiline strings** triple quotes me, aur raw strings `r"..."` me backslash escape nahi hota:

```python
print("""line1
line2""")
print(r"C:\new\table")
print("C:\\new")
print(len("C:\new"), len(r"C:\new"))
print("a", "b", "c", sep="-", end="!\n")
```
```
line1
line2
C:\new\table
C:\new
5 6
a-b-c!
```
`"C:\new"` me `\n` newline ban jaata hai (isliye len 5), raw string me nahi (len 6).

**Prompt template ka example (LLM apps me roz aata hai):**
```python
note = "Patient reports mild headache for 2 days."
prompt = f"""You are a medical documentation assistant.
Summarize this note in one line:
{note}"""
print(prompt)
```
Agar template me literal `{` chahiye to `{{` aur `}}` likho (jaise JSON example likhna ho).

**Under the hood:** f-string compile hote waqt hi bytecode me badal jaata hai (`format()` ke calls), isliye runtime par `"...".format(...)` se tez aur padhne me saaf hai.

**Common mistake / gotcha:** f-string me user ka input directly daalna aur use SQL/shell/prompt samajhna: ye injection ka rasta hai. Aage Phase 10 me prompt injection dekhenge. Abhi itna yaad rakho ki f-string sirf string jodta hai, **safe nahi banata**.

---

### 2.6 `input` aur `print`

**Concept:** `print()` output deta hai, `input()` keyboard se text padhta hai. **`input()` hamesha `str` deta hai.**

```python
name = input("Naam batao: ")
age = int(input("Umar batao: "))
print(f"{name.strip().title()} agle saal {age + 1} ka hoga")
```
Run (input `  asha  ` aur `30`):
```
Naam batao: Umar batao: Asha agle saal 31 ka hoga
```
*(pipe se input diya, isliye line ek hi dikhi; terminal me normal tarah alag lines me hogi.)*

`print()` ke options:
```python
print("a", "b", "c", sep="-", end="!\n")     # a-b-c!
```

**Under the hood:** `print` default me `sys.stdout` par likhta hai, aur `input` `sys.stdin` se padhta hai. Dono ko redirect kar sakte ho (pipe, file), jo CLI tools aur testing me kaam aata hai.

**Common mistake / gotcha:** `age = input()` ke baad `age + 1` likhna (`TypeError`, kyunki `age` string hai). Aur `int("abc")` pe `ValueError` (maine `abc` dekar chalaya: `invalid literal for int() with base 10: 'abc'`). User input ko hamesha validate karo, jo Day 7 me exceptions me aayega.

---

## 3. Hands-on

**Task (roadmap):** String utilities banao: slugify, word count, palindrome. Saath me medical hook: patient name normalize.

### Pehle khud try karo
Ek file `day03/string_utils.py` banao jisme ye functions hon:

1. `slugify(text)`: `"  Hello, World! Prior-Auth 101  "` → `"hello-world-prior-auth-101"` (lowercase, alphanumeric rakho, baaki separator, dash se jodo).
2. `word_count(text)`: shabdon ki ginti (extra spaces ignore). `""` ke liye `0`.
3. `is_palindrome(text)`: sirf letters/digits dekho, case ignore. `"A man, a plan, a canal: Panama"` → `True`.
4. `normalize_patient_name(raw)`: `"  doE, JOHN "` → `"John Doe"`, `"john   doe"` → `"John Doe"`, `"madonna"` → `"Madonna"`.

Hint: `str.isalnum()`, `split()` (bina argument ke), `join`, `[::-1]`, `title()`.

<details>
<summary>Full solution dekho (pehle khud try karo!)</summary>

```python
# day03/string_utils.py
def slugify(text):
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in text)
    return "-".join(cleaned.split())


def word_count(text):
    return len(text.split())


def is_palindrome(text):
    chars = [ch.lower() for ch in text if ch.isalnum()]
    return chars == chars[::-1]


def normalize_patient_name(raw):
    if "," in raw:
        last, first = (part.strip() for part in raw.split(",", 1))
    else:
        *first_parts, last = raw.split() or [""]
        first = " ".join(first_parts)
    return " ".join(f"{first} {last}".title().split())


if __name__ == "__main__":
    print(slugify("  Hello, World! Prior-Auth 101  "))
    print(word_count("  one two   three "), word_count(""))
    print(is_palindrome("A man, a plan, a canal: Panama"), is_palindrome("hello"))
    for raw in ["  doE, JOHN ", "john   doe", "madonna", "", "mary ann smith", "o'brien, PAT"]:
        print(repr(raw), "->", repr(normalize_patient_name(raw)))
```

Run: `uv run day03/string_utils.py`

Output:
```
hello-world-prior-auth-101
3 0
True False
'  doE, JOHN ' -> 'John Doe'
'john   doe' -> 'John Doe'
'madonna' -> 'Madonna'
'' -> ''
'mary ann smith' -> 'Mary Ann Smith'
"o'brien, PAT" -> "Pat O'Brien"
```

**Kya hua andar:**
- `text.split()` (bina argument) har tarah ke whitespace par todta hai aur khali parts hata deta hai, isliye `"  one two   three "` ke 3 words milte hain.
- `chars == chars[::-1]` list ko ulta karke compare karta hai (palindrome).
- `*first_parts, last = ...` extended unpacking hai (Day 4 me detail).
- Gotcha: `title()` har word ka pehla letter bada karta hai, par `"mcdonald"` ko `"Mcdonald"` banayega (`McDonald` nahi). Real naam normalization me ye limit hai.
</details>

### Extra Practice 1 (Easy)
`count_vowels(text)` likho jo vowels ginta hai (`aeiou`, case ignore). `"Prior Authorization"` → `9`.

<details>
<summary>Solution</summary>

```python
def count_vowels(text):
    return sum(1 for ch in text.lower() if ch in "aeiou")


print(count_vowels("Prior Authorization"))   # 9
```
`sum(1 for ...)` ek generator expression hai (Day 14 me detail), yahan bas "jitni baar condition sach ho utni baar 1 jodo".
</details>

### Extra Practice 2 (Medium)
`mask_id(value, visible=4)` likho jo ID/MRN ko mask kare: sirf aakhri `visible` characters dikhaye, baaki `*`. Agar value `visible` se chhoti ya barabar hai to **poora mask** karo (kuch leak nahi). `visible=0` par bhi sahi chale. Ye PHI masking ki chhoti si shuruaat hai (Day 24 me regex se).

<details>
<summary>Solution</summary>

```python
def mask_id(value, visible=4):
    value = value.strip()
    if visible <= 0 or len(value) <= visible:
        return "*" * len(value)
    return "*" * (len(value) - visible) + value[-visible:]


print(mask_id("MRN4567123"))               # ******7123
print(mask_id("123"))                      # ***   (chhota hai, poora mask)
print(mask_id("  A12345678  ", visible=2)) # *******78
print(mask_id("abc", visible=0))           # ***
print(repr(mask_id("")))                   # ''
```

Do bugs maine pehle version me khud pakde: (1) `visible=0` par `value[-0:]` poori string deta hai, isliye `visible <= 0` alag check kiya. (2) `"123"` jaisi chhoti ID `visible=4` ke saath poori dikh jaati thi, isliye `len(value) <= visible` par poora mask kiya.
</details>

---

## 4. AI Connection

Aaj ki cheezein seedha LLM apps me aati hain:

**1. Prompt template (f-string):**
```python
def build_prompt(role, note):
    return f"""You are a {role}.
Summarize this note in one line:
{note}"""


print(build_prompt("medical documentation assistant", "Patient reports mild headache for 2 days."))
```

**2. Chat `messages` ek list of dicts hai (Day 4 me detail), content string hai:**
```python
messages = [
    {"role": "system", "content": "You are a helpful assistant."},
    {"role": "user", "content": build_prompt("medical documentation assistant", "Mild headache.")},
]
```

**3. Token aur cost:** LLM cost **tokens** par lagta hai, characters par nahi. Hindi/emoji me bytes aur tokens zyada hote hain (hamne dekha: 6 characters = 18 bytes). Phase 6 (Day 39) me `tiktoken` se naapenge.

**4. `temperature=0` wala gotcha:** `if not temperature:` galat hai, `if temperature is None:` sahi.

---

## 5. Interview Questions

**Q1. Python "dynamically typed" hai ya "strongly typed"?**

<details>
<summary>Answer</summary>

Dono. **Dynamic:** variable ka type compile time par fix nahi hota, naam kisi bhi type ke object ko point kar sakta hai. **Strong:** values ke beech implicit type conversion nahi hota (`"1" + 1` `TypeError` deta hai). JS dynamic hai par weakly typed hai (`"1" + 1` = `"11"`).
</details>

**Q2. `0.1 + 0.2 == 0.3` False kyun? Paise ke liye kya use karoge?**

<details>
<summary>Answer</summary>

Float IEEE 754 binary format me store hota hai, aur `0.1` binary me exactly represent nahi hota, isliye chhota error aata hai (`0.30000000000000004`). Comparison ke liye `math.isclose()`, aur paise/billing ke liye `Decimal` ya integer cents use karo.
</details>

**Q3. Python me khali list `if []:` aur JS me `if ([])` ka behavior kya hai?**

<details>
<summary>Answer</summary>

Python me khali list, dict, set, string, `0` aur `None` **falsy** hain (`bool([])` False). JS me khali array aur object **truthy** hain. Python truthiness `__bool__` phir `__len__` se tay hoti hai.
</details>

---

**Agla step:** `day03/` ka code `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 4 start karo"**.
