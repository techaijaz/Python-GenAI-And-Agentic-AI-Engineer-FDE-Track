# Day 05: Control Flow & Functions

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 1, Day 5
>
> **Verified on:** Windows, Python 3.14.6, uv 0.13.9. Saare examples aur exercise solutions maine chalake dekhe hain; outputs asli hain.
> **Type hints:** Day 8 se pehle nahi use karte, isliye code me nahi hain.

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum `if/elif`, `match` (pattern matching), loops (`for...else`, walrus `:=`), aur functions (default args, `*args`/`**kwargs`, keyword-only, positional-only, `lambda`, functions as objects) seekhenge.

LLM apps me tool/function calling, FastAPI endpoints, decorators (Day 6) aur agent "tools" sab functions par chalte hain. Aur `match` JSON-jaise messages/events ko handle karne ke liye perfect hai. Mutable default bug real-life me patient data ek request se doosri me leak kara sakta hai, isliye ye aaj ka sabse zaroori gotcha hai.

---

## 2. Theory

### 2.1 `if` / `elif` / `else`

**Concept:** Condition ke hisaab se code chalana. Indentation hi block hai (curly braces nahi).

**JS/PHP comparison:**
| JS / PHP | Python |
|---|---|
| `else if` / `elseif` | `elif` |
| `cond ? a : b` | `a if cond else b` |
| `&&`, `\|\|`, `!` | `and`, `or`, `not` |
| `0 < x && x < 10` | `0 < x < 10` (chained comparison) |

```python
age = 17
if age < 13:
    grp = "child"
elif age < 18:
    grp = "teen"
else:
    grp = "adult"
print(grp, "adult" if age >= 18 else "minor", 1 < age < 20, 0 < age < 10)
print("a" if "" else "b", [] or "default", 0 and 5, "x" and "y")
```
```
teen minor True False
b default 0 y
```

**Under the hood:** Condition ki **truthiness** dekhi jaati hai (Day 3: `0`, `""`, `[]`, `None` falsy). `and`/`or` **bool nahi, asli operand return karte hain** aur short-circuit karte hain: `[] or "default"` → `"default"`, `0 and 5` → `0`. JS ke `||` / `&&` jaisa hi.

**Common mistake / gotcha:** `if x == True:` ya `if len(items) > 0:` likhna. Pythonic: `if x:` / `if items:`. Par dhyan: `0` bhi falsy hai, agar "0 valid value hai" to `if x is not None:` use karo.

---

### 2.2 `match` (structural pattern matching, Python 3.10+)

**Concept:** `switch` ka bahut powerful roop. Ye sirf value nahi, **shape** (structure) match karta hai: tuples, lists, dicts, classes, aur unke andar ki values ko variables me nikaal bhi deta hai.

**JS/PHP comparison:** JS `switch` sirf value compare karta hai aur `break` bhoolne par fall-through hota hai. Python `match` me **fall-through nahi**, `break` nahi chahiye, aur destructuring built-in hai.

```python
def handle(cmd):
    match cmd:
        case "start" | "run":                  # OR pattern
            return "starting"
        case ("move", x, y):                   # tuple shape, x/y capture
            return f"move to {x},{y}"
        case {"type": "msg", "text": text}:    # dict shape (extra keys allowed)
            return f"msg: {text}"
        case [first, *rest]:                   # list, kam se kam 1 item
            return f"list first={first} rest={rest}"
        case int(n) if n > 100:                # type check + guard
            return f"big int {n}"
        case _:                                # wildcard (default)
            return "unknown"

for c in ["run", ("move", 1, 2), {"type": "msg", "text": "hi", "extra": 1}, [1, 2, 3], 500, 5.5]:
    print(repr(c), "->", handle(c))
```
```
'run' -> starting
('move', 1, 2) -> move to 1,2
{'type': 'msg', 'text': 'hi', 'extra': 1} -> msg: hi
[1, 2, 3] -> list first=1 rest=[2, 3]
500 -> big int 500
5.5 -> unknown
```
- Cases **upar se neeche** try hote hain, pehla match jeetta hai.
- `case _` wildcard hai (kuch bhi match, kuch capture nahi).
- `if` guard pattern ke baad extra condition lagata hai.
- Dict pattern me **extra keys allowed** hain; list/tuple pattern me **length exact** honi chahiye (jab tak `*rest` na ho).

**Under the hood:** `match` if/elif chain jaisa hi chalta hai (bytecode me checks ki sequence); koi hash-table jump nahi. Isliye order matter karta hai.

**Common mistake / gotcha (important):** `case NAME:` me bare naam **compare nahi karta, capture karta hai** (variable ban jaata hai, hamesha match hota hai!):
```python
NOT_FOUND = 404
def status(code):
    match code:
        case NOT_FOUND:        # ye 404 se compare NAHI karta, code ko NOT_FOUND me daal deta hai
            return "captured!"

print(status(200))             # captured!   (200 par bhi match ho gaya)

class S: OK = 200
def status2(code):
    match code:
        case S.OK:             # dotted name = value compare
            return "ok"
        case _:
            return "other"
print(status2(200), status2(1))   # ok other
```
Constant se compare karna ho to **dotted name** (`S.OK`) ya literal (`404`) use karo.

---

### 2.3 Loops: `for`, `while`, `for...else`

**Concept:** `for` kisi bhi **iterable** par chalta hai (list, str, dict, `range`). JS ke `for (let i = 0; ...)` jaisa C-style loop **nahi hota**.

```python
for i in range(3):
    print(i, end=" ")          # 0 1 2
print()
n = 0
while n < 3:
    n += 1
    if n == 2:
        continue               # is round ko skip
    print("n", n)              # n 1 / n 3
```
`break` loop rok deta hai, `continue` agle round par jaata hai (JS jaisa).

**`for...else`:** `else` tab chalta hai jab loop **bina `break` ke khatam** hua. Yaani "dhoondha par mila nahi":
```python
nums = [4, 7, 9]
for x in nums:
    if x % 2 == 0:
        print("found even", x)
        break
else:
    print("no even")           # chalta nahi, kyunki break hua

for x in [1, 3]:
    if x % 2 == 0:
        break
else:
    print("no even (else ran)")   # chalta hai, break nahi hua
```
```
found even 4
no even (else ran)
```
(`else` ko "no break" padho, `else` ka naam confusing hai.) Agar bas value chahiye to function me `return` zyada saaf hota hai.

**Under the hood:** `for` ke peeche **iterator protocol** hai: Python `iter(x)` se iterator leta hai aur bar bar `next()` bulata hai jab tak `StopIteration` na aaye. Poora detail Day 14 me. Isi wajah se `for` file, dict, generator, sab par chalta hai.

**Common mistake / gotcha:** `for i in range(len(items)): items[i]` likhna. Seedha `for item in items:` (index chahiye to `enumerate`, Day 4). Aur loop ke beech me list badalna (Day 4 ka gotcha).

---

### 2.4 Walrus operator `:=` (Python 3.8+)

**Concept:** Value nikalo **aur** ek hi jagah variable me daalo (assignment expression). Name "walrus" isliye ki `:=` ki shakal walrus ke face jaisi hai.

```python
import re
text = "order #123 shipped"
if (m := re.search(r"#(\d+)", text)):     # search + store + check, ek line me
    print(m.group(1))                      # 123

data = [1, 2, 3, 4]
if (n := len(data)) > 3:
    print(f"{n} items")                    # 4 items

chunks = iter(["a", "b", ""])
while (ch := next(chunks)):                # khali string par loop ruk jaata hai
    print("chunk", ch)                     # chunk a / chunk b
```
**Under the hood:** Ye sirf assignment ko expression bana deta hai; value wahi rehti hai jo assign hui.

**Common mistake / gotcha:** Har jagah lagana. Isse code padhna mushkil hota hai. Sirf tab jab same value do baar compute/lookup karni pade (regex match, `while` me read). Statement ki tarah akela `x := 5` allowed nahi, bracket me likho.

---

### 2.5 Functions: parameters aur **mutable default trap**

**Concept:** `def name(params):` function banata hai. `return` na ho to `None` milta hai.

```python
def noret(): pass
print(noret())          # None
```
**Default values:**
```python
def greet(name, greeting="Hello"):
    return f"{greeting}, {name}"
print(greet("Asha"), greet("Asha", greeting="Hi"))   # Hello, Asha  Hi, Asha
```

**Under the hood (sabse important):** Default value **function banate waqt ek baar** evaluate hoti hai (jab `def` line chalti hai), har call par nahi. Wo value function object ke andar `__defaults__` me rakhi hoti hai:
```python
def add_note(note, notes=[]):          # BUG
    notes.append(note)
    return notes

print(add_note("pt A: headache"))      # ['pt A: headache']
print(add_note("pt B: cough"))         # ['pt A: headache', 'pt B: cough']   (leak!)
print(add_note.__defaults__)           # (['pt A: headache', 'pt B: cough'],)
```
`notes=[]` wahi **ek list object** hai jo har call me share hoti hai. Patient A ka note patient B ke result me aa gaya. Medical app me ye data leak hai.

**Fix: `None` sentinel:**
```python
def add_note_ok(note, notes=None):
    if notes is None:
        notes = []                     # har call par nayi list
    notes.append(note)
    return notes

print(add_note_ok("A"), add_note_ok("B"))   # ['A'] ['B']
```
Ye sirf list ka nahi, **kisi bhi mutable default** (`{}`, `set()`, object) ka issue hai. Time bhi isi tarah ek baar freeze hota hai:
```python
import time
def stamp(t=time.time()): return t     # time function define hote waqt ka hai, call ke waqt ka nahi
a = stamp(); time.sleep(0.01)
print(a == stamp())                    # True  (dono baar wahi purana time)
```

**JS comparison:** JS me default `function f(notes = [])` **har call par naya** evaluate hota hai, isliye JS developers is trap me hairan hote hain. Python me ek hi baar.

**Common mistake / gotcha:** Linter (ruff, Day 2) is bug ko pakadta hai (`B006`). Ruff chalate raho.

---

### 2.6 `*args`, `**kwargs`, keyword-only, positional-only

**Concept:** Function ko flexible arguments dena.

```python
def f(*args, **kwargs):
    print(args, kwargs)
f(1, 2, a=3)                           # (1, 2) {'a': 3}
```
- `*args`: extra positional arguments ek **tuple** me.
- `**kwargs`: extra keyword arguments ek **dict** me.
- Call karte waqt `*` / `**` **unpack** karte hain:
```python
def g(a, b, c): return a + b + c
print(g(*[1, 2, 3]), g(**{"a": 1, "b": 2, "c": 3}))   # 6 6
```
(JS ke `...rest` aur spread `...arr` jaisa.)

**Keyword-only (`*` ke baad) aur positional-only (`/` ke pehle):**
```python
def h(a, b, /, c, *, d=0):
    return (a, b, c, d)
#         ^^^^  ^  ^^^^^
#  positional-only | normal | keyword-only

print(h(1, 2, 3, d=4), h(1, 2, c=3))        # (1, 2, 3, 4) (1, 2, 3, 0)
for call in ("h(a=1, b=2, c=3)", "h(1, 2, 3, 4)"):
    try:
        eval(call)
    except TypeError as e:
        print("TypeError:", e)
```
```
TypeError: h() got some positional-only arguments passed as keyword arguments: 'a, b'
TypeError: h() takes 3 positional arguments but 4 were given
```
Keyword-only API ko safe banata hai, khaaskar jab bahut options hon (LLM call ke `temperature`, `max_tokens`):
```python
def call_llm(prompt, *, temperature=0.0, max_tokens=256):
    return (prompt, temperature, max_tokens)

print(call_llm("hi", temperature=0.7))      # ('hi', 0.7, 256)
try:
    call_llm("hi", 0.7)
except TypeError as e:
    print("TypeError:", e)                   # call_llm() takes 1 positional argument but 2 were given
```
Order: `positional-only, /, normal, *args ya *, keyword-only, **kwargs`.

**Under the hood:** Python call par arguments ko parameter names se **bind** karta hai; `*args` extra ko tuple me, `**kwargs` ko dict me pack karta hai. Ye packing/unpacking har call par hoti hai, thoda sa overhead.

**Common mistake / gotcha:** `*args` ko list samajhna (wo **tuple** hai). Aur `**kwargs` me galat spelling wali key chupke se dict me chali jaati hai, error nahi aata. Isliye important options ko named/keyword-only parameter banao.

---

### 2.7 `lambda`

**Concept:** Chhota **unnamed** function, sirf **ek expression**, `return` implicit.

```python
sq = lambda x: x * x
print(sq(4), (lambda a, b=2: a + b)(1))                      # 16 3
print(sorted(["bb", "a", "ccc"], key=lambda s: -len(s)))      # ['ccc', 'bb', 'a']
```
**JS comparison:** JS arrow function `x => x * x` jaisa, par Python lambda me **statements nahi** (no `if` block, no multiple lines), sirf ek expression.

**Common mistake / gotcha:** Loop me lambda ka **late binding** (variable call ke waqt dekha jaata hai, banate waqt nahi):
```python
fs = [lambda: i for i in range(3)]
print([f() for f in fs])           # [2, 2, 2]   (teeno ko last i mila)
fs2 = [lambda i=i: i for i in range(3)]   # default se value "freeze"
print([f() for f in fs2])          # [0, 1, 2]
```
(Isse Day 6 me closures ke saath detail me samjhenge.) Lambda ko variable me daal ke naam dena (`sq = lambda...`) PEP 8 me discouraged hai; naam chahiye to `def` likho.

---

### 2.8 Functions are first-class objects

**Concept:** Function bhi ek **object** hai, bilkul int ya str jaisa. Variable me rakh sakte ho, argument bana ke bhej sakte ho, return kar sakte ho, dict me rakh sakte ho. (JS jaisa, PHP me bhi closures hain.)

```python
def shout(s): return s.upper()
print(type(shout), shout.__name__, shout.__defaults__)   # <class 'function'> shout None

fn = shout                          # naya naam, wahi function (call nahi kiya, bracket nahi)
print(fn("hi"))                     # HI

ops = {"up": str.upper, "low": str.lower, "title": str.title}
print({k: v("Hello wORLD") for k, v in ops.items()})
# {'up': 'HELLO WORLD', 'low': 'hello world', 'title': 'Hello World'}

def apply(func, x): return func(x)             # function ko argument bana ke
print(apply(len, "abc"), list(map(len, ["a", "bb"])), list(filter(str.isdigit, ["1", "a", "22"])))
# 3 [1, 2] ['1', '22']

def make_adder(n):                              # function return karna
    def add(x): return x + n
    return add
print(make_adder(5)(10))                        # 15

shout.version = 2                               # function par attribute bhi laga sakte ho
print(shout.version, shout.__dict__)            # 2 {'version': 2}
```
**Under the hood:** `def` line chalne par Python ek **function object** banata hai (jisme code, `__defaults__`, `__name__`, `__dict__` hote hain) aur uska reference naam me bind kar deta hai. Isliye `shout` aur `fn` ek hi object ke do naam hain. Ye hi decorators (Day 6) aur tool-calling ki buniyaad hai.

**Common mistake / gotcha:** `fn = shout()` likhna (function **chala diya**, result mila) jab `fn = shout` (function khud) chahiye tha. Bracket = call.

---

## 3. Hands-on

**Task (roadmap):** Calculator jo `match` use kare + mutable default bug dikhao.

### Pehle khud try karo
`day05/calculator.py` me `calculate(expr)` likho jo string leke result de. `expr.split()` par `match` lagao:
1. `"2 + 3"` jaise `[a, op, b]` (op `+ - * /`) → float math. Number na ho to error message, `/` me zero par error message.
2. `"sqrt 16"` → square root.
3. `"sum 1 2 3.5"` → `["sum", *nums]` se jod.
4. Khali input aur unknown input par saaf error string.

Phir ek buggy `add_note_buggy(note, notes=[])` likho, 2 patients ke notes daal ke leak dikhao, aur `None` wale version se fix karo.

<details>
<summary>Full solution dekho (pehle khud try karo!)</summary>

```python
# day05/calculator.py
def calculate(expr):
    match expr.split():
        case [a, ("+" | "-" | "*" | "/") as op, b]:
            try:
                x, y = float(a), float(b)
            except ValueError:
                return f"error: '{a}' ya '{b}' number nahi hai"
            match op:
                case "+":
                    return x + y
                case "-":
                    return x - y
                case "*":
                    return x * y
                case "/":
                    return "error: zero se divide nahi" if y == 0 else x / y
        case ["sqrt", a]:
            return float(a) ** 0.5
        case ["sum", *nums]:
            return sum(float(n) for n in nums)
        case []:
            return "error: khali input"
        case _:
            return f"error: samajh nahi aaya: {expr!r}"


# --- Mutable default bug (patient notes leak) ---
def add_note_buggy(note, notes=[]):
    notes.append(note)
    return notes


def add_note(note, notes=None):
    if notes is None:
        notes = []
    notes.append(note)
    return notes


if __name__ == "__main__":
    for e in ["2 + 3", "10 / 4", "7 / 0", "sqrt 16", "sum 1 2 3.5", "abc * 2", "", "2 ^ 3"]:
        print(f"{e!r:15} -> {calculate(e)}")
    print("--- bug ---")
    print(add_note_buggy("pt A: headache"))
    print(add_note_buggy("pt B: cough"))
    print("--- fix ---")
    print(add_note("pt A: headache"))
    print(add_note("pt B: cough"))
```

Run: `uv run day05/calculator.py`

Output:
```
'2 + 3'         -> 5.0
'10 / 4'        -> 2.5
'7 / 0'         -> error: zero se divide nahi
'sqrt 16'       -> 4.0
'sum 1 2 3.5'   -> 6.5
'abc * 2'       -> error: 'abc' ya '2' number nahi hai
''              -> error: khali input
'2 ^ 3'         -> error: samajh nahi aaya: '2 ^ 3'
--- bug ---
['pt A: headache']
['pt A: headache', 'pt B: cough']
--- fix ---
['pt A: headache']
['pt B: cough']
```

**Kya hua andar:**
- `case [a, ("+" | "-" | "*" | "/") as op, b]`: 3 items wali list, beech wala item 4 operators me se ek ho to `op` me capture.
- Andar wala `match op` second `match` hai; `float()` fail ho to `ValueError` pakda.
- `["sum", *nums]` baaki sab items `nums` list me.
- `["sqrt", "abc"]` jaise input par `float("abc")` `ValueError` dega (yahan handle nahi kiya, Day 7 me exceptions seekhenge). `"-4"` ka sqrt complex number deta hai, ye bhi abhi ignore.
- Bug wale function me 2nd call par pehle patient ka note aa gaya, kyunki `notes=[]` ek hi list thi.
</details>

### Extra Practice 1 (Easy)
`first_negative(nums)` likho jo pehle negative number ka **index** de, na mile to `-1`. (`for` + `return` use karo, `else` ki zaroorat nahi.)

<details>
<summary>Solution</summary>

```python
def first_negative(nums):
    for i, n in enumerate(nums):
        if n < 0:
            return i
    return -1


print(first_negative([3, 5, -1]), first_negative([1, 2]))
# 2 -1
```
`return` loop se seedha nikal jaata hai, isliye `for...else` ki zaroorat nahi.
</details>

### Extra Practice 2 (Medium)
`log_call(func, *args, **kwargs)` likho jo function ka naam aur arguments print kare, phir `func(*args, **kwargs)` chala ke result return kare. `pow` aur `sorted` par test karo.

<details>
<summary>Solution</summary>

```python
def log_call(func, *args, **kwargs):
    print(f"calling {func.__name__} args={args} kwargs={kwargs}")
    return func(*args, **kwargs)


print(log_call(pow, 2, 10), log_call(sorted, [3, 1, 2], reverse=True))
```
```
calling pow args=(2, 10) kwargs={}
calling sorted args=([3, 1, 2],) kwargs={'reverse': True}
1024 [3, 2, 1]
```
Ye decorators (Day 6) ka kaccha roop hai: function ko argument lo, `*args/**kwargs` se aage pass karo.
</details>

---

## 4. AI Connection

**1. `match` se chat/event messages handle karna.** LLM streaming events ya tool calls dict jaise aate hain:
```python
def handle_event(event):
    match event:
        case {"type": "text", "content": text}:
            return f"text: {text}"
        case {"type": "tool_call", "name": name, "args": args}:
            return f"call {name}({args})"
        case _:
            return "ignore"

print(handle_event({"type": "tool_call", "name": "lookup_patient", "args": {"id": 7}}))
# call lookup_patient({'id': 7})
```
(Ye sirf shape dikhane ka mock hai, asli API Phase 8 me.)

**2. Prompt template + `**fields` + positional-only:**
```python
def make_prompt(template, /, **fields):
    return template.format(**fields)

print(make_prompt("Summarize {doc} in {n} lines", doc="note", n=3))
# Summarize note in 3 lines
```
`template` positional-only hai, isliye field ka naam `template` bhi rakh sako to takraav nahi.

**3. Tools = functions as objects.** Agents me tools ek dict me hote hain (`{"lookup_patient": lookup_patient}`) aur LLM ke bheje naam se function dhoondh ke call hota hai (Phase 10). **4. Mutable default:** FastAPI/agents me `notes=[]` ya `history=[]` default se ek user ki chat history doosre user me leak ho sakti hai.

---

## 5. Interview Questions

**Q1. `def f(x, items=[])` me kya bug hai aur kaise fix karte ho?**

<details>
<summary>Answer</summary>

Default value function define hote waqt **ek baar** evaluate hoti hai aur `__defaults__` me rehti hai, isliye har call wahi list share karti hai aur data call-to-call leak hota hai. Fix: `items=None` rakho aur function ke andar `if items is None: items = []`.
</details>

**Q2. `*args` aur `**kwargs` kya hain? Keyword-only aur positional-only parameter kaise banate hain?**

<details>
<summary>Answer</summary>

`*args` extra positional arguments ko tuple me, `**kwargs` extra keyword arguments ko dict me pack karta hai. `*` ke baad ke parameters keyword-only hote hain (naam se hi dena padega), `/` ke pehle ke parameters positional-only (naam se nahi de sakte). Keyword-only options wali APIs me galti kam hoti hai.
</details>

**Q3. Python me `match` aur JS `switch` me kya farak hai? `case NAME:` ka gotcha?**

<details>
<summary>Answer</summary>

`match` structure (tuple/list/dict/class) match karta hai aur andar ki values capture karta hai, fall-through nahi hota. `case NAME:` me bare naam value compare nahi karta balki capture karta hai aur hamesha match hota hai; constant se compare karne ke liye dotted name (`Color.RED`) ya literal use karo.
</details>

---

**Agla step:** `day05/` ka code `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 6 start karo"**.
