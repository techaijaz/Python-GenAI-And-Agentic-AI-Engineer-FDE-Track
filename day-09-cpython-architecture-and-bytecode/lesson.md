# Day 09: CPython Architecture + Bytecode

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 2, Day 9
>
> **Verified on:** Windows, CPython 3.14.6, uv 0.11.29, mypy 2.4.1. Saare examples chalaye hain; outputs asli hain.
> **Zaroori note:** Bytecode (opcode ke naam, numbers, `.pyc` magic number) **har Python version me badalta hai**. Neeche ka `dis` output 3.14.6 ka hai; 3.12/3.13 par kuch opcode naam alag dikhenge (jaise `LOAD_FAST` ki jagah 3.14 me `LOAD_FAST_BORROW`). Ye implementation detail hai, language ka vaada nahi.
> **Code files:** `day09/bp.py`, `day09/explore.py` (type hints ke saath, `mypy --strict` pass).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum dekhenge ki tumhara `.py` code asal me chalta kaise hai: source → tokens → AST → bytecode → PVM (CPython ka virtual machine). `ast`, `compile()`, `.pyc`, `dis` modules se andar jhaankenge, aur samjhenge ki local variable global se tez kyun hota hai.

**Kyun:** Ye sab "Python slow kyun hai / kab tez hota hai" ke jawab ki buniyaad hai. Aur `ast` practical hai: linters (`ruff`), formatters, aur LLM output ko safely parse karne (`ast.literal_eval`) me use hota hai. Yahan se Phase 2 ke saare internals shuru hote hain.

---

## 2. Theory

### 2.1 CPython vs PyPy vs Jython (ek line me)

- **CPython**: reference implementation (C me likhi, jo tum `python` se chalate ho). Is course me hamesha yahi.
- **PyPy**: JIT compiler wala Python, pure-Python loops me aksar tez; par C-extensions ke saath compatibility ka masla.
- **Jython**: JVM par Python (purana, Python 2 era; ab practically use nahi hota).

"Python" ek **language** hai, "CPython" uska ek **implementation**. `python -c "import sys; print(sys.implementation.name)"` → `cpython`.

---

### 2.2 Compile pipeline: source → tokens → AST → bytecode → PVM

**Concept:** Python "interpreted" kehlaya jaata hai, par chalne se pehle code **compile** hota hai (memory me, bytecode me). Pipeline:

```
source text → tokenizer → tokens → parser → AST → compiler → bytecode (code object) → PVM (eval loop) chalata hai
```
1. **Tokenizer**: text ko chhote tukdon (tokens) me todta hai: naam, number, operator.
2. **Parser**: tokens se **AST** (Abstract Syntax Tree) banata hai: code ka tree-shaped structure. Syntax error yahin pakde jaate hain.
3. **Compiler**: AST se **bytecode** banata hai (chhoti stack-machine instructions), jo **code object** me rehta hai.
4. **PVM**: bytecode ko ek loop me ek-ek instruction chalata hai.

**JS/PHP comparison:** JS engines (V8) bhi source → AST → bytecode (Ignition) → hot code ko machine code (JIT) me badalte hain. PHP bhi opcodes banata hai (OPcache unhe cache karta hai). Python ka standard CPython **bytecode** tak jaata hai aur use interpret karta hai; machine-code JIT default me nahi hai (3.13+ me experimental JIT hai, jo default-off aur build-time option hai; apne version ke docs dekho).

Ek line ki pipeline apni aankh se dekho: `x = 1 + 2 * y`.

**Tokens** (`tokenize` module):
```python
import tokenize, io
src = "x = 1 + 2 * y\n"
for t in tokenize.generate_tokens(io.StringIO(src).readline):
    print(tokenize.tok_name[t.type], repr(t.string))
```
```
NAME 'x'
OP '='
NUMBER '1'
OP '+'
NUMBER '2'
OP '*'
NAME 'y'
NEWLINE '\n'
ENDMARKER ''
```
**AST** (`ast` module):
```python
import ast
print(ast.dump(ast.parse(src), indent=2))
```
```
Module(
  body=[
    Assign(
      targets=[
        Name(id='x', ctx=Store())],
      value=BinOp(
        left=Constant(value=1),
        op=Add(),
        right=BinOp(
          left=Constant(value=2),
          op=Mult(),
          right=Name(id='y', ctx=Load()))))])
```
Dhyan do: `2 * y` **andar** wala node hai, yaani multiplication pehle. Operator precedence tree ke shape me hi aa gayi. Tree me brackets/spaces/comments nahi hote.

**Bytecode** (`dis` module):
```python
import dis
code = compile(src, "<demo>", "exec")
dis.dis(code)
```
```
  0           RESUME                   0

  1           LOAD_SMALL_INT           1
              LOAD_SMALL_INT           2
              LOAD_NAME                0 (y)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_NAME               1 (x)
              LOAD_CONST               1 (None)
              RETURN_VALUE
```
Isko ek **stack** par chalao (y = 10 maano): `1` push → `2` push → `y` push → `*` (top do pop karke `2*10=20` push) → `+` (`1+20=21`) → `x` me store. Result `21`.

**Under the hood:** `compile(source, filename, mode)` pipeline ka yahi kaam karta hai aur ek **code object** (`type` = `code`) deta hai; `exec(code)` use PVM me chalata hai. `mode`: `"exec"` (statements), `"eval"` (ek expression, value return hoti hai: `eval(compile("1 + 2 * 3", "<e>", "eval"))` → `7`), `"single"` (REPL jaisa). `compile` code chalata **nahi**, sirf banata hai:
```python
c = compile("print('side effect')", "<s>", "exec")   # kuch print nahi hua
exec(c)                                                # ab hua: side effect
```
Syntax error **compile stage** par pakda jaata hai, code chalne se pehle:
```python
compile("def f(:", "<x>", "exec")      # SyntaxError: invalid syntax
```
Isliye puri `.py` file me kahin ek syntax error ho to **ek line bhi nahi chalti** (JS me bhi parse error se file nahi chalti, par Python ke `def` bodies bhi parse ho chuki hoti hain, sirf unka runtime check baad me hota hai).

**Common mistake / gotcha:** (1) Sochna ki Python line-by-line text interpret karta hai: nahi, poori file pehle compile hoti hai, isliye SyntaxError turant, par `NameError`/`TypeError` jaise errors tab aate hain jab wo line **chalti** hai (runtime). (2) `eval`/`exec` ko untrusted string par chalana: ye arbitrary code chalata hai (security hole). Data parse karna ho to `ast.literal_eval` (2.3).

---

### 2.3 `ast` module, `compile()`, `.pyc` & `__pycache__`

**`ast` ke kaam:**
- Code ko tree ki tarah **padho** (`ast.parse`, `ast.walk`): kitne functions hain, kaun se imports (linters yahi karte hain).
- Tree **badlo** (`ast.NodeTransformer`) aur wapas `compile` karo.
- `ast.unparse(tree)` tree se wapas source text deta hai.
```python
import ast

src = '''
def a(): pass
class K:
    def m(self): pass
async def b(): pass
x = lambda: 1
'''
print([(type(n).__name__, getattr(n, "name", "<lambda>")) for n in ast.walk(ast.parse(src))
       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))])
# [('FunctionDef', 'a'), ('AsyncFunctionDef', 'b'), ('FunctionDef', 'm'), ('Lambda', '<lambda>')]
```
Tree badalne ka mazedaar example (`+` ko `*` banao):
```python
import ast

class AddToMul(ast.NodeTransformer):
    def visit_BinOp(self, node):
        self.generic_visit(node)             # pehle bachchon ko
        if isinstance(node.op, ast.Add):
            node.op = ast.Mult()
        return node

tree = ast.fix_missing_locations(AddToMul().visit(ast.parse("print(2 + 5)")))
print(ast.unparse(tree))                     # print(2 * 5)
exec(compile(tree, "<ast>", "exec"))         # 10
```
**`ast.literal_eval`** = `eval` ka **safe** bhai: sirf literals (numbers, strings, list/dict/tuple/set, bool, None) samajhta hai, function call nahi:
```python
import ast
print(ast.literal_eval("{'icd10': 'E11.9'}"))     # {'icd10': 'E11.9'}
try:
    ast.literal_eval("__import__('os')")           # code chalane wala string
except ValueError as e:
    print("ValueError")                            # reject
```

**`.pyc` & `__pycache__`:** Jab koi file **import** hoti hai, compile ka result (code object) `__pycache__/` me `.pyc` file ke roop me cache hota hai, taaki agli baar compile na karna pade. **Sirf import hone wali files** ka `.pyc` banta hai; jo script tum seedha `python script.py` se chalate ho uska nahi (wo har baar compile hoti hai, par woh ek hi baar chalti hai).
```python
import bp, os, importlib.util, marshal, struct
print(os.listdir("__pycache__"))                     # ['bp.cpython-314.pyc']
data = open(importlib.util.cache_from_source("bp.py"), "rb").read()
print(importlib.util.MAGIC_NUMBER == data[:4])        # True  (Python version ka magic number)
flags, mtime, size = struct.unpack("<III", data[4:16])
print(flags, size == os.path.getsize("bp.py"))        # 0 True   (source ka size/mtime recorded hai)
code = marshal.loads(data[16:])                        # baaki hissa: marshal kiya hua code object
print(code.co_name, [c.co_name for c in code.co_consts if hasattr(c, "co_name")])
# <module> ['classify_blood_pressure']
```
Header: 4 byte **magic number** (version-specific; file ka naam bhi `bp.cpython-314.pyc`), 4 byte flags, phir source ka **mtime + size** (ya hash), phir marshal-ed code object.

**Under the hood:** Import par Python `.pyc` ka mtime/size source se compare karta hai; mismatch ho (source badla) to dobara compile karke `.pyc` overwrite karta hai. `python -B` / `PYTHONDONTWRITEBYTECODE` se `.pyc` likhna band hota hai (verified: `-B` ke saath `__pycache__` banta hi nahi). `.pyc` **tez startup** deta hai, **tez execution nahi**: bytecode wahi hai.

**Common mistake / gotcha:** (1) `.pyc` ko "compiled code, chhupa hua source" samajhna: ye asani se decompile ho jaata hai, security nahi hai. (2) `__pycache__` ko git me commit karna (`.gitignore` me rakho, Day 2). (3) Alag Python version ke `.pyc` mix nahi hote (naam me `cpython-314`).

---

### 2.4 `dis`, stack-based VM, common opcodes

**Concept:** PVM ek **stack machine** hai: har instruction (opcode) stack par push/pop karta hai. Kuch bhi register-style `a = b + c` nahi, balki `LOAD b, LOAD c, ADD, STORE a`.

Real function ka bytecode, jo roadmap ka hook hai:
```python
# bp.py
def classify_blood_pressure(systolic: int, diastolic: int) -> str:
    if systolic >= 180 or diastolic >= 120:
        return "crisis"
    if systolic >= 140 or diastolic >= 90:
        return "high"
    return "normal"
```
```python
import dis
from bp import classify_blood_pressure
dis.dis(classify_blood_pressure)
```
(Python 3.14.6; shuruwaati do "if" blocks, `NOT_TAKEN` aur baaki repetition kam kiya):
```
  2           LOAD_FAST_BORROW         0 (systolic)
              LOAD_SMALL_INT         180
              COMPARE_OP             188 (bool(>=))
              POP_JUMP_IF_TRUE         8 (to L1)
              LOAD_FAST_BORROW         1 (diastolic)
              LOAD_SMALL_INT         120
              COMPARE_OP             188 (bool(>=))
              POP_JUMP_IF_FALSE        3 (to L2)

  3   L1:     LOAD_CONST               1 ('crisis')
              RETURN_VALUE

  4   L2:     LOAD_FAST_BORROW         0 (systolic)
              ...
  6   L4:     LOAD_CONST               3 ('normal')
              RETURN_VALUE
```
Padhne ka tareeqa:
- Pehla column: **source line number**.
- `LOAD_FAST_BORROW 0 (systolic)`: local variable number 0 ko stack par rakho. (Purane versions me ye `LOAD_FAST` hai; naam badla, kaam wahi.)
- `LOAD_SMALL_INT 180`: chhota int constant push (purane version: `LOAD_CONST`).
- `COMPARE_OP (>=)`: top do pop, compare, bool push.
- `POP_JUMP_IF_TRUE (to L1)`: top pop karo, `True` ho to `L1` par jump. Yahi **short-circuit `or`** hai: pehli condition True ho to doosri dekhi hi nahi jaati.
- `RETURN_VALUE`: stack ka top return karo.

**Common opcodes ka cheat-sheet** (roadmap: `LOAD_FAST`, `LOAD_GLOBAL`, `BINARY_OP`, `CALL`):

| Opcode | Kaam |
|---|---|
| `LOAD_FAST` (3.14: `LOAD_FAST_BORROW`) | **local** variable stack par (fast array se, index se) |
| `LOAD_GLOBAL` | global/builtin naam (`len`, `range`) dhoondh ke push |
| `LOAD_NAME` / `STORE_NAME` | module-level/class-body ke naam (dict lookup) |
| `LOAD_CONST` | constant (string, number) push |
| `STORE_FAST` | stack ka top local variable me |
| `BINARY_OP` | `+ - * /` etc (argument batata hai kaun sa) |
| `COMPARE_OP` | `== < >=` |
| `CALL` | function call (argument count ke saath) |
| `POP_JUMP_IF_FALSE/TRUE`, `JUMP_BACKWARD`, `FOR_ITER` | `if`/loops/jumps |
| `RETURN_VALUE` | return |

Code object ke andar kya hai (`f.__code__`):
```python
code = classify_blood_pressure.__code__
print(code.co_varnames, code.co_consts, code.co_names, code.co_argcount)
# ('systolic', 'diastolic') (180, 'crisis', 'high', 'normal') () 2
```
`co_varnames` = local variable ke naam, `co_consts` = constants, `co_names` = global/attribute ke naam. Aur function object (`__code__` + `__defaults__` + `__closure__`, Day 5/6) ke andar yahi code object rehta hai: **code object immutable hai aur function se alag cheez hai**.

**Constant folding:** compile time par jo calculate ho sakta hai, compiler kar deta hai:
```python
def cf(): return 24 * 60 * 60
dis.dis(cf)          # LOAD_CONST 1 (86400)  <- multiplication runtime par hoti hi nahi
```

**JS/PHP comparison:** V8 ka Ignition bytecode **register-based** hai; CPython bytecode **stack-based**. PHP ke opcodes bhi hote hain (`php -d opcache...`, VLD extension se dekhte hain). Concept same: parse → opcodes → VM loop.

**Under the hood:** PVM ka dil `_PyEval_EvalFrameDefault` function hai (C me): ek bada loop jo har opcode ke liye ek `switch/case` (computed goto) chalata hai. Har function call par ek **frame** (Day 14) banta hai jisme local variables, value stack aur "ab kaun sa instruction" hota hai. CPython 3.11+ ka **specializing adaptive interpreter**: jo code baar-baar chalta hai (hot), uske generic opcodes ko type-specific fast versions me badal deta hai. Warm-up (2000 calls) ke baad ye dekho (`dis.dis(f, adaptive=True)`):
```python
G = 10
def f(n):
    return G + len("ab") + n
for _ in range(2000): f(1)
dis.dis(f, adaptive=True)
```
```
LOAD_GLOBAL_MODULE       0 (G)
LOAD_GLOBAL_BUILTIN      3 (len + NULL)
LOAD_CONST_MORTAL        0 ('ab')
CALL_LEN                 1
BINARY_OP_ADD_INT        0 (+)
LOAD_FAST_BORROW         0 (n)
BINARY_OP_ADD_INT        0 (+)
```
Dekho: `LOAD_GLOBAL` → `LOAD_GLOBAL_MODULE/BUILTIN`, `BINARY_OP` → `BINARY_OP_ADD_INT`, `CALL` → `CALL_LEN`. (Ye sirf 3.11+ ka internal optimization hai aur har version me alag; bas ye samjho ki bytecode "zinda" hai aur chalte chalte tez hota hai.)

**Common mistake / gotcha:** `dis` ke output ko **stable API** samajhna (version ke hisaab se badalta hai), ya micro-optimizations ke liye bytecode padhna jab asli bottleneck algorithm/IO ho. `dis` seekhne ka matlab Python ka mental model banana hai, tuning ke liye `timeit`/profiler (Day 15) use karo.

---

### 2.5 Local variable global se fast kyun hai

**Concept:** Function ke andar **local variables ek fixed array** me rehte hain (compile time par har local ko index mil jaata hai), isliye `LOAD_FAST` bas array index hai. **Global/builtin** naam (`len`, module ke variables) ko **dict me naam se** dhoondhna padta hai (module ka globals dict, na mile to builtins dict), jo zyada kaam hai.

```python
G = 10
def use_global():
    return G + len("ab")
def use_local(g=G, ln=len):
    return g + ln("ab")
```
```
use_global:  LOAD_GLOBAL 0 (G)
             LOAD_GLOBAL 3 (len + NULL)
             LOAD_CONST  0 ('ab')
             CALL 1 ; BINARY_OP (+)
use_local:   LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (g, ln)
             PUSH_NULL
             LOAD_CONST 0 ('ab') ; CALL 1 ; BINARY_OP (+)
```
Compiler decide karta hai ki naam local hai ya global (Day 6 me bataya: function me kahin bhi assignment ho to local), isliye `LOAD_FAST` vs `LOAD_GLOBAL` **compile time par** tay hota hai.

**Honest benchmark (mere laptop par, 3.14.6):** purani kahani "local 2x tez hai" ab itni badi nahi rahi, kyunki specializing interpreter global lookups ko inline cache se tez bana deta hai:
```
global loop (G += i) 0.319s | local loop (t += i) 0.289s | ratio 1.10x
abs() global lookup 0.278s | local alias 0.267s | ratio 1.04x
```
(ek `for` loop 10,000 iterations x 200 baar; numbers machine par badlenge.) **Seekh:** local use karna achhi aadat aur thoda tez hai, par `_abs=abs` jaisi hacks aaj ke Python me shayad hi worth hain; pehle `timeit`/profile karo.

**Under the hood:** Local vs global ka farak sirf speed nahi, **scoping** bhi hai: local array me, global `module.__dict__` me. Ye wahi LEGB (Day 6) hai jo compile time par bytecode me fix ho jaata hai.

**Common mistake / gotcha:** Is jaankari se **galat optimization** karna: poora code `x=x` default-argument hacks se bhar dena. Readability ki keemat par 4-10% ka faayda sirf hot loop me mapta hai.

---

## 3. Hands-on

Roadmap task: **`ast.dump()` se ek function ka tree print karo; do loop versions ka `dis` + `timeit` compare karo.** Hook: `classify_blood_pressure` ka bytecode.

**Pehle khud try karo.** `day09/` me:
1. `bp.py`: upar wala `classify_blood_pressure(systolic, diastolic)` (type hints ke saath).
2. `explore.py`:
   - `show_ast()`: `bp.py` ko `Path(__file__)` ke saath padho, `ast.parse` karo, function ka `ast.dump(..., indent=1)` print karo.
   - `show_bytecode()`: `dis.dis(classify_blood_pressure)` aur `__code__.co_varnames/co_consts`.
   - Do versions: `loop_append(n)` (for + `out.append(i * 2)`) aur `comprehension(n)` (`[i * 2 for i in range(n)]`). Dono ka `dis` print karo aur `timeit.repeat` se compare karo.
3. `uvx mypy --strict .` aur `python explore.py` chalao.
4. Sawal: kaunsa version tez, aur `dis` me **kya farak** dikhta hai (kaun sa opcode kahan nahi aata)?

<details>
<summary>Solution (`day09/explore.py`, verified)</summary>

```python
import ast
import dis
import timeit
from pathlib import Path

from bp import classify_blood_pressure

HERE = Path(__file__).resolve().parent


def show_ast() -> None:
    tree = ast.parse((HERE / "bp.py").read_text(encoding="utf-8"))
    print(ast.dump(tree.body[0], indent=1))


def show_bytecode() -> None:
    dis.dis(classify_blood_pressure)
    code = classify_blood_pressure.__code__
    print("varnames:", code.co_varnames, "consts:", code.co_consts)


def loop_append(n: int) -> list[int]:
    out: list[int] = []
    for i in range(n):
        out.append(i * 2)
    return out


def comprehension(n: int) -> list[int]:
    return [i * 2 for i in range(n)]


def compare_loops(n: int = 10_000) -> None:
    assert loop_append(5) == comprehension(5)
    t_loop = min(timeit.repeat(lambda: loop_append(n), number=200, repeat=5))
    t_comp = min(timeit.repeat(lambda: comprehension(n), number=200, repeat=5))
    print(f"loop+append {t_loop:.3f}s | comprehension {t_comp:.3f}s | ratio {t_loop / t_comp:.2f}x")


if __name__ == "__main__":
    show_ast()
    print("-" * 40)
    show_bytecode()
    print("-" * 40)
    dis.dis(loop_append)
    dis.dis(comprehension)
    compare_loops()
```
Run: `uv run day09/explore.py` (type check: `uvx mypy --strict day09/` → `Success: no issues found in 2 source files`).

**Mere run ka natija (3.14.6):** `loop+append 0.402s | comprehension 0.315s | ratio 1.28x` (aur pehle run me 1.25x). Comprehension ~25% tez nikla. Numbers har machine/run me badlenge; direction (comprehension tez) stable raha.

**`dis` me kya farak:**
- `loop_append` ke har iteration me: `LOAD_FAST out` → `LOAD_ATTR append` (**attribute lookup har baar**) → `CALL 1` → `POP_TOP` (result phenk do).
- `comprehension` me ye 4 instructions ek hi **`LIST_APPEND`** opcode se badal jaate hain: method lookup + call overhead nahi.
- Comprehension ka `i` variable aur result list ke liye extra `SWAP`/`LOAD_FAST_AND_CLEAR` dikhte hain: Python 3.12+ me comprehension **inline** hoti hai (alag function nahi banti); ye `i` ko loop ke baad restore karne ka kaam hai (isliye comprehension ka `i` bahar leak nahi karta).
- Dono me `LOAD_GLOBAL range` hai (builtin), aur `FOR_ITER`/`JUMP_BACKWARD` loop ka dhancha.

Ye hi kaaran hai ki "comprehension tez hoti hai" lekin: **sirf thoda**. Agar loop ke andar asli kaam heavy hai (network/DB/LLM call), to ye 25% matter hi nahi karta.
</details>

### Extra Practice 1 (Easy)
`def area(r): return 3.14159 * r * r` ka `dis` dekho aur har opcode ko apne shabdon me samjhao (stack par kya jaata hai). Phir `ast.walk` se ek source string me saare function/lambda ke naam nikalo.

<details>
<summary>Solution</summary>

```python
import dis
def area(r): return 3.14159 * r * r
dis.dis(area)
```
```
RESUME                   0
LOAD_CONST               0 (3.14159)
LOAD_FAST_BORROW         0 (r)
BINARY_OP                5 (*)
LOAD_FAST_BORROW         0 (r)
BINARY_OP                5 (*)
RETURN_VALUE
```
Stack: `3.14159` push → `r` push → `*` (dono pop, product push) → `r` push → `*` → `RETURN_VALUE` top return karta hai. (`3.14159 * r * r` left-to-right hai: `(3.14159*r)*r`.) Function-name nikalne wala `ast.walk` code section 2.3 me diya hai; uska output: `[('FunctionDef', 'a'), ('AsyncFunctionDef', 'b'), ('FunctionDef', 'm'), ('Lambda', '<lambda>')]`.
</details>

### Extra Practice 2 (Medium)
`ast.NodeTransformer` se ek tool likho jo `print(2 + 5)` me `+` ko `*` banaye (code run kiye bina tree badal ke), phir badla hua code `unparse` karke aur `exec` karke dikhao. Phir batao: `ast.literal_eval("__import__('os')")` kyun reject hota hai, aur ye `eval` se behtar kyun hai?

<details>
<summary>Solution</summary>

Transformer ka code aur output (`print(2 * 5)` phir `10`) section 2.3 me hai. `literal_eval` input ko `ast.parse` karke tree ke har node ko **allow-list** (sirf literal node types) se check karta hai; `Call` node allowed nahi, isliye `ValueError` ("malformed node or string"). `eval` poora code chalata hai, isliye LLM/user ke diye string par `eval` ek security hole hai, jabki `literal_eval` sirf data (dict/list/number/string) parse karta hai. (Note: ye phir bhi bahut badi/gehri nested input par memory/CPU kha sakta hai, JSON ke liye `json.loads` behtar hai.)
</details>

---

## 4. AI Connection

**1. LLM ka output safely parse karna.** Model kabhi-kabhi JSON ke bajay Python-jaisa dict (`{'icd10': 'E11.9'}`, single quotes) deta hai, jo `json.loads` nahi samajhta. `ast.literal_eval` use karo, kabhi `eval` nahi:
```python
import ast
for s in ["[1, 2, 3]", "{'icd10': 'E11.9'}", "os.system('x')", "1 +"]:
    try:
        print(ast.literal_eval(s))
    except (ValueError, SyntaxError) as e:
        print(type(e).__name__)
# [1, 2, 3]
# {'icd10': 'E11.9'}
# ValueError
# SyntaxError
```
(Fir bhi pehli koshish `json.loads` rakho aur Day 7 ka `LLMResponseError` pattern use karo.)

**2. Code-analysis tools.** `ruff`/`mypy` ya AI code-assistants Python code ko `ast` se hi samajhte hain; agents jo "code chalane wala tool" dete hain, unhe aksar `ast` se check karte hain (kaun se imports/calls allowed). (Ye mera general jaankari hai, kisi specific tool ka source maine nahi dekha.)

**3. Performance sawal.** "Python slow hai" par jawab dene ke liye ab tumhare paas mental model hai: LLM/API calls me bottleneck network hota hai, bytecode nahi; CPU-heavy parsing me bytecode/algorithm matter karta hai (Day 15 me profile karenge).

---

## 5. Interview Questions

**Q1. Python code ka source se output tak ka pipeline batao.**

<details>
<summary>Answer</summary>

Source → **tokenizer** (tokens) → **parser** (AST) → **compiler** (bytecode, code object) → **PVM** (eval loop bytecode ko ek-ek karke chalata hai, stack-based). Compile memory me hoti hai; import hone wale modules ka bytecode `__pycache__/*.pyc` me cache hota hai taaki agli baar compile na karna pade (startup tez, execution wahi). CPython 3.11+ me hot bytecode specialize (adaptive interpreter) hota hai.
</details>

**Q2. `.pyc` kya hai? Kab banta hai, kab invalidate hota hai?**

<details>
<summary>Answer</summary>

Compile hua code object (marshal format) jo import hone par `__pycache__/name.cpython-XY.pyc` me save hota hai; header me magic number (Python version), flags, aur source ka mtime+size (ya hash) hota hai. Source badalne par (mtime/size mismatch) dobara compile hota hai. Seedha chalayi hui script ka `.pyc` nahi banta. Isse sirf **startup** tez hota hai, program ki speed nahi.
</details>

**Q3. Local variable global se tez kyun hota hai?**

<details>
<summary>Answer</summary>

Compile time par function ke har local ko ek fixed index milta hai aur wo frame ke array me rehta hai (`LOAD_FAST`, seedha index se). Global/builtin ke liye naam se dict lookup (`LOAD_GLOBAL`) chahiye (globals dict, phir builtins). Python 3.11+ ke inline caches ne ye farak bahut ghata diya hai (mere benchmark me ~1.1x), par `LOAD_FAST` abhi bhi simple aur sasta hai. Aur ye bhi sach hai ki Day 6 wala rule (function me assign hone wala naam local hota hai) compile time par hi tay hota hai.
</details>

---

**Agla step:** `day09/` ko `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 10 start karo"**.
