from importlib.metadata import version as package_version


project = "demetrapy"
author = "Sermet Pekin"
copyright = "2026, Sermet Pekin"
release = package_version("demetrapy")

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
]

source_suffix = {
    ".md": "markdown",
    ".rst": "restructuredtext",
}
exclude_patterns = ["_build"]

html_theme = "furo"
html_title = f"demetrapy {release}"
html_theme_options = {
    "source_repository": "https://github.com/SermetPekin/demetrapy/",
    "source_branch": "main",
    "source_directory": "docs/",
}

autodoc_member_order = "bysource"
autodoc_typehints = "description"
myst_enable_extensions = ["colon_fence"]

# --- llms.txt -------------------------------------------------------------
# Publish AI-agent-friendly summaries (https://llmstxt.org/) generated from the
# bundled Agent Skill so the docs site and SKILL.md never drift apart.
from pathlib import Path as _Path

_DOCS = _Path(__file__).resolve().parent
_SKILL = _DOCS.parent / "src" / "demetrapy" / "skills" / "demetrapy"
_EXTRA = _DOCS / "_build" / "llms_extra"
_SITE = "https://demetrapy.readthedocs.io/en/latest"


def _skill_body(text: str) -> str:
    if text.startswith("---\n"):
        text = text.split("\n---\n", 1)[1]
    return text.strip() + "\n"


def _write_llms_files() -> None:
    skill = _skill_body((_SKILL / "SKILL.md").read_text(encoding="utf-8"))
    skill = skill.replace(
        "[reference.md](reference.md)", f"{_SITE}/llms-full.txt"
    )
    reference = (_SKILL / "reference.md").read_text(encoding="utf-8")
    pages = [
        ("Quickstart", "QUICKSTART", "install, check, and a first TRAMO/SEATS run"),
        ("Usage", "USAGE", "DataFrame, sequence, CSV, CLI, and dashboard workflows"),
        ("Configuration", "CONFIGURATION", "every TRAMO/SEATS and X13 option"),
        ("Windows and offline setup", "WINDOWS_USAGE", "Java and JAR setup"),
        ("Compatibility", "COMPATIBILITY", "supported versions"),
        ("API reference", "api", "public functions and classes"),
    ]
    links = "\n".join(
        f"- [{title}]({_SITE}/{page}.html): {note}" for title, page, note in pages
    )
    llms = (
        "# demetrapy\n\n"
        "> Python package that runs JDemetra+ 2.2.6 TRAMO/SEATS and X13 seasonal "
        "adjustment on pandas DataFrames, CSV files, or plain sequences, returning "
        "seasonally adjusted, calendar-adjusted, trend, seasonal, and irregular "
        "components plus forecasts and diagnostics.\n\n"
        f"{skill.split(chr(10), 1)[1].strip()}\n\n"
        f"## Docs\n\n{links}\n\n"
        "## Optional\n\n"
        f"- [Full reference]({_SITE}/llms-full.txt): this guide plus every "
        "configuration option in one file\n"
        "- [Source code](https://github.com/SermetPekin/demetrapy)\n"
        "- [PyPI](https://pypi.org/project/demetrapy/)\n"
    )
    _EXTRA.mkdir(parents=True, exist_ok=True)
    (_EXTRA / "llms.txt").write_text(llms, encoding="utf-8")
    (_EXTRA / "llms-full.txt").write_text(skill + "\n" + reference, encoding="utf-8")


_write_llms_files()
html_extra_path = [str(_EXTRA)]
