import copy
import json

import pandas as pd
import pytest

from solar_markets import sales as S
from solar_markets.config import DEFAULT_CONFIG, PROJECT_ROOT, load_config

CFG = load_config(DEFAULT_CONFIG)


def halves(units: list[int], first_year: int = 2020) -> pd.DataFrame:
    rows = []
    for i, u in enumerate(units):
        year, h = first_year + i // 2, i % 2
        start = pd.Timestamp(year, 1 if h == 0 else 7, 1)
        end = pd.Timestamp(year, 6, 30) if h == 0 else pd.Timestamp(year, 12, 31)
        rows.append({"period": f"H{h + 1} {year}", "start": start, "end": end, "units": u,
                     "status": "published"})
    return pd.DataFrame(rows)


def test_installed_base_counts_whole_periods_inside_the_lifetime():
    sales = halves([100, 200, 300, 400])                    # 2020 H1 ... 2021 H2
    at = pd.Timestamp(2022, 1, 1)
    assert S.installed_base(sales, at, 1.0) == pytest.approx(700, rel=0.01)   # 2021 only
    assert S.installed_base(sales, at, 2.0) == pytest.approx(1000, rel=0.01)  # everything
    assert S.installed_base(sales, at, 10.0) == pytest.approx(1000)


def test_installed_base_prorates_a_period_cut_by_the_date():
    sales = halves([100, 200])                               # 2020 H1, H2
    at = pd.Timestamp(2020, 10, 1)                           # half of H2 2020 has happened
    assert S.installed_base(sales, at, 5.0) == pytest.approx(100 + 200 * 92 / 184, rel=0.01)


def test_solar_share_applies_coverage_and_units_per_household():
    assert S.solar_share(100, 1000, 1.0, 1.0) == pytest.approx(0.1)
    assert S.solar_share(100, 1000, 0.5, 1.0) == pytest.approx(0.2)
    assert S.solar_share(100, 1000, 1.0, 2.0) == pytest.approx(0.05)
    assert S.solar_share(5000, 1000, 1.0, 1.0) == 1.0
    with pytest.raises(ValueError):
        S.solar_share(100, 1000, 0.0, 1.0)


def test_reference_table_is_complete_and_sourced():
    sales = S.read_sales(PROJECT_ROOT / CFG["sales"]["file"])
    assert (sales["units"] > 0).all()
    assert set(sales["status"]) <= {"published", "derived"}
    assert sales["source"].notna().all() and sales["page"].notna().all()
    assert (sales["start"].iloc[1:].to_numpy() > sales["end"].iloc[:-1].to_numpy()).all()


def test_run_writes_scenarios_and_a_central_share(tmp_path):
    cfg = copy.deepcopy(CFG)
    cfg["paths"] = {k: str(tmp_path / k) for k in cfg["paths"]}
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports" / "labels_summary.json").write_text(
        json.dumps({"solar_share": 0.139, "n_households_weighted": 3_312_743}))
    report = S.run(cfg)
    s = cfg["sales"]
    n = len(s["lifetime_years"]) * len(s["coverage"]) * len(s["units_per_household"])
    table = pd.read_csv(tmp_path / "reports" / "gogla_control_total.csv")
    assert len(table) == n
    assert report["range"][0] <= report["central_share"] <= report["range"][1]
    assert 0.05 < report["central_share"] < 0.4
    assert report["compare"]["census_2022_main_light_solar"] == 0.139
    assert (tmp_path / "reports" / "gogla_sales.png").exists()
