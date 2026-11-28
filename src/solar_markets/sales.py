"""Step 4a: turn GOGLA solar sales into an independent national control total.

Inputs:  data/reference/gogla_rwa_sales.csv  semi-annual / annual units sold (GOGLA affiliates)
         reports/labels_summary.json         census households and solar share (for comparison)
Outputs: reports/gogla_control_total.json    installed base and solar household share per
                                             scenario, the central value used by calibration
         reports/gogla_control_total.csv     the same scenarios as a table
         reports/gogla_sales.png             sales per period and the installed base over time
Owner:   C (model); see Part 10 of the team playbook (GOGLA as control total).

    python -m solar_markets.sales --config config.yml

GOGLA sales are national and affiliate-reported, so they cannot say *where* solar is; they can
say *how much*. Solar products work for a few years, so the installed base on a date is the sum
of units sold during the product lifetime before it (sales spread evenly over each period).
Dividing by the number of households gives a solar household share that does not come from the
census, which is what calibration needs. The answer depends on two assumptions we cannot
measure (lifetime, and the share of the market GOGLA affiliates report), so every scenario is
reported and the range is the honest result.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from solar_markets.config import PROJECT_ROOT, cli_args, get_paths, load_config


def read_sales(path: Path) -> pd.DataFrame:
    sales = pd.read_csv(path, parse_dates=["start", "end"])
    if (sales["end"] < sales["start"]).any():
        raise ValueError(f"A period in {path.name} ends before it starts")
    return sales.sort_values("start").reset_index(drop=True)


def installed_base(sales: pd.DataFrame, at: pd.Timestamp, lifetime_years: float) -> float:
    """Units still working on `at`: units sold in (at - lifetime, at], sales spread evenly over
    each period, so a period only partly inside the window counts in proportion."""
    window_start = at - pd.Timedelta(days=365.25 * lifetime_years)
    end = sales["end"] + pd.Timedelta(days=1)          # periods include their last day
    length = (end - sales["start"]).dt.days
    overlap = (np.minimum(end, at) - np.maximum(sales["start"], window_start)).dt.days.clip(lower=0)
    return float((sales["units"] * overlap / length).sum())


def solar_share(installed: float, households: float, coverage: float,
                units_per_household: float) -> float:
    """Share of households with a working solar product.

    `coverage` is the share of all solar sales that GOGLA affiliates report (1 = all of them);
    `units_per_household` corrects for households that own more than one product.
    """
    if not 0 < coverage <= 1:
        raise ValueError(f"coverage must be in (0, 1], got {coverage}")
    return min(1.0, installed / coverage / units_per_household / households)


def scenarios(sales: pd.DataFrame, at: pd.Timestamp, households: float, scfg: dict
              ) -> pd.DataFrame:
    rows = []
    for life in scfg["lifetime_years"]:
        base = installed_base(sales, at, life)
        for cov in scfg["coverage"]:
            for upp in scfg["units_per_household"]:
                rows.append({"lifetime_years": life, "coverage": cov,
                             "units_per_household": upp, "installed_units": base,
                             "solar_share": solar_share(base, households, cov, upp)})
    return pd.DataFrame(rows)


def save_plot(sales: pd.DataFrame, at: pd.Timestamp, lifetimes: list[float], out: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    colours = np.where(sales["status"] == "published", "tab:orange", "tab:grey")
    bars = a1.bar(sales["period"], sales["units"] / 1e3, color=colours)
    for bar, days in zip(bars, (sales["end"] - sales["start"]).dt.days):
        if days > 200:                                   # a full year, not a half year
            bar.set_hatch("//")
    a1.set(ylabel="thousand units sold (GOGLA affiliates)",
           title="Rwanda solar kit sales\n(grey = derived from % change; hatched = full year)")
    a1.tick_params(axis="x", rotation=60)
    days = pd.date_range(sales["start"].min() + pd.Timedelta(days=365), sales["end"].max(),
                         freq="MS")
    for life in lifetimes:
        a2.plot(days, [installed_base(sales, d, life) / 1e3 for d in days],
                label=f"{life:g}-year lifetime")
    a2.axvline(at, color="black", lw=1, ls="--")
    a2.text(at, a2.get_ylim()[1] * 0.95, " census", fontsize=8)
    a2.set(ylabel="thousand units still working", title="Installed base")
    a2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def run(cfg: dict) -> dict:
    paths = get_paths(cfg)
    scfg = cfg["sales"]
    sales = read_sales(PROJECT_ROOT / scfg["file"])
    at = pd.Timestamp(scfg["reference_date"])
    summary_file = paths.reports / "labels_summary.json"
    census = json.loads(summary_file.read_text()) if summary_file.exists() else {}
    households = scfg.get("households") or census.get("n_households_weighted")
    if not households:
        raise FileNotFoundError("Set sales.households or run the labels stage first")

    table = scenarios(sales, at, float(households), scfg)
    central = table[(table["lifetime_years"] == scfg["central"]["lifetime_years"])
                    & (table["coverage"] == scfg["central"]["coverage"])
                    & (table["units_per_household"] == scfg["central"]["units_per_household"])]
    if len(central) != 1:
        raise ValueError("sales.central must be one of the listed scenarios")
    central = central.iloc[0]

    used = sales[sales["end"] < at]
    window = sales[(sales["end"] >= at - pd.Timedelta(days=365.25 * max(scfg["lifetime_years"])))
                   & (sales["start"] <= at)]
    report = {
        "source": "GOGLA Global Off-Grid Solar Market Reports and Rwanda Country Brief "
                  f"({Path(scfg['file']).name})",
        "reference_date": str(at.date()),
        "households": float(households),
        "central": {k: float(central[k]) for k in central.index},
        "central_share": float(central["solar_share"]),
        "range": [float(table["solar_share"].min()), float(table["solar_share"].max())],
        "derived_periods_in_window": window.loc[window["status"] != "published",
                                                "period"].tolist(),
        "periods_before_reference": len(used),
        "compare": {k: v for k, v in {
            "census_2022_main_light_solar": census.get("solar_share"),
            **scfg.get("compare", {})}.items() if v is not None},
        "assumptions": scfg["notes"],
        "generated": str(date.today()),
    }
    table.to_csv(paths.reports / "gogla_control_total.csv", index=False)
    (paths.reports / "gogla_control_total.json").write_text(json.dumps(report, indent=2))
    save_plot(sales, at, scfg["lifetime_years"], paths.reports / "gogla_sales.png")

    print(f"Installed base on {at.date()} ({len(table)} scenarios):")
    print(table.round(3).to_string(index=False))
    print(f"Central: {report['central_share']:.1%} of {households:,.0f} households "
          f"(range {report['range'][0]:.1%} - {report['range'][1]:.1%})")
    for name, value in report["compare"].items():
        print(f"  compare {name}: {value:.1%}")
    return report


def main() -> None:
    args = cli_args(__doc__.splitlines()[0])
    cfg = load_config(args.config)
    get_paths(cfg).ensure()
    run(cfg)


if __name__ == "__main__":
    main()
