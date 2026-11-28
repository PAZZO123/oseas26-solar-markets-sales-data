"""Re-run model, calibration and export for a variant of the layers, e.g. without one input.

Inputs:  everything the model, calibrate and export stages read, plus `variants.<name>` in
         config.yml (features to drop, file suffix, licence)
Outputs: outputs/<name>/<iso3>_ogs_*_<year>_1km<suffix>.tif + .yml
         reports/<name>/...                  the variant's CV, calibration and SHAP reports
         reports/variant_<name>.json         blocked CV of the variant next to the main layers
Owner:   C (model).

    python -m solar_markets.variant --config config.yml            # every variant
    python -m solar_markets.variant --config config.yml --name open

The `open` variant drops the Meta Relative Wealth Index, the only input under a non-commercial
licence (CC BY-NC 4.0), so its layers can be CC BY 4.0 and used commercially (e.g. by solar
companies or for-profit planners). The feature stack and labels are shared with the main run.
"""

from __future__ import annotations

import argparse
import copy
import json
import shutil
from pathlib import Path

import pandas as pd

from solar_markets.config import DEFAULT_CONFIG, get_paths, load_config

SHARED_REPORTS = ("labels_summary.json", "gogla_control_total.json")


def variant_config(cfg: dict, name: str) -> dict:
    """The main config with the variant's features dropped and its own output folders."""
    spec = cfg["variants"][name]
    out = copy.deepcopy(cfg)
    drop = set(spec.get("drop_features", []))
    unknown = drop - set(cfg["features"])
    if unknown:
        raise ValueError(f"variant {name} drops unknown features {sorted(unknown)}")
    out["features"] = [f for f in cfg["features"] if f not in drop]
    out["log_features"] = [f for f in cfg.get("log_features", []) if f not in drop]
    for key in ("outputs", "reports", "models"):
        out["paths"][key] = str(Path(cfg["paths"][key]) / name)
    out["export"] = out["export"] | {"file_suffix": spec.get("file_suffix", f"_{name}"),
                                     "licence": spec["licence"],
                                     "version": f"{cfg['export']['version']}, {name} variant"}
    return out


def blocked_scores(reports: Path) -> pd.DataFrame:
    cv = pd.read_csv(reports / "cv_results.csv")
    return cv[cv["cv"].str.startswith("blocked")].set_index(["target", "model"])[["r2", "mae_pp"]]


def run(cfg: dict, name: str) -> dict:
    from solar_markets import calibrate, export, model

    vcfg = variant_config(cfg, name)
    main_paths, paths = get_paths(cfg), get_paths(vcfg)
    paths.ensure()
    for f in SHARED_REPORTS:
        if (main_paths.reports / f).exists():
            shutil.copy(main_paths.reports / f, paths.reports / f)
    print(f"== variant {name}: features {', '.join(vcfg['features'])}")
    model.run(vcfg)
    calibrate.run(vcfg)
    export.run(vcfg)

    variant, main = blocked_scores(paths.reports), None
    if (main_paths.reports / "cv_results.csv").exists():
        main = blocked_scores(main_paths.reports)
    rows = []
    for (target, mdl), r in variant.iterrows():
        row = {"target": target, "model": mdl, "r2": r["r2"], "mae_pp": r["mae_pp"]}
        if main is not None and (target, mdl) in main.index:
            row |= {"r2_main": main.loc[(target, mdl), "r2"],
                    "mae_pp_main": main.loc[(target, mdl), "mae_pp"]}
        rows.append(row)
    choice = json.loads((paths.reports / "model_choice.json").read_text())
    report = {"variant": name, "features": vcfg["features"], "licence": vcfg["export"]["licence"],
              "map_models": {t: c["model"] for t, c in choice.items()},
              "blocked_cv": rows}
    (main_paths.reports / f"variant_{name}.json").write_text(json.dumps(report, indent=2))
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="path to config.yml")
    parser.add_argument("--name", help="variant name in config.yml (default: all variants)")
    args = parser.parse_args()
    cfg = load_config(args.config)
    for name in [args.name] if args.name else list(cfg.get("variants", {})):
        run(cfg, name)


if __name__ == "__main__":
    main()
