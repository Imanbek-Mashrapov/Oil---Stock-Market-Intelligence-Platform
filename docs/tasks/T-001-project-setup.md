# T-001: Project setup and dependencies

- **Status:** done
- **Owner:** Data Engineer
- **Stage:** 1
- **Major component:** no

## Objective
Anyone can install the project with the same library versions, and no key can be committed.

## Requirements
NFR-007, NFR-008, NFR-012, TRD 12.3, TRD 12.4

## Dependencies
None.

## Expected deliverables
- `requirements.txt`, `requirements-dev.txt`
- `.env.example`, `.gitignore`

## Acceptance criteria
- [ ] Every line in both requirements files pins an exact version with `==`, apart from comments and the `-r` line.
- [ ] In a new Python 3.11 virtual environment, `python -m pip install -r requirements-dev.txt` succeeds and `python -m pip check` reports no problems.
- [ ] `git check-ignore .env FRED_api_key.txt EIA_api_key.txt` lists all three files.
- [ ] `git ls-files` lists none of those three files, and the keys in `.env.example` are empty.
- [ ] Every third-party package that project code imports directly is pinned in one of the two files. Added 2026-12-21: `analytics/metrics.py` imports numpy, which so far only arrives through pandas (`.venv` has numpy 2.4.6).

---

## Proposed implementation
*(Implementer, for major components.)* Approach, files, risks, and changes suggested to the acceptance criteria.
**Approved by the user:** no

## Handoff
*(Implementer.)* What changed, commands run with real output, what was not run, known limits.

Date: 2026-12-21.

**What changed**
- `requirements.txt`: added `numpy==2.4.6`. That is the version already installed in `.venv`, which the final T-010 run used. No other pin changed.

Version in `.venv` before the pin:
```
> .venv\Scripts\python.exe -c "import numpy, sys; print(numpy.__version__, sys.version)"
2.4.6 3.11.5 (tags/v3.11.5:cce6ba9, Aug 24 2023, 14:38:34) [MSC v.1936 64 bit (AMD64)]
```

**Criterion 1: every line pins with `==`**
The command below prints every line that is not a pin, the `-r` line or a comment. It printed nothing, and grep exited 1 (no match).
```
> grep -nvE '==|^-r|^#' requirements.txt requirements-dev.txt
(no output)  exit=1
```
`requirements.txt`: requests==2.34.2, pandas==3.1.2, numpy==2.4.6, psycopg[binary]==3.3.10, streamlit==1.68.0, plotly==7.2.0, python-dotenv==1.2.4.
`requirements-dev.txt`: `-r requirements.txt`, pytest==9.2.0, selenium==4.55.0, pytest-html==4.2.0.

**Criterion 2: fresh Python 3.11 install and `pip check`**
A new virtual environment was created in a temporary folder outside the project, so `.venv` was not touched. It was deleted afterwards.
```
> py -3.11 -m venv <temp>\venv_fresh
> <temp>\venv_fresh\Scripts\python.exe --version
Python 3.11.5
> <temp>\venv_fresh\Scripts\python.exe -m pip install -q -r requirements-dev.txt
[notice] A new release of pip is available: 23.2.1 -> 26.3.1
[notice] To update, run: ...\python.exe -m pip install --upgrade pip
install exit=0
> <temp>\venv_fresh\Scripts\python.exe -m pip check
No broken requirements found.
check exit=0
```

**Criterion 3: `git check-ignore`**
```
> git check-ignore .env FRED_api_key.txt EIA_api_key.txt
.env
FRED_api_key.txt
EIA_api_key.txt
exit=0
```
`.gitignore` is tracked (`git ls-files .gitignore` prints `.gitignore`, and it was added in commit 9829587).

**Criterion 4: none of the three files is tracked, and the keys in `.env.example` are empty**
```
> git ls-files | grep -E '^(\.env|FRED_api_key\.txt|EIA_api_key\.txt)$'
(no output)  exit=1
```
Key and password lines in `.env.example`. A sed filter would have replaced any value with `<NON-EMPTY>`. None was replaced:
```
> grep -nE '^[A-Z_]*(KEY|PASSWORD)[A-Z_]*=' .env.example | sed -E 's/=(.+)$/=<NON-EMPTY>/'
4:FRED_API_KEY=
5:EIA_API_KEY=
12:DB_ADMIN_PASSWORD=
13:DB_LOADER_PASSWORD=
14:DB_APP_PASSWORD=
```

**Criterion 5: every third-party package that project code imports directly is pinned**
Top-level imports in `ingestion/`, `analytics/`, `app/`, `db/` and `tests/` (`grep -rhoE "^\s*(import|from) [a-zA-Z_0-9]+" --include=*.py`). Removing the standard library and the project's own packages leaves these third-party imports: `dotenv`, `numpy`, `pandas`, `plotly`, `psycopg`, `pytest`, `pytest_html`, `requests`, `selenium`, `streamlit`. Each one is pinned above. In the fresh environment, all of them import, and the installed versions match the pins:
```
> <temp>\venv_fresh\Scripts\python.exe -c "import requests, pandas, numpy, psycopg, streamlit, plotly, dotenv, pytest, selenium, pytest_html; ..."
requests 2.34.2
pandas 3.1.2
numpy 2.4.6
psycopg 3.3.10
psycopg-binary 3.3.10
streamlit 1.68.0
plotly 7.2.0
python-dotenv 1.2.4
pytest 9.2.0
selenium 4.55.0
pytest-html 4.2.0
all imports OK
```

**Nothing changed in the project environment**
```
> .venv\Scripts\python.exe -m pip check
No broken requirements found.
> .venv\Scripts\python.exe -m pytest tests/unit -q -o addopts=""
160 passed in 9.28s
```
`-o addopts=""` was used so that this run did not overwrite `tests/reports/report.html` from the final T-010 run.

**Not run / limits**
- The fresh install was done only on this Windows machine with Python 3.11.5. It was not tried on Linux or macOS, or in a Docker image.
- The Selenium end-to-end tests and integration tests were not rerun. Only the dependency file changed, and the installed numpy version is the same, so no code under test changed.
- The import scan reads only top-level `import`/`from` lines. A package imported inside a string or with `importlib` would not show up. None was expected.

## QA verification
*(QA Engineer.)*

Checked on 2026-12-21 with my own commands. The fresh environment was a new virtual environment in a temporary folder outside the project, deleted afterwards. The project `.venv` was only read. `.env` and the key files were not opened. No database was used.

| Criterion | Result | Command and evidence |
|---|---|---|
| 1. Every line pins an exact version with `==` | Pass | A Python script sorted each line of both files into comment/blank, `-r`, a pin (`name[extras]==version`) or not a pin. `requirements.txt`: line 1 comment, lines 2 to 8 PIN (requests 2.34.2, pandas 3.1.2, numpy 2.4.6, psycopg[binary] 3.3.10, streamlit 1.68.0, plotly 7.2.0, python-dotenv 1.2.4). `requirements-dev.txt`: line 1 comment, line 2 `-r requirements.txt`, lines 3 to 5 PIN (pytest 9.2.0, selenium 4.55.0, pytest-html 4.2.0). 0 lines "NOT A PIN". `grep -cE "(>=\|<=\|~=\|!=\|\*\|@ )"`: 0 in both files. |
| 2. New Python 3.11 environment: install succeeds, `pip check` clean | Pass | `py -3.11 -m venv <temp>\venv_qa`, then `python --version`: `Python 3.11.5`. `python -m pip install -r requirements-dev.txt`: `install exit=0` ("Successfully installed ... numpy-2.4.6 ... pandas-3.1.2 ... plotly-7.2.0 ..."); the only other output was pip's own upgrade notice. `python -m pip check`: `No broken requirements found.`, `check exit=0`. In that environment, `importlib.metadata.version` gave exactly the 11 pinned versions (psycopg and psycopg-binary 3.3.10), and `import analytics.service, analytics.metrics, ingestion.load, db.setup, db.seed_test_data, app.formatting, app.charts` worked. `DB_PORT=5998 python -m pytest tests/unit -q -o addopts="" -p no:cacheprovider` (nothing listens on 5998): `160 passed in 9.01s`. The environment was then deleted. |
| 3. `git check-ignore` lists all three files | Pass | `git check-ignore -v .env FRED_api_key.txt EIA_api_key.txt`: `.gitignore:2:.env .env`, `.gitignore:5:*_api_key.txt FRED_api_key.txt`, `.gitignore:5:*_api_key.txt EIA_api_key.txt`, exit 0. `.gitignore` is tracked (`git ls-files .gitignore`). |
| 4. None of the three tracked; keys in `.env.example` empty | Pass | `git ls-files \| grep -iE '(^\|/)\.env$\|api_key\|\.env\.'`: no output, exit 1. History: `git log --all --name-only \| grep -iE "(^\|/)\.env$\|api_key"`: no output, exit 1 (the repository has 1 commit). `.env.example` was read by a script that prints only names and whether a value is present: 11 assignments. Every secret-like name (`FRED_API_KEY`, `EIA_API_KEY`, `DB_ADMIN_PASSWORD`, `DB_LOADER_PASSWORD`, `DB_APP_PASSWORD`) has `value_present=False`. No other name contains KEY, PASSWORD, SECRET, TOKEN, AUTH, CREDENTIAL or PRIVATE. The other six are the public settings of CONTRACTS section 3 (`DB_HOST`, `DB_PORT`, `DB_NAME`, `TEST_DB_NAME`, plus `LOADER_MAX_RETRIES` and `APP_TODAY`, commented out), and none of them looks like a key (all 14 characters or shorter, none a long alphanumeric string). |
| 5. Every third-party package imported directly is pinned | Pass | `check_imports.py` parses all 39 `.py` files in the project (outside `.venv` and `.git`) and collects every `import` and `from ... import` at any depth: in functions, classes, `if`, `try` and `with` blocks. It also looks for `__import__`, `importlib.import_module` and `pytest.importorskip`. Then it maps each module to its distribution with `importlib.metadata.packages_distributions()`. Third-party modules and their pins: `dotenv` → python-dotenv, `numpy`, `pandas`, `plotly`, `psycopg`, `requests`, `streamlit` (requirements.txt); `pytest`, `pytest_html`, `selenium` (requirements-dev.txt). Not pinned: none. Imports below the top level: none. Dynamic imports: none. Cross-check with grep: `grep -rnE "^\s+(import\|from)\s+[A-Za-z_]"` and `grep -rnE "__import__\|import_module\|importorskip\|importlib"` in `analytics app db ingestion tests`: no match for either. Every other imported name is in the standard library (`sys.stdlib_module_names`) or one of the project's own packages. The plugin that `pytest.ini` uses (`--html`) is pytest-html, which is pinned. |

**numpy in `.venv`:** still 2.4.6 after the check (`import numpy`: `2.4.6`). `pip freeze` for the 11 pinned distributions matches the files exactly, and `pip check` gives `No broken requirements found.` `tests/reports/report.html` still has its timestamp from the final T-010 run (00:45 UTC). My unit run used `-o addopts=""`, so it did not write the report.

**Extra notes:**
- `.env.example` is untracked and not ignored (`git check-ignore .env.example` exit 1), so it can be committed as intended.
- Packages that arrive only through other packages (for example altair and pyarrow through streamlit) are not pinned. Criterion 5 does not ask for that, and `pip check` passes. A full lock file was not part of this task.

**Not tested:** installing on Linux or macOS, in a Docker image, or with a Python version other than 3.11.5; the integration, UI and end-to-end tests in the fresh environment (they need the database and a browser, and the instructions for this check exclude e2e runs).

**Verdict:** pass

## Review
*(Project Manager.)* Reviewed on 2026-12-21.

**Verdict: done.**

**What I read:** both requirements files, `.gitignore`, the Handoff and the QA table. My own read-only checks: `grep -nvE '==|^-r|^#' requirements.txt requirements-dev.txt` prints nothing (exit 1); `git check-ignore .env FRED_api_key.txt EIA_api_key.txt` lists all three; `git ls-files` lists none of them. The fresh install was made twice, separately: by the Data Engineer and by QA, each in a new Python 3.11.5 environment outside the project, and each was deleted afterwards.

| Criterion | Evidence | Accepted |
|---|---|---|
| 1. Every line pinned with `==` | Handoff grep, QA line-by-line script (0 lines that are not pins, 0 range operators), my grep | yes |
| 2. Fresh Python 3.11: install succeeds, `pip check` clean | Both: `install exit=0`, `No broken requirements found.` QA also found the 11 installed versions equal to the pins, imported the project packages, and ran `tests/unit` there: `160 passed` | yes |
| 3. `git check-ignore` lists all three | Handoff, QA (`-v` shows the `.gitignore` rule for each), my run | yes |
| 4. Not tracked; keys in `.env.example` empty | QA: not in `git ls-files` or in history; the five secret variables have no value; the other six are public settings. Neither check printed a value. | yes |
| 5. Every directly imported third-party package pinned | QA parsed all 39 `.py` files at every depth, looked for dynamic imports, and mapped each module to its distribution: 10 modules, all pinned, none dynamic. numpy is now pinned at 2.4.6. | yes |

**Effect on the final run of T-010:** none. numpy 2.4.6 was already installed and used by that run; only `requirements.txt` changed, and no code under test.

**Scope and stack:** in scope. No new package; numpy was already in use through pandas.

**Follow-ups (do not block this task)**
- Packages that arrive only through other packages (for example altair and pyarrow through streamlit) are not pinned. No criterion asks for a full lock file, and `pip check` passes. The README (T-011) should name Python 3.11 as the tested version.
- The install was tried only on Windows. The README should say so.
