import pytest

from solar_markets import variant as V
from solar_markets.config import DEFAULT_CONFIG, load_config

CFG = load_config(DEFAULT_CONFIG)


def test_open_variant_drops_rwi_and_writes_elsewhere():
    v = V.variant_config(CFG, "open")
    assert "rwi" not in v["features"] and "rwi" in CFG["features"]
    assert set(v["log_features"]) <= set(v["features"])
    assert v["paths"]["outputs"].replace("\\", "/").endswith("outputs/open")
    assert v["paths"]["raw"] == CFG["paths"]["raw"]
    assert v["export"]["file_suffix"] == "_open"
    assert "BY-NC" not in v["export"]["licence"]


def test_unknown_feature_is_refused():
    cfg = CFG | {"variants": {"bad": {"drop_features": ["nope"], "licence": "x"}}}
    with pytest.raises(ValueError):
        V.variant_config(cfg, "bad")
