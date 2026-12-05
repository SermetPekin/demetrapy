# demetrapy

[![PyPI](https://img.shields.io/pypi/v/demetrapy)](https://pypi.org/project/demetrapy/)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/SermetPekin/demetrapy/actions/workflows/ci.yml/badge.svg)](https://github.com/SermetPekin/demetrapy/actions/workflows/ci.yml)
[![Documentation Status](https://readthedocs.org/projects/demetrapy/badge/?version=latest)](https://demetrapy.readthedocs.io/en/latest/?badge=latest)

Run JDemetra+ TRAMO/SEATS directly from Python. `demetrapy` turns pandas data
into seasonally adjusted series, forecasts, diagnostics, and fitted-model
metadata without a desktop workspace or XML workflow.

## Why demetrapy

- Run TRAMO/SEATS across every numeric DataFrame column with one call.
- Receive components and forecasts as date-indexed pandas DataFrames.
- Inspect diagnostics, processing messages, and fitted ARIMA models in Python.
- Assign different user-defined calendar variables to each target series.
- Reproduce reviewed workflows with typed configuration or JSON.

## Install

Python 3.11+ and Java 9+ are required.

```bash
python -m pip install demetrapy
demetrapy check
```

To run the example notebook, install the optional Jupyter dependencies:

```bash
python -m pip install "demetrapy[notebook]"
```

The first adjustment downloads the pinned JDemetra+ 2.2.6 core JAR to
`~/.cache/demetrapy`. Set `DEMETRAPY_JAR` to use a local copy instead.

## TRAMO/SEATS in Python

This complete example adjusts ten synthetic monthly emissions series, requests
a one-year forecast, and keeps detailed model results:

```python
from demetrapy import TramoSeatsConfig, adjust_dataframe, load_monthly_emissions

data = load_monthly_emissions()
result = adjust_dataframe(
    data,
    config=TramoSeatsConfig(
        spec="RSAfull",
        preprocessing={"automodel": {"enabled": True}},
        seats={"prediction_length": 12},
    ),
    detailed=True,
)

sa = result.sa                                   # same index/columns as data
ycal = result.ycal                               # same index/columns as data
adjusted_forecast = result.adjusted_forecast     # adjusted forecast only
all_forecasts = result.to_forecast_frame()       # every forecast component
summary = result.to_summary_frame()              # one row per input series
report = result.to_html_report("tramoseats_report.html")
power_model = result.for_series("power").arima_model

print(sa.tail())
print(ycal.tail())
print(adjusted_forecast.head())
print(summary[["series", "arima", "diagnostic_count", "forecast_periods"]])
print(power_model.notation if power_model else "Model metadata unavailable")
```

`adjust_dataframe()` infers monthly, quarterly, half-yearly, or yearly
frequency from a regular `DatetimeIndex`. Each column is processed
independently and every result contains six components:

| Component | Alias | Meaning |
| --- | --- | --- |
| `observed` | `y` | input series |
| `calendar_adjusted` | `ycal` | calendar effects removed |
| `seasonally_adjusted` | `sa` | seasonal effects removed |
| `trend` | `t` | trend-cycle |
| `seasonal` | `s` | seasonal component |
| `irregular` | `i` | irregular component |

Select any component by compact or descriptive name, join its history and
forecast, inspect processing status, or export selected components:

```python
trend = result.component("t")
sa_forecast = result.forecast("sa")
complete_sa = result.combined("sa")
status = result.status

result.export("adjusted.csv", components=["sa"])
result.export("adjusted.xlsx", components=["sa", "ycal"])
```

Use `to_summary_frame()` to compare processing metadata across every target,
`to_forecast_frame()` for future values, `to_combined_frame()` for one
history-plus-forecast table, `to_html_report()` for an offline interactive
review, and `for_series(name)` to inspect one fitted model's diagnostics and
messages. `sa` and `adjusted` both alias the explicit `seasonally_adjusted`
component; `ycal` aliases `calendar_adjusted`. XLSX exports use one sheet per
selected component.

## Different Calendars for Different Series

Calendar variables live in a separate DataFrame. A mapping selects which pool
columns enter each target's model. Extra pool columns are allowed.

```python
from demetrapy import TramoSeatsConfig, adjust_dataframe, load_emissions_with_calendars

calendars = load_emissions_with_calendars()
observations = calendars.observations          # 10 target series
calendar_variables = calendars.calendar_pool   # 8 candidate regressors
config = TramoSeatsConfig(spec="RSAfull")

result = adjust_dataframe(
    observations,
    calendar_pool=calendar_variables,
    user_defined_calendars={
        1: [1, 3],
        "transport": ["working_days", "holiday_days", "mobility_index"],
    },
    config=config,
)
```

Targets and calendar variables may be selected by name or by one-based column
position. In the example, `1: [1, 3]` maps the first observation column to the
first and third calendar-pool columns. Positions start at 1, not pandas' usual
zero-based position.

See the complete 10-series example with extended TRAMO/SEATS parameters:
[examples/13_full_config_calendar_pool.py](https://github.com/SermetPekin/demetrapy/blob/main/examples/13_full_config_calendar_pool.py).

## Built-In Synthetic Data

All dataset loaders return fresh, deterministic pandas objects and require no
network access. `load_monthly_tourism()` provides hotel nights and arrivals
with multiplicative seasonality, a moving Easter effect, a level shift, and a
temporary shock. `load_monthly_industrial_production()` provides manufacturing,
mining, and utilities with working-day variation, a recession dip, and
additive outliers. Calendar-aware variants are available through
`load_tourism_with_calendars()` and
`load_industrial_production_with_calendars()`.

## More Workflows

TRAMO/SEATS is the primary workflow. The same API also supports single
sequences, X13/X11, CSV automation, a command-line interface, and a Streamlit
dashboard.

A sequence has no dates, so its frequency and start must be explicit:

```python
from demetrapy import adjust

result = adjust(
    values,
    frequency="Quarterly",
    start_year=2010,
    start_period=1,
    method="tramoseats",
    spec="RSAfull",
)
```

For batch integration, CSV files use the same processing engine:

```python
from demetrapy import adjust_csv

result = adjust_csv("input.csv", config="tramoseats.json", output="adjusted.csv")
```

X13/X11 remains available through `X13Config` or `method="x13"` when that is
the required specification.

### Compare Methods and Specifications

Run any two or more labeled typed configurations against the same data:

```python
from demetrapy import (
    TramoSeatsConfig,
    X13Config,
    compare_adjustments,
    load_monthly_retail,
    plot_comparison,
)

comparison = compare_adjustments(
    load_monthly_retail()[["sales"]],
    candidates={
        "x13-rsa4": X13Config(spec="RSA4"),
        "tramoseats-rsafull": TramoSeatsConfig(spec="RSAfull"),
    },
)

print(comparison.metrics)
print(comparison.for_series("sales").tail())
figure = plot_comparison(comparison, "sales")
figure.savefig("method_comparison.png", dpi=150)
```

`components` contains aligned results with candidate, series, and component
column levels. `metrics` reports pairwise RMSE, maximum absolute difference,
mean difference, and correlation for every series and component. The original
results remain available through `for_candidate()` for detailed inspection.
Metrics describe numerical differences; they do not select a statistically
preferred specification. `plot_comparison()` plots aligned candidates and a
difference panel relative to the first candidate; use `component=` to compare
trend, seasonal, irregular, or other components.

### Command Line

```bash
demetrapy input.csv --output adjusted.csv
demetrapy init-config --method tramoseats --output config.json
demetrapy validate config.json --data input.csv
demetrapy input.csv --config config.json --output adjusted.csv --audit audit/
```

### Dashboard

The included Streamlit dashboard runs the same X13 and TRAMO/SEATS engine as
the Python API. Start with a built-in monthly, quarterly, or calendar-adjusted
dataset, or upload your own files.

```bash
demetrapy-dashboard
```
<img width="850" alt="image" src="https://github.com/user-attachments/assets/e524932e-f7dd-49f0-b871-5096adf95c69" />

From the dashboard you can:

- adjust one or several target columns;
- preview and validate observations before processing;
- upload JSON configuration and a separate calendar-variable pool;
- map different calendar variables to each target;
- control transformation, outlier detection, and forecast horizon;
- inspect interactive components and forecasts;
- retain and compare the 10 most recent runs in the current session;
- review diagnostics, processing messages, and fitted models;
- compare X13 and TRAMO/SEATS with shared settings;
- download result tables, batch summaries, self-contained HTML reports, and a
    Python script that reproduces the latest successful run.

Ready-to-upload files are available in the
[dashboard example directory](https://github.com/SermetPekin/demetrapy/blob/main/examples/dashboard/README.md).

## Use with AI Coding Agents

`demetrapy` ships an [Agent Skill](https://agentskills.io/) that teaches AI
coding agents (Claude Code, Claude.ai, and other tools that support the
`SKILL.md` format) how to use this package correctly.

Install it from the package:

```bash
demetrapy skill install            # ~/.claude/skills (all projects)
demetrapy skill install --project  # ./.claude/skills (this project only)
demetrapy skill install --target ~/.agents/skills   # any skills directory
```

Or install it as a Claude Code plugin:

```text
/plugin marketplace add SermetPekin/demetrapy
/plugin install demetrapy@demetrapy
```

For tools without skill support, point the model at
[llms.txt](https://demetrapy.readthedocs.io/en/latest/llms.txt) or the complete
[llms-full.txt](https://demetrapy.readthedocs.io/en/latest/llms-full.txt), both
generated from the skill when the documentation is built.

The skill source is in
[src/demetrapy/skills/demetrapy](https://github.com/SermetPekin/demetrapy/blob/main/src/demetrapy/skills/demetrapy/SKILL.md).

## Citation

If you use `demetrapy` in your work, please cite:

> Pekin, S. (2026). *demetrapy: Seasonal adjustment with JDemetra+ from Python*
> [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.23326846

## Documentation

- [Read the documentation](https://demetrapy.readthedocs.io/en/latest/)
- [Quickstart](https://github.com/SermetPekin/demetrapy/blob/main/docs/QUICKSTART.md)
- [Usage](https://github.com/SermetPekin/demetrapy/blob/main/docs/USAGE.md)
- [Configuration reference](https://github.com/SermetPekin/demetrapy/blob/main/docs/CONFIGURATION.md)
- [Examples](https://github.com/SermetPekin/demetrapy/blob/main/examples/README.md)
- [Copy, run, inspect notebook](https://github.com/SermetPekin/demetrapy/blob/main/examples/notebooks/14_copy_run_inspect.ipynb)
- [Windows and offline setup](https://github.com/SermetPekin/demetrapy/blob/main/docs/WINDOWS_USAGE.md)
- [Compatibility](https://github.com/SermetPekin/demetrapy/blob/main/docs/COMPATIBILITY.md)

`demetrapy` is an independent interface to JDemetra+ and is not an official
publication of the JDemetra+ project.

Alternative Solutions

If you're exploring other ways to interact with JDemetra, consider these official solutions:

- For R users: Check out [rjdemetra](https://github.com/rjdverse/rjdemetra), the official R interface for JDemetra.
- For CLI recalculations: [JWSACruncher](https://github.com/jdemetra/jwsacruncher) is the official command-line tool to re-calculate existing Demetra workspaces.



