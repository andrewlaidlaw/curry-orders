# Menu Population Refactor Plan

## Overview

The current [`menu-population/app.py`](menu-population/app.py) runs a Flask web server solely to expose a single `/importmenu/` HTTP endpoint that triggers a web scrape and MariaDB import. This is an unnecessarily heavy pattern for what is essentially a one-shot batch job.

The goal is to **remove Flask entirely** and rewrite the scraper/importer as a **standalone Python script** that can be executed directly or as an **OpenShift Job / CronJob**. All the critical bugs in the current code (SQL injection, bare except, fragile price parsing, DROP/CREATE on every run) will be fixed in the process.

### Scope
- Replace Flask web app with a plain Python CLI script
- Fix SQL injection (parameterised queries)
- Fix error handling (specific exceptions, proper exit codes)
- Replace DROP/CREATE with TRUNCATE (schema managed separately or via migration)
- Fix fragile price parsing using regex
- Add structured logging
- Add an OpenShift Job manifest

### Non-Goals
- No change to the MariaDB schema itself
- No migration tooling (Alembic, Flyway) — out of scope for this pass
- No multi-site abstraction yet (will be easy to add later given the decoupled structure)

---

## Sub-Tasks

---

### Sub-Task 1 — Create standalone scraper module

**Intent**
Extract all scraping and data-transformation logic from the Flask handler into a clean, importable Python module with no web framework dependency. This makes it independently testable and reusable.

**Expected Outcomes**
- A new file `menu-population/scraper.py` exists
- It exposes a single public function `scrape_menu(url: str) -> dict` (or similar) that returns structured data (categories + items) as plain Python objects
- No Flask, no DB code inside this module
- Price parsing uses `re` instead of character-offset slicing
- The "Chicken or Lamb" split logic is preserved but clearly named

**Todo List**
1. Create `menu-population/scraper.py`
2. Move the BeautifulSoup scraping logic out of `app.py` into `scrape_menu(url)`
3. Replace hardcoded character-offset price parsing with `re.search` patterns
4. Return a structured dict: `{ "categories": [...], "items": [...] }`
5. Add `logging` calls replacing all `print()` statements

**Relevant Context**
- Current scraping logic: [`app.py` lines 61–122](menu-population/app.py)
- Price parsing variants: `"Side"` prefix (lines 108–110), `" per person"` suffix (line 114), plain `£N.NN` (line 119)
- "or" split logic: lines 97–107

**Status**: `[ ] pending`

---

### Sub-Task 2 — Create database module

**Intent**
Isolate all MariaDB interaction into a separate module that uses parameterised queries throughout, handles connections safely, and replaces the destructive DROP/CREATE pattern with TRUNCATE.

**Expected Outcomes**
- A new file `menu-population/db.py` exists
- All SQL uses `%s` parameterised placeholders — no string formatting into SQL
- Tables are truncated (not dropped and recreated) before each import run
- Connection is created once and closed cleanly via a context manager or explicit teardown
- DB credentials are read from environment variables only (no hardcoded fallback password)

**Todo List**
1. Create `menu-population/db.py`
2. Add `get_connection(conn_params)` helper
3. Add `reset_tables(cursor)` — uses `TRUNCATE TABLE menu; TRUNCATE TABLE categories;` (with FK checks disabled around it)
4. Add `insert_category(cursor, categoryid, categoryname) -> int` returning the new row id
5. Add `insert_item(cursor, category_id, title, description, price)` using parameterised query
6. Replace bare `except:` with `except mariadb.Error as e:` and re-raise or log + exit
7. Remove hardcoded password fallback (raise a clear error if env var is missing)

**Relevant Context**
- Current DB setup: [`app.py` lines 34–57](menu-population/app.py)
- Current SQL strings (unsafe): lines 64–65, 82–84
- Env var reads: lines 10–13

**Status**: `[ ] pending`

---

### Sub-Task 3 — Create the CLI entry point

**Intent**
Wire the scraper and DB modules together into a `main.py` script that can be run with `python main.py <url>` (or via an env var), returns a non-zero exit code on failure, and produces structured log output suitable for OpenShift log aggregation.

**Expected Outcomes**
- A new file `menu-population/main.py` exists
- Script accepts the target URL via `--url` CLI argument OR a `MENU_URL` environment variable
- Exits with code `0` on success, `1` on any failure
- All output goes through `logging` (not `print`)
- Flask and `asyncio` imports are gone
- The old `app.py` can be deleted (or kept temporarily for reference)

**Todo List**
1. Create `menu-population/main.py`
2. Set up `argparse` to accept `--url` (falls back to `MENU_URL` env var)
3. Configure `logging.basicConfig` with level from `LOG_LEVEL` env var (default `INFO`)
4. Call `scraper.scrape_menu(url)` then `db` functions inside a `try/except` block
5. Print a summary on success, log the error and `sys.exit(1)` on failure
6. Update `requirements.txt` — remove `Flask[async]`, remove `gunicorn`

**Relevant Context**
- Current entry point: [`app.py` lines 149–150](menu-population/app.py)
- Env vars currently used: `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_NAME`

**Status**: `[ ] pending`

---

### Sub-Task 4 — Add OpenShift Job manifest

**Intent**
Provide a Kubernetes/OpenShift `Job` manifest so the script can be run as a one-shot job on the cluster, with credentials injected via a `Secret`.

**Expected Outcomes**
- A new file `menu-population/openshift-job.yaml` exists
- The Job runs the container with `python main.py`
- All DB credentials and `MENU_URL` are injected via `envFrom` referencing a `Secret`
- `restartPolicy: Never` is set (one-shot import)
- A `CronJob` variant is included as a comment for scheduled use

**Todo List**
1. Create `menu-population/openshift-job.yaml`
2. Define a `Job` spec with the correct container image reference (placeholder)
3. Add `env` entries for `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_NAME`, `MENU_URL` sourced from a `Secret`
4. Add `restartPolicy: Never` and `backoffLimit: 2`
5. Add a commented-out `CronJob` variant

**Relevant Context**
- Env vars needed: `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`, `DATABASE_NAME`, `MENU_URL`

**Status**: `[ ] pending`
