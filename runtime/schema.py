"""
JSON schema validation for shared ACR data contracts.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from runtime.exceptions import ACRConfigurationError

_SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"


def _load_schema(name: str) -> dict[str, Any]:
    path = _SCHEMA_DIR / name
    if not path.is_file():
        raise ACRConfigurationError(f"Schema file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_device_profile(profile: dict[str, Any]) -> None:
    """
    Validate a device profile dict against schemas/device_profile.schema.json.

    Raises ACRConfigurationError on validation failure.
    """
    try:
        import jsonschema
    except ImportError as exc:
        raise ACRConfigurationError(
            "jsonschema is required for profile validation; "
            "install with: pip install acr-runtime[dev]"
        ) from exc

    schema = _load_schema("device_profile.schema.json")
    try:
        jsonschema.validate(instance=profile, schema=schema)
    except jsonschema.ValidationError as exc:
        raise ACRConfigurationError(f"Invalid device profile: {exc.message}") from exc
