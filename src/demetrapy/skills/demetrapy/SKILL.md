---
name: demetrapy
description: Seasonally adjust time series in Python with JDemetra+ TRAMO/SEATS or X13 using the demetrapy package. Use when the user wants seasonal adjustment, deseasonalized or calendar-adjusted series, trend/seasonal/irregular decomposition, TRAMO/SEATS, X13-ARIMA/X11, JDemetra+, RegARIMA models, or seasonally adjusted forecasts from pandas DataFrames, CSV files, or the command line.
---

# demetrapy: JDemetra+ seasonal adjustment from Python

`demetrapy` runs JDemetra+ 2.2.6 core (TRAMO/SEATS and X13) through JPype and
returns pandas objects. Docs: https://demetrapy.readthedocs.io/

## Setup

Requires Python 3.11+ and Java 9+ on PATH (or `JAVA_HOME` set).

```bash
python -m pip install demetrapy
demetrapy check          # verifies Python, Java, JPype, and the JDemetra+ JAR
```

The first run downloads the pinned JDemetra+ JAR to `~/.cache/demetrapy`.
Offline or locked-down machines: set `DEMETRAPY_JAR` to a local JAR path.
If anything fails, run `demetrapy check` first and follow its `Fix:` lines.

## Default workflow: DataFrame + TRAMO/SEATS

Prefer `adjust_dataframe` with a typed config. Every numeric column is adjusted
independently; the index must be a regular `DatetimeIndex` (monthly, quarterly,
half-yearly, or yearly). Frequency is inferred from the index.

```python
from demetrapy import TramoSeatsConfig, adjust_dataframe

result = adjust_dataframe(
    df,                                   # DatetimeIndex, one column per series
    config=TramoSeatsConfig(
        spec="RSAfull",
        preprocessing={"automodel": {"enabled": True}},
        seats={"prediction_length": 12},  # forecast periods; -1 = one year
    ),
    detailed=True,                        # keep diagnostics, messages, ARIMA model
)

sa = result.sa                    # seasonally adjusted, same index/columns as df
trend = result.component("t")
fc = result.adjusted_forecast     # SA forecast
summary = result.to_summary_frame()   # one row per series: arima, counts, horizon
model = result.for_series("col").arima_model   # .notation, .automatic
result.export("adjusted.xlsx", components=["sa", "ycal"])
result.to_html_report("report.html")
```

Components (descriptive name / alias): `observed`/`y`, `calendar_adjusted`/`ycal`,
`seasonally_adjusted`/`sa` (also `adjusted`), `trend`/`t`, `seasonal`/`s`,
`irregular`/`i`. Use `result.forecast(name)`, `result.combined(name)`
(history + forecast), `to_forecast_frame()`, `to_combined_frame()`.

## Choosing method and spec

- TRAMO/SEATS presets: `RSA0` `RSA1` `RSA2` `RSA3` `RSA4` `RSA5` `RSAfull`.
- X13 presets: `RSAX11` `RSA0` ... `RSA5` (use `X13Config` or `method="x13"`).
- JDemetra+ preset meanings: `RSA0` level, airline model; `RSA1` log/level
  test, outliers, airline; `RSA2` + working days and Easter; `RSA3` log/level,
  outliers, automatic ARIMA; `RSA4` + working days and Easter (package
  default); `RSA5` + trading days and Easter; `RSAfull` (TRAMO/SEATS only)
  pre-tests trading/working days, Easter, outliers, automatic ARIMA.
- `adjust()` with no method defaults to **X13 RSA4** for backward compatibility.
  Pass `method="tramoseats"` or use `TramoSeatsConfig` explicitly when the user
  asks for TRAMO/SEATS.
- To compare candidate specs, use `compare_adjustments(df, candidates={...})`;
  its `metrics` are numerical differences, not a statistical model choice.

## Other entry points

```python
from demetrapy import adjust, adjust_csv

# Plain sequence (no dates): frequency and start are required
r = adjust(values, frequency="Quarterly", start_year=2010, start_period=1,
           method="tramoseats", spec="RSAfull", detailed=True)
r.components.seasonally_adjusted.values

# CSV with `date` and `value` columns (override via date_column/value_column)
adjust_csv("input.csv", config="tramoseats.json", output="adjusted.csv")
```

```bash
demetrapy init-config --method tramoseats --output config.json
demetrapy validate config.json --data input.csv   # no Java needed
demetrapy input.csv --config config.json --output adjusted.csv --audit audit/
demetrapy input.csv --method tramoseats --spec RSAfull --plot-output plot.png
demetrapy-dashboard                                 # Streamlit UI
```

## User-defined calendar regressors

Calendar variables go in a separate DataFrame (`calendar_pool`) with the same
frequency, covering every target period. Map each target to its regressors:

```python
result = adjust_dataframe(
    obs,
    calendar_pool=cal,
    user_defined_calendars={1: [1, 3], "transport": ["working_days", "holiday_days"]},
    config=TramoSeatsConfig(spec="RSAfull"),
)
```

Integer keys/selectors are **one-based** column positions (not pandas
zero-based). Selecting user-defined variables disables built-in trading-day,
working-day, and leap-year regressors; Easter stays independent.

## Gotchas

- Wrong-engine options raise `ValueError` (e.g. `seats` with X13, X11 options
  with TRAMO/SEATS). Validate configs before running long batches.
- Explicit `preprocessing.arima` (`p,d,q,bp,bd,bq,mean`) overrides `automodel`.
- Irregular or gappy indexes are rejected; resample/clean data first.
- Do not pass `frequency`, `start_year`, `start_period`, or `calendar_variables`
  to `adjust_dataframe`; they are derived from the index and mapping.
- Check `result.status` / `to_summary_frame()` and
  `result.for_series(name).messages` after batch runs for failures or warnings.
- Use the bundled synthetic datasets (`load_monthly_retail()`,
  `load_monthly_emissions()`, `load_monthly_tourism()`,
  `load_quarterly_production()`, `*_with_calendars()`) for examples and tests.

For every configuration option (transform, ARIMA, automodel, estimate,
calendar, outliers, SEATS, X11), read [reference.md](reference.md).
