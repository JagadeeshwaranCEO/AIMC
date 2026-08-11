"""
JSON-schema contract tests for the device-profile data contract.

Both runtime/profiler.py (real) and dashboard/mock_data.py (fake) must produce
the shape defined in schemas/device_profile.schema.json.
"""

import json
import sys

import pytest

from runtime.exceptions import ACRConfigurationError
from runtime.schema import validate_device_profile

REQUIRED_CELL_FIELDS = [
    "gamma_up_est",
    "gamma_down_est",
    "pulse_gain_est",
    "write_noise_std_est",
    "read_noise_std_est",
    "drift_rate_est",
]


@pytest.fixture
def valid_profile():
    return {
        "cells": [
            {
                "cell_id": 0,
                "gamma_up_est": 1.1,
                "gamma_down_est": 1.2,
                "pulse_gain_est": 0.05,
                "write_noise_std_est": 0.01,
                "read_noise_std_est": 0.005,
                "drift_rate_est": -0.0001,
                "g_min_phys": 1.0,
                "g_max_phys": 25.0,
                "n_pulses_used": 30,
            },
            {
                "cell_id": 1,
                "gamma_up_est": 0.9,
                "gamma_down_est": 1.4,
                "pulse_gain_est": 0.04,
                "write_noise_std_est": 0.008,
                "read_noise_std_est": 0.004,
                "drift_rate_est": 0.0002,
            },
        ]
    }


def test_valid_profile_passes(valid_profile):
    validate_device_profile(valid_profile)


def test_profile_without_cells_raises():
    with pytest.raises(ACRConfigurationError, match="Invalid device profile"):
        validate_device_profile({"not_cells": []})


@pytest.mark.parametrize("missing", REQUIRED_CELL_FIELDS)
def test_missing_required_cell_field_raises(valid_profile, missing):
    del valid_profile["cells"][0][missing]
    with pytest.raises(ACRConfigurationError, match=missing):
        validate_device_profile(valid_profile)


def test_wrong_type_raises(valid_profile):
    valid_profile["cells"][0]["cell_id"] = "zero"
    with pytest.raises(ACRConfigurationError):
        validate_device_profile(valid_profile)


def test_cells_not_array_raises(valid_profile):
    valid_profile["cells"] = {"cell_id": 0}
    with pytest.raises(ACRConfigurationError):
        validate_device_profile(valid_profile)


def test_missing_schema_file_raises(monkeypatch, tmp_path):
    import runtime.schema as schema_module

    monkeypatch.setattr(schema_module, "_SCHEMA_DIR", tmp_path)
    with pytest.raises(ACRConfigurationError, match="Schema file not found"):
        validate_device_profile({"cells": []})


def test_jsonschema_unavailable_raises(monkeypatch):
    monkeypatch.setitem(sys.modules, "jsonschema", None)
    with pytest.raises(ACRConfigurationError, match="jsonschema is required"):
        validate_device_profile({"cells": []})


def test_mock_data_generator_produces_valid_profile(tmp_path):
    from dashboard.mock_data import generate_mock_profile

    profile = generate_mock_profile(n_cells=16, seed=1)
    validate_device_profile(profile)

    path = tmp_path / "profile.json"
    path.write_text(json.dumps(profile))
    assert json.loads(path.read_text())["cells"][0]["n_pulses_used"] == 30
