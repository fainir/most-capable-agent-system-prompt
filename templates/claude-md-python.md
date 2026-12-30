# CLAUDE.md example for a Python project (uv, pytest, Ruff)

Copy the block to `CLAUDE.md` in the root of your repository, or to `AGENTS.md` for Codex and others. Change the names, and delete what does not fit.

```markdown
# Shop

Prices and orders behind the web shop. Python 3.13, managed with uv.

## Commands
- Install: `uv sync`
- One test: `uv run pytest tests/test_cart.py::test_total -q`
- All tests: `uv run pytest -q`
- Format and lint: `uv run ruff format && uv run ruff check --fix`
- Types: `uv run ty check`

While you work, run the one test that matters. Before you say it is done, run all tests, lint and types.

## Dependencies
- Add with `uv add <name>`, development tools with `uv add --dev <name>`. Never `pip install`.
- Commit `uv.lock` together with `pyproject.toml`. Never edit it by hand.
- Ask before you add a dependency.

## Code
- The package is in `src/shop`. Import it as `shop`, never as `src.shop`.
- Every function has type hints. Fix a type error, do not silence it.
- Raise the errors from `src/shop/errors.py`. Do not return `None` to signal a failure.
- Current time: `datetime.now(UTC)`, never `datetime.utcnow()`.

## Tests
- A bug fix starts with a test that fails without it.
- Look in `tests/conftest.py` for a fixture before you write one.
- No network and no real waiting in tests.

## Careful
- `migrations/versions/` is history. Add a migration, never change one that is on main.
- Settings come from environment variables, see `.env.example`. Never print their values.
```

## Why these lines

| Line | What happens without it |
|---|---|
| Never `pip install` | A `.venv` made by uv contains no pip. `pip install` lands in some other Python on the machine, and neither `pyproject.toml` nor the lockfile knows about it |
| `tests/test_cart.py::test_total` | The agent runs the whole suite after every edit. That is slow, and long output pushes other things out of its memory |
| `shop`, never `src.shop` | `import src.shop` works in the root of the repository and nowhere else |
| `datetime.now(UTC)` | `utcnow()` returns a time without a timezone. It has been [deprecated since Python 3.12](https://docs.python.org/3/library/datetime.html#datetime.datetime.utcnow) |

## Lines for other setups

**FastAPI**

```markdown
- Start: `uv run fastapi dev src/shop/main.py`, then http://127.0.0.1:8000/docs
- Routes are in `src/shop/routes/`, one file per resource. They call `src/shop/services/` and contain no SQL.
```

**Django**

```markdown
- Start: `uv run python manage.py runserver`
- One test: `uv run python manage.py test shop.tests.CartTests.test_total`
- After changing a model: `uv run python manage.py makemigrations`, and commit the migration
```

**Poetry in place of uv:** `poetry install`, `poetry add <name>`, `poetry run pytest ...`

**mypy or Pyright in place of ty:** `uv run mypy src`, or `uv run pyright`

---

The commands of the example ran in a new project on December 30, 2026, with pytest 9.2, Ruff 0.17 and ty 1.5. Other stacks and an empty template: [CLAUDE.md template](claude-md-template.md). Something is outdated? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
