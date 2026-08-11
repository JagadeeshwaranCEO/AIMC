"""
ACRConfig contract tests: defaults, env parsing, file loading, merging.

Load order: explicit constructor args > config file > environment > defaults.
Malformed input must raise ACRConfigurationError, never bare ValueError.
"""

import json

import pytest

from runtime.acr_runtime import ACRRuntime
from runtime.config import ACRConfig
from runtime.exceptions import ACRConfigurationError


def test_defaults():
    cfg = ACRConfig()
    assert cfg.seed == 42
    assert cfg.log_level == "WARNING"
    assert cfg.default_device_type == "emulator"
    assert cfg.default_rows == 8
    assert cfg.default_cols == 8
    assert cfg.enable_telemetry is True


def test_from_env_overrides():
    cfg = ACRConfig.from_env({
        "ACR_SEED": "7",
        "ACR_DEVICE_TYPE": "rram",
        "ACR_ROWS": "16",
        "ACR_ENABLE_TELEMETRY": "no",
    })
    assert cfg.seed == 7
    assert cfg.default_device_type == "rram"
    assert cfg.default_rows == 16
    assert cfg.enable_telemetry is False


@pytest.mark.parametrize(
    "env,match",
    [
        ({"ACR_SEED": "not-a-number"}, "ACR_SEED"),
        ({"ACR_ROWS": "wide"}, "ACR_ROWS"),
        ({"ACR_COLS": "1.5"}, "ACR_COLS"),
        ({"ACR_DRIFT_PROBE_DT": "soon"}, "ACR_DRIFT_PROBE_DT"),
    ],
)
def test_malformed_env_raises_configuration_error(env, match):
    with pytest.raises(ACRConfigurationError, match=match):
        ACRConfig.from_env(env)


def test_from_file_roundtrip(tmp_path):
    path = tmp_path / "acr_config.json"
    path.write_text(json.dumps({
        "seed": 3,
        "default_rows": 32,
        "custom_plugin": "a/b",
    }))
    cfg = ACRConfig.from_file(path)
    assert cfg.seed == 3
    assert cfg.default_rows == 32
    assert cfg.extra == {"custom_plugin": "a/b"}


def test_from_file_malformed_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not json")
    with pytest.raises(ACRConfigurationError, match="Invalid JSON"):
        ACRConfig.from_file(path)


def test_from_file_non_object(tmp_path):
    path = tmp_path / "list.json"
    path.write_text("[1, 2, 3]")
    with pytest.raises(ACRConfigurationError, match="JSON object"):
        ACRConfig.from_file(path)


def test_merge_overrides_and_accumulates_extra():
    cfg = ACRConfig(seed=1)
    merged = cfg.merge({"seed": 9, "novel_key": 42})
    assert merged.seed == 9
    assert merged.extra["novel_key"] == 42


def test_merge_does_not_mutate_original():
    cfg = ACRConfig(seed=1)
    cfg.merge({"seed": 9})
    assert cfg.seed == 1


def test_merge_none_returns_self():
    cfg = ACRConfig(seed=5)
    assert cfg.merge(None) is cfg
    assert cfg.merge({}) is cfg


def test_to_dict_includes_all_fields():
    cfg = ACRConfig(seed=2)
    data = cfg.to_dict()
    assert data["seed"] == 2
    assert set(data) >= {
        "seed", "log_level", "default_device_type", "default_rows",
        "default_cols", "characterization_pulses", "drift_probe_dt",
        "enable_telemetry", "extra",
    }


def test_runtime_honors_config_seed():
    runtime = ACRRuntime(config=ACRConfig(seed=11))
    assert runtime.seed == 11
    runtime.connect(rows=4, cols=4, device_type="emulator")
    assert runtime.read().shape == (4, 4)


def test_runtime_constructor_seed_overrides_config():
    runtime = ACRRuntime(seed=5, config=ACRConfig(seed=11))
    assert runtime.seed == 5


def test_runtime_from_env_seed():
    runtime = ACRRuntime(config=ACRConfig.from_env({"ACR_SEED": "123"}))
    assert runtime.seed == 123
