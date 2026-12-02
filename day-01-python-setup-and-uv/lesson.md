# Day 01 — Python Setup & uv

> Roadmap reference: [python-genai-agentic-roadmap.md](../python-genai-agentic-roadmap.md) → Phase 0, Day 1

---

## 1. Aaj kya seekhenge aur kyun

Aaj hum Python install karna, `uv` se project + dependencies manage karna, virtual environment ka concept, `pyproject.toml`, `python -m` aur REPL seekhenge. Ye sab "Node ke `npm` + `node_modules` + `package.json`" ka Python version hai.

GenAI/Agentic AI me kaam ka 50% dependency management hota hai: `openai`, `langchain`, `fastapi`, `pydantic`, `chromadb`... sab alag versions ke saath. Agar environment galat hua to "mere laptop pe chal raha tha" wali problem aati hai. FDE (Forward Deployed Engineer) ko client ki machine pe same environment reproduce karna padta hai, uske liye `uv` + `pyproject.toml` + `uv.lock` aapka sabse bada hathiyaar hai.

---

## 2. Theory

### 2.1 Python 3.12 / 3.13 install

**Concept:** Python ek *interpreter* hai (program jo `.py` code ko chalata hai). Hum **CPython** use karte hain (reference implementation, C me likhi hui). 3.12 aur 3.13 dono stable hain; hum 3.12+ target karenge. 3.13 me naya REPL aur experimental free-threaded (no-GIL) build aaya.

**JS/PHP comparison:**
- Node: `node` binary + `nvm` se versions switch karte ho.
- PHP: `php` binary + system package / XAMPP.
- Python: `python` binary, aur **OS ke saath bhi ek Python aata hai** (Linux/Mac me). Us par kabhi `pip install` mat karo, system tool toote sakte hain. Isliye hamesha project-specific Python use karte hain.

**Under the hood:** Jab tum `python` chalate ho to ek **C executable** start hoti hai. Wo (1) source ko bytecode me compile karti hai, (2) **PVM** (Python Virtual Machine, ek bada C loop) us bytecode ko instruction-by-instruction chalati hai. Ye detail Day 8 me deep jaayenge.

**Install karne ka tareeka (hum `uv` se karenge, 2.2 ke baad):**

```bash
uv python install 3.13      # Python 3.13 download + install (system ko touch nahi karta)
uv python list --only-installed
```

(Windows pe python.org installer bhi chalta hai; "Add python.exe to PATH" tick karna mat bhoolna.)

**Code example:**

```python
# check_version.py
import sys

print(sys.version)            # full version string
print(sys.version_info[:3])   # (3, 13, x)
print(sys.executable)         # kaunsa python.exe chal raha hai: ye debugging me bahut kaam aata hai
```

Expected output (tumhare machine pe alag hoga):
```
3.13.x (main, ...) [MSC v.1xxx 64 bit (AMD64)]
(3, 13, 5)
C:\...\python-ai-journey\.venv\Scripts\python.exe
```

**Common mistake / gotcha:** Windows pe `python` type karne par Microsoft Store khul jaata hai (App Execution Alias). Fix: Settings → "Manage app execution aliases" me python alias off karo, ya seedha `uv run` use karo. Aur: hamesha `sys.executable` check karo ki tum sahi interpreter use kar rahe ho.

---

### 2.2 uv install karna

**Concept:** `uv` ek bahut fast Python package + project + version manager hai (Rust me likha, Astral company ka, `ruff` wale). Ye ek hi tool me ye sab replace karta hai: `pip`, `venv`, `pip-tools`, `pyenv`, `poetry` (kaafi had tak).

**JS/PHP comparison:**

| Kaam | Node | PHP | Python (uv) |
|---|---|---|---|
| Version manager | `nvm` | (system) | `uv python install` |
| Package manager | `npm` / `pnpm` | `composer` | `uv add` |
| Manifest | `package.json` | `composer.json` | `pyproject.toml` |
| Lockfile | `package-lock.json` | `composer.lock` | `uv.lock` |
| Local deps folder | `node_modules/` | `vendor/` | `.venv/` |
| Run script | `npx` / `npm run` | `php file.php` | `uv run` |

`uv` ko samjho **`pnpm` jaisa fast + `nvm` + `npx` sab ek me.**

**pip vs uv:** `pip` Python ka purana built-in installer hai: sirf package download + install karta hai. `uv` wahi kaam karta hai, aur uske upar venv, Python version aur lockfile bhi sambhalta hai. (Node me: `pip` ≈ raw installer, `uv` ≈ `npm` + `nvm` + `npx` + `package-lock.json`.)

| Cheez | pip (purana tareeka) | uv |
|---|---|---|
| Speed | Slow, ek-ek karke install | 10-100x tez (parallel + cache) |
| Python version install | Nahi kar sakta (alag `pyenv` chahiye) | `uv python install 3.13` |
| venv banana | Alag se: `python -m venv .venv` | Khud ban jaata hai |
| venv activate | Haath se karna padta hai | Zaroorat nahi, `uv run` sambhal leta hai |
| Package add | `pip install requests` | `uv add requests` |
| `pyproject.toml` update | Nahi hota, haath se likho | Khud hota hai |
| Lockfile | Nahi (`pip freeze > requirements.txt` jugaad) | `uv.lock` khud banta hai, hashes ke saath |
| Dependency hatana | `pip uninstall`, file me entry bachi rehti hai | `uv remove`, file bhi update |
| Reproducible setup | `pip install -r requirements.txt` | `uv sync` |
| Script chalana | `.venv\Scripts\activate` phir `python x.py` | `uv run x.py` |

Asli farak: `pip install requests` package ko *kisi bhi* Python me daal deta hai. Wo check nahi karta ki tum venv me ho ya global me, `pyproject.toml` me entry nahi likhta, aur exact versions lock nahi karta. Isliye dusre developer ya client ki machine par wahi environment banana mushkil ho jaata hai.

```bash
# pip se (5 step, sab haath se)
python -m venv .venv
.venv\Scripts\activate
pip install requests
pip freeze > requirements.txt
python main.py

# uv se (2 step)
uv add requests
uv run main.py
```

pip bekaar nahi hai: purane projects aur tutorials me bahut milta hai, isliye samajhna zaroori hai. uv me pip-compatible mode bhi hai (`uv pip install ...`), jo pip jaisa chalta hai par fast hai. Naye projects me hum hamesha `uv add` use karenge.

**Under the hood:** `uv` packages ko ek **global cache** me rakhta hai aur project ke `.venv` me **hardlinks/copy-on-write** se jodta hai (copy nahi karta). Isliye install bahut fast hota hai aur disk bhi bachta hai (pnpm jaisa idea). Ye parallel downloads aur Rust ki speed se `pip` se 10-100x tez hota hai.

**Install:**

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Mac / Linux
# curl -LsSf https://astral.sh/uv/install.sh | sh

uv --version
```

Expected output:
```
uv 0.x.y (....)
```

**Common mistake / gotcha:** Install ke baad purana terminal `uv` nahi dhoondhta (PATH update nahi hua). **Terminal band karke naya kholo.** Aur `pip install uv` bhi chalta hai, par recommended standalone installer hai.

---

### 2.3 `uv init`, `uv add`, `uv run`

**Concept:** Ye teen commands tumhara 90% daily workflow hain.

- `uv init` = `npm init` (project skeleton banata hai)
- `uv add pkg` = `npm install pkg` (install + `pyproject.toml` update + lock)
- `uv run script.py` = `npx` / `node script.js` (sahi environment me command chalata hai)

**Code example:**

```bash
uv init --no-package python-ai-journey
cd python-ai-journey
uv add requests
uv run main.py
```

`--no-package` kyun? Naye uv versions (0.12 me test kiya) me sirf `uv init` chalane par **packaged layout** banta hai: `src/python_ai_journey/__init__.py`, `[build-system]` aur ek console script. Hum abhi seedhi scripts chalana seekh rahe hain, isliye `--no-package` se simple flat layout lete hain. Tumhara uv purana ho to bina flag ke bhi `main.py` milega.

`uv init` ke baad folder me ye banta hai:

```
python-ai-journey/
├── .git/               # git repo bhi ban jaata hai
├── .gitignore          # .venv/ aur __pycache__ pehle se ignore
├── .python-version     # kaunsa Python version (nvm ke .nvmrc jaisa)
├── pyproject.toml      # package.json
├── README.md
└── main.py             # sample script
```

**Git ka dhyan:** `.git/` aur `.gitignore` tabhi bante hain jab project ke *upar ke folders me koi git repo nahi hai*. Maine test kiya: agar parent folder pehle se git repo ho, to `uv init` andar naya `.git` nahi banata, aur `.gitignore` bhi nahi banata (to `.venv` commit ho sakti hai). Isliye **code ka folder alag rakho** (jaise `C:\DDRIVE\PYTHON\python-ai-journey`), lessons wale repo ke andar nahi. Agar folder pehle se bana hai to us folder ke *andar* `uv init --no-package` chalao (naya subfolder nahi banega).

`uv add requests` ke baad **ye bhi** ban jaata hai:

```
├── .venv/              # node_modules (virtual environment)
└── uv.lock             # package-lock.json
```

Aur `uv run main.py` ka output:
```
Hello from python-ai-journey!
```

Gotcha: agar bina `--no-package` ke init kiya, to `uv run main.py` nahi milega (file `src/` ke andar hai). Aur kuch Windows machines par Application Control/antivirus `uv run python-ai-journey` jaisi console script ko block kar sakta hai ("os error 4551"). Aisa ho to `uv run main.py` ya `uv run python -m ...` use karo.

Aur dependency hatane ke liye: `uv remove requests`. Dev-only tool ke liye: `uv add --dev pytest` (= `npm i -D`).

**Under the hood:** `uv run` pehle check karta hai: `.venv` hai? `pyproject.toml` ke saath sync hai? Nahi to **automatically** sync karta hai, phir `.venv` ke Python se script chalata hai. Tumhe `activate` karne ki zaroorat hi nahi (neeche 2.4 dekho).

**Common mistake / gotcha:** `uv add` ki jagah `pip install requests` chala dena. Ye global Python ya galat env me install kar sakta hai aur `pyproject.toml` update nahi hoga, matlab dusre developer ke liye project toot jaayega. Is project me hamesha `uv add`.

---

### 2.4 Virtual environment ka concept (Node ke `node_modules` se compare)

**Concept:** Virtual environment (venv) = ek **alag, isolated folder** jisme tumhare project ka apna Python + apne packages hote hain. Kyun? Project A ko `requests 2.28` chahiye, Project B ko `requests 2.32`: agar sab global install hote to ek toot jaata.

**JS/PHP comparison:**
- Node: `node_modules` **project folder me** hota hai, aur Node khud us folder ko dhoondh leta hai (current folder se upar ki taraf search).
- Python: by default packages **global `site-packages`** me jaate the. Isliye venv ka concept aaya. Node me ye problem is liye nahi thi kyunki `node_modules` shuru se local tha.
- PHP: `vendor/` local hai, Node jaisa. Isliye Python ka venv tumhe `vendor/` / `node_modules` ka hi ek roop samajh aana chahiye.

**Under the hood:** `.venv/` ke andar:

```
.venv/
├── pyvenv.cfg            # "home = <asli python ka path>", version info
├── Scripts/ (Windows)    # ya bin/ (Mac/Linux): python.exe, pip, activate
└── Lib/site-packages/    # (Linux me lib/python3.x/site-packages) yahan installed packages
```

Magic ye hai: venv ka `python.exe` start hota hai to wo `pyvenv.cfg` padhta hai, aur `sys.prefix` apne venv folder pe set kar deta hai. Phir `import` karte waqt Python `sys.path` list me dhoondhta hai, usme venv ka `site-packages` aa jaata hai. **Isolation ka poora raaz `sys.path` hai.**

**Code example:**

```python
# venv_peek.py
import sys

print("prefix     :", sys.prefix)        # venv ka folder
print("base_prefix:", sys.base_prefix)   # asli (base) Python ka folder
print("in venv?   :", sys.prefix != sys.base_prefix)

print("\nsys.path (yahin se import dhoondha jaata hai):")
for p in sys.path:
    print("  ", p)
```

Run: `uv run venv_peek.py`

Expected output (similar):
```
prefix     : C:\...\python-ai-journey\.venv
base_prefix: C:\Users\...\AppData\Roaming\uv\python\cpython-3.13...
in venv?   : True

sys.path (yahin se import dhoondha jaata hai):
   C:\...\python-ai-journey
   C:\...\python313.zip
   ...
   C:\...\python-ai-journey\.venv\Lib\site-packages
```

**`activate` ki zaroorat?** Purane tutorials bolte hain `source .venv/bin/activate` (Windows: `.venv\Scripts\activate`). Ye sirf terminal ka PATH badalta hai taaki `python` type karo to venv wala chale. `uv run` ke saath ye **zaroori nahi**, kyunki wo seedha `.venv` ka python call karta hai.

**Common mistake / gotcha:**
1. **`.venv` ko git me commit karna.** Ye `node_modules` commit karne jaisa hai. `.gitignore` me `.venv/` hona chahiye (`uv init` ye khud kar deta hai).
2. **Venv folder ko copy/move karna.** Isme absolute paths hote hain, ye toot jaata hai. Delete karo aur `uv sync` chalao, dobara ban jaayega (jaise `rm -rf node_modules && npm ci`).
3. VS Code galat interpreter select kare to import error dikhta hai: `Ctrl+Shift+P` → "Python: Select Interpreter" → `.venv` chuno.

---

### 2.5 `pyproject.toml` (= `package.json`)

**Concept:** Project ka **single source of truth**: naam, version, Python version, dependencies, tool settings (ruff, pytest, mypy sab yahin config hote hain). Format **TOML** hai (JSON jaisa, par comments allowed aur padhne me aasan).

**JS/PHP comparison:** `package.json` / `composer.json` ke barabar. Farak: Python me ye ek *standard* hai (PEP 621) jo `uv`, `poetry`, `pip` sab samajhte hain, aur tool settings (`[tool.ruff]`) bhi isi file me aati hain.

**Under the hood:** Do cheezein alag samajho:
- `pyproject.toml` → **tum** likhte ho: "mujhe `requests>=2.32` chahiye" (flexible range).
- `uv.lock` → **uv** likhta hai: "exact `requests==2.32.3`, uske dependencies ke exact versions + hashes" (reproducible). Ye `package-lock.json` jaisa hai. Commit karo.

**Code example:** `uv init` + `uv add requests` ke baad `pyproject.toml`:

```toml
[project]
name = "python-ai-journey"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.13"        # engines.node jaisa (tumhare installed Python ke hisaab se, jaise ">=3.14", ho sakta hai)
dependencies = [
    "requests>=2.32.3",           # dependencies jaisa
]

[dependency-groups]
dev = [
    "pytest>=8.0",                # devDependencies jaisa (uv add --dev se)
]
```

Useful commands:

```bash
uv sync              # npm ci jaisa: lock ke hisaab se .venv banao/theek karo
uv lock --upgrade    # saare versions naye allowed range me update
uv tree              # dependency tree (npm ls jaisa)
```

`uv tree` ka sample output:
```
python-ai-journey v0.1.0
└── requests v2.32.3
    ├── certifi v2024.x
    ├── charset-normalizer v3.x
    ├── idna v3.x
    └── urllib3 v2.x
```

**Common mistake / gotcha:** `pyproject.toml` ko haath se edit karke dependency add karna aur `uv.lock` ko sync karna bhool jaana. Ya `requirements.txt` ko manually maintain karna. Is project me sirf `uv add` / `uv remove` use karo, file aur lock dono apne aap sync rahenge.

---

### 2.6 `python -m`

**Concept:** `python -m module_name` = "is **module** ko script ki tarah chalao, aur import system se dhoondho." Seedhe file path dene ke bajaye module ka naam deta hai.

**JS/PHP comparison:** Node me `node -e` ya `npx tool` ka thoda mix hai. Closest: `npx http-server`. Python me:

```bash
python -m http.server 8000    # current folder ko web server bana do (npx serve jaisa)
python -m json.tool data.json # JSON pretty-print
python -m venv .venv          # purana tareeka venv banane ka
python -m pip install x       # pip ko sahi python ke through chalao
python -m timeit "sum(range(1000))"   # chhota benchmark
```

**Under the hood:** `python file.py` me Python `file.py` ke folder ko `sys.path[0]` banata hai. `python -m pkg.mod` me **current directory** `sys.path[0]` banti hai aur module ko `sys.modules` me `__main__` naam se register karke uska code chalata hai (`runpy` module ye karta hai). Isliye package ke andar ke **relative imports** (`from . import x`) sirf `-m` se chalte hain, seedhe file path se nahi.

`python -m pip` ka fayda: **jis `python` ko tum chala rahe ho, usi ke `pip` se install hota hai.** Sirf `pip install` likhne par pata nahi kaunsa `pip` PATH me pehle aa gaya.

**Code example:**

```bash
python -m json.tool --help
echo '{"model": "gpt", "temp": 0.2}' | python -m json.tool
```

Expected output:
```json
{
    "model": "gpt",
    "temp": 0.2
}
```

uv ke saath: `uv run python -m http.server 8000` ya `uv run -m json.tool data.json`.

**Common mistake / gotcha:** Package ke andar ki file ko `python app/main.py` se chalana aur `ImportError: attempted relative import with no known parent package` milna. Sahi: project root se `python -m app.main`.

---

### 2.7 REPL

**Concept:** REPL = **R**ead → **E**val → **P**rint → **L**oop. Interactive shell jahan ek line likho, turant result. Python seekhne aur chhote experiments ka best tool.

**JS/PHP comparison:** Node REPL (`node`) aur `php -a` jaisa, par Python REPL zyada powerful hai (`help()`, `dir()`, `_`). Browser console jaisa bhi feel hai.

**Under the hood:** Har line ko Python **compile** karta hai (`compile(..., mode="single")`) bytecode me, PVM me run karta hai, aur agar expression ki value `None` nahi hai to uska `repr()` print karta hai aur use `_` variable me save karta hai. Isliye REPL me objects ki internals dekhna bahut aasan hai.

**Start karo:** `uv run python` (project ke venv ke saath, requests import ho jaayega). Bahar nikalne ke liye `exit()` ya `Ctrl+Z` + Enter (Windows) / `Ctrl+D` (Mac/Linux).

**Code example:**

```python
>>> 2 ** 100                      # Python me int ki limit nahi (JS me 2**53 ke baad precision jaati hai)
1267650600228229401496703205376
>>> x = [1, 2, 3]
>>> x
[1, 2, 3]
>>> _                             # pichhla result
[1, 2, 3]
>>> type(x)
<class 'list'>
>>> dir(x)[-5:]                   # object ke attributes dekho (last 5)
['reverse', 'sort', ...]
>>> help(str.split)               # built-in docs (q dabake bahar)
>>> id(x)                         # memory address ka identity number (internals!)
2398123984112
>>> import requests
>>> requests.__version__
'2.32.3'
>>> import this                   # Zen of Python (easter egg)
```

Python 3.13 REPL me multi-line editing, colors, aur `F2` (history mode), `F3` (paste mode) milte hain.

**Common mistake / gotcha:** REPL me likha code save nahi hota. Experiment kaam kar jaaye to file me daalo. Aur REPL me `_` pe depend karke code mat likho, file me wo kaam nahi karta. Multi-line blocks (`for`, `def`) ke baad ek **khaali line (Enter)** daalni padti hai tabhi chalta hai (3.13 me thoda behtar hai).

---

### 2.8 CPython, GIL aur parallelism (2.1 ka follow-up)

**Concept:** Python ek *language* hai, **CPython** uska C me likha *implementation* (engine) hai. JS me: JavaScript language, V8 engine. Dusre implementations: PyPy, Jython, MicroPython. Jab hum `uv python install` karte hain to CPython hi milta hai.

**GIL (Global Interpreter Lock):** CPython me ek lock hai jo ye rule lagata hai: **ek time par sirf ek thread Python bytecode chala sakta hai.** 8 cores ho tab bhi pure-Python CPU kaam ek core par chalta hai. Wajah: CPython memory **reference counting** se manage karta hai (har object ka counter), aur do threads ek saath counter badlein to race condition hoti hai. GIL ye sab simple + safe rakhta tha (Day 12 me deep).

**Under the hood:** Thread I/O (network, file, `sleep`) ke dauran GIL **release** kar deta hai, to dusra thread chal sakta hai. CPU loop me GIL release nahi hota, threads bas baari-baari se chalte hain aur switching ka overhead alag.

**Free-threaded (no-GIL) build:** Python 3.13 (PEP 703) me pehli baar ek **experimental alag build** aaya jisme GIL hai hi nahi (`python3.13t`, "t" = threaded). Default nahi hai, kuch C-extension packages abhi support nahi karte, single-thread thoda dheema ho sakta hai. 3.14 me officially supported par abhi bhi default nahi. Check: `uv run --python 3.13t python -c "import sys; print(sys._is_gil_enabled())"` → `False`.

**Python me parallelism ke tareeke (Node se compare):**

| Node | Python | Note |
|---|---|---|
| Event loop | `asyncio` | I/O-bound, ek thread, bahut saare concurrent calls |
| `worker_threads` | `threading` / `ThreadPoolExecutor` | GIL ki wajah se sirf I/O-bound me faydemand |
| PM2 cluster / `child_process` | `multiprocessing` / `ProcessPoolExecutor` | alag processes, har ek ka apna GIL → CPU-bound parallel |
| PM2 cluster (web server) | `uvicorn --workers 4` / `gunicorn -w 4` | production server ke multiple processes |

Dhyan: **PM2 cluster multi-threading nahi, multi-processing karta hai.** Python me wahi cheez `multiprocessing` hai.

**Code example (measure karke dekho):**

```python
# day01/gil_demo.py
import time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def cpu_work(n):
    while n > 0:
        n -= 1

def io_work(_):
    time.sleep(1)  # network call jaisa intezaar

def timed(label, fn):
    t = time.perf_counter(); fn(); print(f"{label:<28}{time.perf_counter()-t:5.2f}s")

N, JOBS = 20_000_000, 4

if __name__ == "__main__":      # Windows par ye guard zaroori hai
    timed("CPU  sequential", lambda: [cpu_work(N) for _ in range(JOBS)])
    with ThreadPoolExecutor(JOBS) as ex:
        timed("CPU  4 threads", lambda: list(ex.map(cpu_work, [N]*JOBS)))
    with ProcessPoolExecutor(JOBS) as ex:
        timed("CPU  4 processes", lambda: list(ex.map(cpu_work, [N]*JOBS)))
    timed("IO   sequential", lambda: [io_work(0) for _ in range(JOBS)])
    with ThreadPoolExecutor(JOBS) as ex:
        timed("IO   4 threads", lambda: list(ex.map(io_work, range(JOBS))))
```

Ek machine par output (tumhara alag hoga):
```
CPU  sequential              3.80s
CPU  4 threads               4.63s   <- threads se speedup nahi, ulta thoda dheema (GIL)
CPU  4 processes             1.73s   <- asli parallelism
IO   sequential              4.00s
IO   4 threads               1.00s   <- I/O me threads theek (GIL release hota hai)
```

**Kaun sa tareeka kab:**
- I/O-bound (API calls, DB, files) → `asyncio` (bahut saare calls) ya threads (thode/sync code)
- CPU-bound (heavy calculation) → `ProcessPoolExecutor` / `multiprocessing`

**Kya Node Python se behtar hai?** Poora nahi:
- I/O-bound me dono barabar hain (asyncio ≈ event loop, Python threads I/O me GIL chhod dete hain).
- Node ka libuv thread pool tumhara JS code parallel nahi chalata, sirf internal native kaam (fs, DNS, crypto). Node me bhi CPU loop event loop ko block karta hai.
- Sirf CPU-bound *threads* me Node ka `worker_threads` aage hai (har worker ka alag V8 isolate), par wo bhi alag memory + message copy karta hai, yaani Python processes jaisa.

**AI me Python kyun jeetta hai:** NumPy, PyTorch jaisi libraries ka asli kaam **C/C++/CUDA** me hota hai aur wo kaam ke dauran GIL chhod deti hain. Speed bhasha se nahi, us C/C++ engine se aati hai (Node se wahi engine bulao, `onnxruntime-node`, `node-llama-cpp`, to speed barabar). Python isliye jeetta hai kyunki **ecosystem** wahan hai: PyTorch, pandas, Hugging Face, eval tools, research code, aur AI jobs. Node/TS LLM-API-based product banane me bhi bilkul theek hai.

**FDE ke liye matlab:** client ka data (CSV/Excel/PDF), notebooks aur data team Python bolti hai, aur AI tooling pehle Python me aati hai, isliye Python main raasta hai. Node/TS tumhara **extra edge** hai (demo UI, frontend integration), Python backend + TS frontend sabse strong combo.

**Common mistake / gotcha:**
1. `ProcessPoolExecutor` me `if __name__ == "__main__":` bhoolna. Windows par naya process file dobara import karta hai, to processes bante hi jaate hain.
2. Chhote kaam ke liye processes banana: process start + data **pickle** hokar copy hona overhead hai. Bada kaam ho tabhi processes lo.
3. CPU-bound kaam ke liye `threading` lagana aur speedup ki ummeed rakhna.

---

## 3. Hands-on (step-by-step)

**Task:** Project `python-ai-journey` banao, `uv add requests`, ek script chalao jo GitHub API se tumhara profile laaye.

### Pehle khud try karo

Steps ka khaaka (solution mat kholo abhi):

1. Terminal me `uv init python-ai-journey` chalao, folder me jao.
2. `uv add requests`
3. `day01/github_profile.py` banao (roadmap rule: har din ka code `dayXX/` folder me).
4. Script me `https://api.github.com/users/<username>` ko `requests.get` se call karo.
5. Status code check karo (404 = user nahi mila), phir JSON se `name`, `public_repos`, `followers`, `bio` print karo.
6. `uv run day01/github_profile.py <username>` se chalao.

Agar atko to ye hints: `response.raise_for_status()`, `response.json()`, `sys.argv[1]`, `timeout=10` mat bhoolna.

<details>
<summary>Full solution dekho (pehle khud try karo!)</summary>

**Step 1-2: Setup**

```bash
uv init python-ai-journey
cd python-ai-journey
uv add requests
mkdir day01
```

**Step 3: `day01/github_profile.py`**

```python
import sys

import requests

API_URL = "https://api.github.com/users/{username}"


def fetch_profile(username):
    """GitHub se user ka profile JSON laao."""
    response = requests.get(
        API_URL.format(username=username),
        headers={"Accept": "application/vnd.github+json"},
        timeout=10,  # bina timeout ke request hamesha ke liye atak sakti hai
    )
    response.raise_for_status()  # 4xx/5xx par HTTPError raise karta hai
    return response.json()


def main():
    if len(sys.argv) != 2:
        print("Usage: uv run day01/github_profile.py <github-username>")
        sys.exit(1)

    username = sys.argv[1]
    try:
        profile = fetch_profile(username)
    except requests.HTTPError as exc:
        print(f"GitHub ne error diya: {exc}")
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"Network problem: {exc}")
        sys.exit(1)

    print(f"Name        : {profile.get('name')}")
    print(f"Bio         : {profile.get('bio')}")
    print(f"Public repos: {profile['public_repos']}")
    print(f"Followers   : {profile['followers']}")
    print(f"Profile URL : {profile['html_url']}")


if __name__ == "__main__":
    main()
```

**Step 4: Run**

```bash
uv run day01/github_profile.py torvalds
```

Expected output (values change ho sakti hain):
```
Name        : Linus Torvalds
Bio         : None
Public repos: 7
Followers   : 2xxxxx
Profile URL : https://github.com/torvalds
```

**Kya hua andar:** `requests` ne ek HTTPS GET bheja, GitHub ne JSON bheja, `.json()` ne use Python `dict` me badla (JS ke `JSON.parse` jaisa), aur `profile.get('bio')` ne missing/null ko `None` bana diya (JS ke `null` jaisa).

**Git commit:** `.venv` automatic ignore hai. `git add . && git commit -m "Day 01: uv setup + GitHub profile script"`.

</details>

---

### Extra Practice 1 (Easy)

`venv_peek.py` jaisa script likho jo print kare: Python version, `sys.executable`, aur check kare ki tum venv ke andar ho ya nahi. Phir ise do tareeke se chalao: `uv run` se aur seedha global `python` se. Dono ka output compare karo.

<details>
<summary>Solution</summary>

```python
# day01/env_check.py
import sys

print("Version   :", sys.version.split()[0])
print("Executable:", sys.executable)
print("In venv   :", sys.prefix != sys.base_prefix)
```

```bash
uv run day01/env_check.py      # In venv : True  (.venv ka python.exe)
python day01/env_check.py      # In venv : False (global python), agar tumne venv activate nahi kiya
```

Seekh: ek hi file, do alag interpreters, alag result. Isliye "kaunsa python chal raha hai" sabse pehla debugging sawaal hai.
</details>

### Extra Practice 2 (Medium)

GitHub script ko extend karo: ek se zyada usernames lo (`uv run day01/multi.py torvalds gvanrossum`), har user ke **top 3 repos by stars** print karo (endpoint: `https://api.github.com/users/<u>/repos?per_page=100`), aur ek ek `requests.Session()` reuse karo. Phir `uv tree` chalake dekho `requests` kin packages ko saath laaya.

<details>
<summary>Solution</summary>

```python
# day01/multi.py
import sys

import requests


def top_repos(session, username, n=3):
    resp = session.get(
        f"https://api.github.com/users/{username}/repos",
        params={"per_page": 100},
        timeout=10,
    )
    resp.raise_for_status()
    repos = resp.json()
    repos.sort(key=lambda r: r["stargazers_count"], reverse=True)
    return repos[:n]


def main():
    usernames = sys.argv[1:]
    if not usernames:
        print("Usage: uv run day01/multi.py <user1> [user2 ...]")
        sys.exit(1)

    # Session = TCP/TLS connection reuse (har request par naya handshake nahi)
    with requests.Session() as session:
        session.headers["Accept"] = "application/vnd.github+json"
        for user in usernames:
            print(f"\n== {user} ==")
            try:
                for repo in top_repos(session, user):
                    print(f"  {repo['stargazers_count']:>7}  {repo['name']}")
            except requests.RequestException as exc:
                print(f"  error: {exc}")


if __name__ == "__main__":
    main()
```

Note: GitHub unauthenticated requests ki rate limit ~60/hour hai. Zyada chalao to `403` milega.

`uv tree` me `requests` ke 4 dependencies dikhenge: `certifi`, `charset-normalizer`, `idna`, `urllib3`. Ye `npm ls` jaisa transitive dependency tree hai.
</details>

---

## 4. AI Connection

Aaj ka setup har AI project ki neev hai. Jab tum LLM app banaoge:

```bash
uv init rag-bot
cd rag-bot
uv add openai fastapi "uvicorn[standard]" pydantic python-dotenv
uv add --dev pytest ruff
uv run uvicorn main:app --reload      # FastAPI server (Day 43+)
```

Aur aaj ki `requests` wali skill seedhe LLM API call ka base hai. OpenAI/Anthropic SDK andar se wahi HTTPS POST + JSON karte hain:

```python
import os

import requests

# Same pattern jaisa GitHub API me: URL + headers + JSON body -> JSON response
resp = requests.post(
    "https://api.openai.com/v1/chat/completions",
    headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
    json={
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": "Namaste bol do"}],
    },
    timeout=30,
)
print(resp.json()["choices"][0]["message"]["content"])
```

Yaad rakho: **FDE client ke server par** `git clone` + `uv sync` chalake exact same environment 30 second me ban jaata hai. Agar `uv.lock` commit hai, to "mere laptop pe chal raha tha" wali problem hi nahi aati. Aur `uv run --with <pkg>` se bina project badle ek-do baar ke liye package try bhi kar sakte ho (`npx` jaisa).

---

## 5. Interview Questions

**Q1. Virtual environment kya hai aur kyun zaroori hai?**

<details>
<summary>Answer</summary>

Virtual environment ek isolated folder hai jisme project ka apna Python interpreter reference aur apne installed packages hote hain. Isse alag projects ke conflicting dependency versions ek dusre ko affect nahi karte, aur system Python safe rehta hai. Internally ye `pyvenv.cfg` aur `sys.path` me venv ke `site-packages` ko add karke kaam karta hai. Node me `node_modules` ka lagbhag yahi role hai.
</details>

**Q2. `pyproject.toml` aur `uv.lock` (ya `requirements.txt`) me kya farak hai?**

<details>
<summary>Answer</summary>

`pyproject.toml` me **declared, flexible** dependencies hoti hain (`requests>=2.32`), jo developer likhta hai. `uv.lock` me **exact resolved versions** (transitive dependencies ke saath aur hashes) hote hain, jo tool generate karta hai, taaki install reproducible ho. Ye `package.json` vs `package-lock.json` jaisa hai. Dono commit hote hain.
</details>

**Q3. `python script.py` aur `python -m package.module` me kya farak hai?**

<details>
<summary>Answer</summary>

`python script.py` file path se chalata hai aur `sys.path[0]` script ka folder hota hai. `python -m package.module` module ko import system se dhoondhta hai aur `__main__` ki tarah chalata hai, `sys.path[0]` current directory hoti hai. Isliye package ke andar relative imports sirf `-m` ke saath sahi chalte hain. `python -m pip` ka fayda ye hai ki wahi interpreter ka `pip` use hota hai jise tum chala rahe ho.
</details>

**Q4. GIL kya hai aur Python me CPU-bound parallelism kaise milti hai?**

<details>
<summary>Answer</summary>

GIL CPython ka lock hai jo ek time par ek hi thread ko bytecode chalane deta hai; ye reference counting ko thread-safe rakhta hai. Isliye pure-Python CPU-bound kaam threads se parallel nahi hota. Solution: `multiprocessing` / `ProcessPoolExecutor` (har process ka apna GIL), ya C-extension libraries (NumPy, PyTorch) jo kaam ke dauran GIL release karti hain. I/O-bound kaam me threads/asyncio theek hain kyunki I/O ke dauran GIL release hota hai. 3.13 me experimental no-GIL build bhi aaya hai.
</details>

---

## Mini Quiz (agle din se pehle)

1. `uv add requests` chalane par kaun si 3 cheezein create/update hoti hain?
2. `uv run` ke liye `activate` zaroori kyun nahi?
3. `.venv` folder git me commit hona chahiye ya nahi? Kyun?
4. REPL me `_` kya store karta hai?
5. `python -m http.server` kya karta hai?

<details>
<summary>Answers</summary>

1. `.venv/` (agar nahi tha), `pyproject.toml` (dependencies me entry), `uv.lock` (exact versions).
2. `uv run` seedha `.venv` ke interpreter ko call karta hai, aur zaroorat padne par env sync bhi karta hai.
3. Nahi. Ye generated + machine-specific hai (`node_modules` jaisa). `uv sync` se dobara ban jaata hai.
4. Last evaluated expression ki value (jo `None` nahi thi).
5. Current folder ko ek simple HTTP file server ke roop me serve karta hai.
</details>

---

**Agla step:** Code ko `python-ai-journey/day01/` me commit karo. Jab ready ho to bolo **"Day 2 start karo"**.
