# AGENTS.md

demetrapy runs JDemetra+ (TRAMO/SEATS and X13) from Python via JPype and returns pandas objects.

## Layout
- `src/demetrapy/` – package source
- `src/demetrapy/skills/demetrapy/` – agent skill (`SKILL.md`, `reference.md`); shipped with the package.
  `.github/skills/demetrapy` and `.claude/skills/demetrapy` are symlinks to it. Edit only the source copy.
- `tests/`, `docs/`, `examples/`

## Development
- Python 3.11+ and Java 9+ (on PATH or `JAVA_HOME`) are required.
- Install: `pip install -e .`
- Test: `pytest`

## Conventions
- Keep `SKILL.md` and `reference.md` in sync with public API/CLI changes.
- Keep the version in `pyproject.toml` as the single source for releases.
