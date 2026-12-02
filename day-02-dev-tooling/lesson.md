# Day 02: Dev Tooling (ruff, mypy, pytest)

> Roadmap: [python-genai-agentic-roadmap-v2.md](../python-genai-agentic-roadmap-v2.md), Phase 0, Day 2
>
> **Verified on:** Windows, Python 3.14.6, uv 0.12.21, ruff 0.17.5, mypy 2.4.x, pytest 9.2.0. Versions tumhare machine par alag ho sakte hain, output ke numbers/wording thode farak ho sakte hain.
> **Not verified:** VS Code me notebook ka kernel select karna (UI step, maine nahi chalaya).

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum 3 tools seekhenge jo har serious Python project me hote hain: **ruff** (code style + lint errors pakadna), **mypy** (type galtiyan pakadna), aur **pytest** (code ke tests). Saath me Jupyter notebook setup aur `.gitignore`.

AI/FDE kaam me ye isliye zaroori hain: LLM apps me chhoti galti (galat type, galat prompt format) production me chup-chaap bug ban jaati hai. Aage Phase 11 me hum CI me ye sab chalakar "eval gate" lagayenge: tests/lint/types fail to merge nahi.

---

## 2. Theory

### 2.1 `ruff`: linting + formatting

**Concept:** Linter code ko *chalaye bina* padhta hai aur galtiyan/bad practices batata hai (unused import, undefined variable...). Formatter code ka style ek jaisa kar deta hai (spaces, quotes, line length). `ruff` dono kaam karta hai.

**JS/PHP comparison:**
| Kaam | JS | PHP | Python |
|---|---|---|---|
| Lint | ESLint | PHP_CodeSniffer / PHPStan | `ruff check` |
| Format | Prettier | PHP-CS-Fixer | `ruff format` |

Ruff **ek hi tool me ESLint + Prettier** jaisa kaam karta hai.

**Under the hood:** Ruff **Rust** me likha hai, ek single binary hai (Python code se nahi chalta), isliye bahut fast hai. Wo tumhara code **parse karke AST** banata hai (Phase 2 me AST detail aayegi) aur us tree par rules (jaise `F401` = unused import) chalata hai. Code execute nahi hota.

**Install (project me dev dependency):**
```bash
uv add --dev ruff mypy pytest ipykernel
```
Ye `pyproject.toml` me `[dependency-groups] dev = [...]` banata hai (= `devDependencies`).

**Code example:**

```python
# day02/lint_demo.py   (jaanbujhkar kharab code)
import os


def f( a,b ):
  return a+b
```

```bash
uv run ruff check day02/lint_demo.py       # lint errors
uv run ruff format --diff day02/lint_demo.py   # kya badlega dikhao
uv run ruff format day02/lint_demo.py      # file ko format kar do
uv run ruff check --fix day02/lint_demo.py # jo errors auto-fixable hain unhe fix karo
```

Expected (similar):
```
day02\lint_demo.py:1:8: F401 [*] `os` imported but unused
@@ -1,2 +1,2 @@
-def f( a,b ):
-  return a+b
+def f(a, b):
+    return a + b
```

**Config `pyproject.toml` me** (ESLint ke `.eslintrc` jaisa, par isi file me):

```toml
[tool.ruff]
line-length = 100
src = ["day02"]            # first-party code kahan hai (neeche gotcha dekho)

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]   # E=style errors, F=pyflakes (unused/undefined), I=import sorting, UP=modern syntax
```

**Common mistake / gotcha:** Ruff ke **default rules version ke saath badal sakte hain**, isliye `select = [...]` khud likho, default par bharosa mat karo. Aur: agar tumhara apna module (jaise `bp`) kisi folder me hai jo `src` me nahi hai, to ruff use "third-party library" samajhta hai aur import sorting (`I001`) ka confusing error deta hai. Fix: `src = ["day02"]`. (Maine ye khud test karte waqt dekha.)

---

### 2.2 `mypy` basics

**Concept:** `mypy` **type checker** hai. Tum code me type hints likhte ho (`x: int`), mypy **code chalaye bina** check karta hai ki types match karte hain ya nahi.

**JS/PHP comparison:** TypeScript ka `tsc` jaisa. Bada farak: TypeScript me types compile ke time hat jaate hain; Python me hints **runtime par bhi (annotations ke roop me) rehte hain par Python unhe enforce nahi karta**, sirf mypy jaise tools check karte hain. PHP me `PHPStan` / `Psalm` yahi kaam karte hain.

**Under the hood:** `x: int = "hello"` Python me **chal jaata hai** (koi error nahi), kyunki interpreter hints ko ignore karta hai. Wo bas `__annotations__` me store hote hain. Mypy alag program hai jo source ko parse karke ek type-graph banata hai aur pehle hi galti pakadta hai.

> **Note:** Type hints ka poora deep dive **Day 8** me hai. Aaj hum sirf utne hints use kar rahe hain jitne mypy ko chahiye: function ke arguments aur return type.

**Code example:**

```python
# day02/bad.py
x: int = "hello"
```

```bash
uv run python -m mypy day02/bad.py
```

Expected:
```
day02\bad.py:1: error: Incompatible types in assignment (expression has type "str", variable has type "int")  [assignment]
Found 1 error in 1 file (checked 1 source file)
```

Aur `python day02/bad.py` chalane par **koi error nahi aayega**, ye hi concept ka point hai.

**Config:**
```toml
[tool.mypy]
strict = true     # sab kuch annotate karna padega; seekhne ke liye achha
```

**Common mistake / gotcha:** Mypy ko "runtime check" samajhna. Wo sirf tab bachata hai jab tum use chalate ho (ya CI me). **Runtime par validate karne ke liye Pydantic** (Phase 7) chahiye. Aur `uv run mypy` kuch machines par blocked ho sakta hai (neeche 2.7 dekho): tab `uv run python -m mypy` use karo.

---

### 2.3 `pytest`: pehla test

**Concept:** Test = ek chhota function jo tumhare code ko chalata hai aur `assert` se check karta hai ki result sahi hai. `pytest` tests dhoondhta, chalata aur report banata hai.

**JS/PHP comparison:** Jest / Vitest (JS), PHPUnit (PHP) ke barabar. Python me asaan baat: **sirf plain `assert`**, koi `expect(...).toBe(...)` ya `$this->assertEquals` nahi.

**Under the hood (2 mazedaar cheezein):**
1. **Discovery:** pytest files `test_*.py` (ya `*_test.py`) dhoondhta hai, aur unke andar `test_*` naam ke functions chalata hai. Naam galat to test chalega hi nahi (silently).
2. **Assertion rewriting:** Normal Python me `assert a == b` fail ho to bas `AssertionError`. Pytest **import ke waqt tumhare test file ka AST badal deta hai** (import hook se) taaki fail hone par dono values dikhe. Isliye pytest ke error messages itne helpful hote hain.

**Code example:** pehle ek function (medical example, **sirf seekhne ke liye, medical advice nahi**):

```python
# day02/bp.py
def classify_blood_pressure(systolic: int, diastolic: int) -> str:
    """Return a simplified blood-pressure category (learning example, not medical advice)."""
    if systolic <= 0 or diastolic <= 0:
        raise ValueError("systolic and diastolic must be positive")
    if systolic > 180 or diastolic > 120:
        return "crisis"
    if systolic >= 140 or diastolic >= 90:
        return "stage 2"
    if systolic >= 130 or diastolic >= 80:
        return "stage 1"
    if systolic >= 120:
        return "elevated"
    return "normal"
```

Ab test:

```python
# day02/tests/test_bp.py
import pytest
from bp import classify_blood_pressure


@pytest.mark.parametrize(
    ("systolic", "diastolic", "expected"),
    [
        (110, 70, "normal"),
        (125, 75, "elevated"),
        (135, 85, "stage 1"),
        (145, 95, "stage 2"),
        (190, 100, "crisis"),
    ],
)
def test_categories(systolic: int, diastolic: int, expected: str) -> None:
    assert classify_blood_pressure(systolic, diastolic) == expected


def test_rejects_non_positive() -> None:
    with pytest.raises(ValueError):
        classify_blood_pressure(0, 80)
```

`parametrize` ek test function ko **5 alag test cases** me badal deta hai (alag-alag input, alag report line).

**Config** (`pytest` ko batao ki `bp` module kahan hai):
```toml
[tool.pytest.ini_options]
pythonpath = ["day02"]
testpaths = ["day02"]
```

Run:
```bash
uv run python -m pytest
```
Expected:
```
day02\tests\test_bp.py ......                                  [100%]
6 passed in 0.06s
```

**Fail hone par kaisa dikhta hai** (maine test_wrong banaya jisme galat expected value thi):
```
>       assert classify_blood_pressure(110, 70) == "elevated"
E       AssertionError: assert 'normal' == 'elevated'
E         - elevated
E         + normal
```

**Common mistake / gotcha:** `ModuleNotFoundError: No module named 'bp'` aana. Reason: tumhara code `day02/` me hai par pytest ke `sys.path` me nahi. Bina `pythonpath = ["day02"]` ke maine ye error khud dekha. Ye wahi `sys.path` ka concept hai jo Day 1 me seekha.

---

### 2.4 Jupyter / VS Code notebooks (`uv add --dev ipykernel`)

**Concept:** Notebook (`.ipynb`) me code ko cells me chalate ho aur output turant dikhta hai. Experiment, data dekhna, aur LLM prompts try karne ke liye useful. `ipykernel` wo piece hai jo notebook ko Python se jodta hai.

**JS comparison:** Browser console / Observable notebooks jaisa, par Python ke saath.

**Under the hood:** Notebook UI (VS Code ya Jupyter) aur Python **do alag processes** hain. Beech me **kernel** chalta hai (`ipykernel`), jo cells ka code leke chalata hai aur result wapas bhejta hai (ek messaging protocol se). Isliye kernel ko **tumhare project ke `.venv` ka Python** use karna chahiye, warna `import requests` fail hoga.

**Steps:**
```bash
uv add --dev ipykernel          # (upar already kiya)
uv run python -m ipykernel --version     # check (maine ye chalaya, version aaya)
```
VS Code me: `.ipynb` file kholo → top-right "Select Kernel" → "Python Environments" → `.venv` chuno. *(ye UI step maine verify nahi kiya.)*

**Kyun `--dev`?** Notebook development ka tool hai, production app ko iski zaroorat nahi. Dev dependencies alag group me rehti hain.

**Common mistake / gotcha:** Notebook me galat kernel select hona (global Python), to `ModuleNotFoundError`. Aur notebooks ko **ek project ka main code mat banao**; code `.py` files me rakho, notebook sirf experiment ke liye.

---

### 2.5 `.gitignore` for Python

**Concept:** Git ko batana ki kaunsi files commit nahi karni.

**JS comparison:** `node_modules/` ko ignore karne jaisa. Python me `.venv/` aur `__pycache__/`.

**Under the hood:** `uv init` ek `.gitignore` bana deta hai (Day 1 me dekha). Is version me ye hai:
```
# Python-generated files
__pycache__/
*.py[oc]
build/
dist/
wheels/
*.egg-info

# Virtual environments
.venv
```
`__pycache__/` me wo `.pyc` bytecode files hoti hain jo Python khud banata hai (Day 9 me detail).

**Apne liye ye bhi add karo:**
```
.env
.ipynb_checkpoints/
.mypy_cache/
.pytest_cache/
.ruff_cache/
```
`.env` me API keys hongi (Phase 4 se), isliye isko abhi se ignore karo. **Secrets kabhi commit mat karo.**

**Common mistake / gotcha:** `.env` ya key ek baar commit ho gayi to git history me rehti hai, baad me delete karne se nahi jaati. Pehle se hi ignore karo.

---

### 2.6 Teeno tools ek saath

```bash
uv run ruff check
uv run ruff format --check
uv run python -m mypy day02
uv run python -m pytest
```
Maine ye chalaya, output:
```
All checks passed!
4 files already formatted
Success: no issues found in 2 source files
......        [100%]
6 passed
```

---

### 2.7 Windows gotcha: "Application Control policy has blocked this file"

Mere machine par `uv run mypy` aur `uv run pytest` ye error diya:
```
error: Failed to spawn: `mypy`
  cause: An Application Control policy has blocked this file. (os error 4551)
```
Matlab Windows policy `.exe` wrapper files (venv ki `Scripts\mypy.exe`) ko block kar rahi thi. Fix: **`python -m` se chalao**, jo Day 1 me seekha tha:
```bash
uv run python -m mypy day02
uv run python -m pytest
```
Isliye is lesson me mypy aur pytest hamesha `python -m` ke saath likhe hain. Ye aksar sab machines par bhi kaam karta hai.

---

## 3. Hands-on

**Task (roadmap):** Ek function likho, uska test likho, ruff aur mypy dono pass karao.

### Pehle khud try karo
1. `python-ai-journey/` project me `uv add --dev ruff mypy pytest ipykernel` chalao.
2. `day02/bp.py` me `classify_blood_pressure(systolic, diastolic)` likho (upar ke rules se, ya apne).
3. `day02/tests/test_bp.py` me `parametrize` ke saath tests likho, aur ek test jo `ValueError` check kare.
4. `pyproject.toml` me `[tool.ruff]`, `[tool.pytest.ini_options]`, `[tool.mypy]` add karo.
5. Chalao: `ruff check`, `ruff format --check`, `python -m mypy day02`, `python -m pytest`. Sab pass hona chahiye.

<details>
<summary>Full solution dekho (pehle khud try karo!)</summary>

**`day02/bp.py`** aur **`day02/tests/test_bp.py`**: upar section 2.3 me diye hue hain.

**`pyproject.toml` me add karo:**
```toml
[tool.ruff]
line-length = 100
src = ["day02"]

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]

[tool.pytest.ini_options]
pythonpath = ["day02"]
testpaths = ["day02"]

[tool.mypy]
strict = true
```

**Chalao:**
```bash
uv run ruff check
uv run ruff format --check
uv run python -m mypy day02
uv run python -m pytest
```

**Expected:**
```
All checks passed!
4 files already formatted
Success: no issues found in 2 source files
......                                                  [100%]
6 passed
```

Agar `ruff format --check` fail kare to `uv run ruff format` chalao (ye files ko theek kar dega).
</details>

### Extra Practice 1 (Easy)
`day02/ugly.py` me jaanbujhkar kharab formatted code likho (extra spaces, unused import). `ruff check` aur `ruff format --diff` se dekho kya batata hai, phir `--fix` aur `ruff format` se theek karo.

<details>
<summary>Solution</summary>

```python
# day02/ugly.py
import os
def add( a,b ):
  return a+b
```
```bash
uv run ruff check day02/ugly.py            # F401 unused import (os) dikhega
uv run ruff check --fix day02/ugly.py      # unused import hata dega
uv run ruff format day02/ugly.py           # spaces aur indentation theek
```
Final:
```python
def add(a, b):
    return a + b
```
(`add` me type hints nahi hain; `strict = true` ke saath mypy ise reject karega. Ye Day 8 ka subject hai.)
</details>

### Extra Practice 2 (Medium)
`parse_bp("120/80")` function likho jo string ko `(120, 80)` tuple me badle. Galat input (`"abc"`, `"120"`, `"120/"`) par `ValueError`. Tests likho (parametrize + `pytest.raises`), aur mypy strict pass karao.

<details>
<summary>Solution</summary>

```python
# day02/bp_parse.py
def parse_bp(text: str) -> tuple[int, int]:
    """Parse '120/80' into (120, 80). Raise ValueError on bad input."""
    parts = text.strip().split("/")
    if len(parts) != 2:
        raise ValueError(f"expected 'systolic/diastolic', got {text!r}")
    try:
        systolic, diastolic = int(parts[0]), int(parts[1])
    except ValueError as exc:
        raise ValueError(f"non-numeric blood pressure: {text!r}") from exc
    return systolic, diastolic
```

```python
# day02/tests/test_bp_parse.py
import pytest
from bp_parse import parse_bp


@pytest.mark.parametrize(
    ("text", "expected"),
    [("120/80", (120, 80)), (" 135/85 ", (135, 85))],
)
def test_parse_ok(text: str, expected: tuple[int, int]) -> None:
    assert parse_bp(text) == expected


@pytest.mark.parametrize("text", ["abc", "120", "120/", "/80", "a/b"])
def test_parse_bad(text: str) -> None:
    with pytest.raises(ValueError):
        parse_bp(text)
```

`raise ... from exc` exception chaining hai (Day 7 me detail). Maine is exercise ka code **chalaya nahi hai**, upar ke tools se ek baar check kar lena.
</details>

---

## 4. AI Connection

Aage ke phases me ye teeno tools ye kaam karenge:
- **pytest + mock/fake LLM** (Phase 4, Phase 7): LLM call ko bina paise/network ke test karna.
- **mypy strict**: Pydantic aur FastAPI ke saath galat type pehle hi pakad leta hai.
- **ruff + mypy + pytest ek CI pipeline me** (Phase 11, Day 93): har pull request par chalte hain, aur prompt badalne par **eval score girne par merge rok dete hain**.

Ek chhota preview, FakeLLM ko test karna:

```python
class FakeLLM:
    def complete(self, prompt: str) -> str:
        return "ok"


def test_fake_llm() -> None:
    assert FakeLLM().complete("hi") == "ok"
```

---

## 5. Interview Questions

**Q1. Linter, formatter aur type checker me kya farak hai?**

<details>
<summary>Answer</summary>

Linter (`ruff check`) bugs aur bad practices pakadta hai (unused import, undefined name). Formatter (`ruff format`) sirf style ek jaisa karta hai. Type checker (`mypy`) type hints ke basis par type galtiyan pakadta hai. Teeno code ko *chalaye bina* static analysis karte hain.
</details>

**Q2. Python me type hints runtime par enforce hote hain kya?**

<details>
<summary>Answer</summary>

Nahi. `x: int = "hello"` chal jaata hai; hints sirf `__annotations__` me store hote hain. Enforce karne ke liye mypy (static) ya Pydantic jaisi library (runtime validation) chahiye.
</details>

**Q3. pytest ka plain `assert` itna informative kaise hota hai?**

<details>
<summary>Answer</summary>

Pytest import ke waqt test file ka AST **rewrite** karta hai (import hook se), taaki `assert` fail hone par dono sides ke values aur diff dikha sake. Isliye normal Python ke `AssertionError` se zyada detail milti hai. `parametrize` ek function se kai test cases banata hai.
</details>

---

**Agla step:** apna `day02/` code `python-ai-journey` me commit karo. Jab ready ho to bolo **"Day 3 start karo"** (Phase 1 shuru).
