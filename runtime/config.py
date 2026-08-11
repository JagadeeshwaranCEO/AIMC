"""
Central configuration for ACR Runtime.

Load order: explicit constructor args > config file > environment variables > defaults.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

from runtime.exceptions import ACRConfigurationError


def _parse_env_value(name: str, raw: str, converter: Callable[[str], Any]) -> Any:
    """Parse a single env var, raising ACRConfigurationError on malformed input."""
    try:
        return converter(raw)
    except (TypeError, ValueError) as exc:
        raise ACRConfigurationError(
            f"Invalid value for ACR_{name}: {raw!r}"
        ) from exc


@dataclass
class ACRConfig:
    """Runtime-wide settings shared across modules."""

    seed: int = 42
    log_level: str = "WARNING"
    default_device_type: str = "emulator"
    default_rows: int = 8
    default_cols: int = 8
    characterization_pulses: int = 30
    drift_probe_dt: float = 150.0
    enable_telemetry: bool = True
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_env(cls, environ: Optional[Mapping[str, str]] = None) -> ACRConfig:
        env = environ or os.environ
        return cls(
            seed=_parse_env_value("SEED", env.get("ACR_SEED", "42"), int),
            log_level=env.get("ACR_LOG_LEVEL", "WARNING"),
            default_device_type=env.get("ACR_DEVICE_TYPE", "emulator"),
            default_rows=_parse_env_value("ROWS", env.get("ACR_ROWS", "8"), int),
            default_cols=_parse_env_value("COLS", env.get("ACR_COLS", "8"), int),
            characterization_pulses=_parse_env_value(
                "CHARACTERIZATION_PULSES", env.get("ACR_CHARACTERIZATION_PULSES", "30"), int
            ),
            drift_probe_dt=_parse_env_value(
                "DRIFT_PROBE_DT", env.get("ACR_DRIFT_PROBE_DT", "150.0"), float
            ),
            enable_telemetry=env.get("ACR_ENABLE_TELEMETRY", "true").lower()
            in ("1", "true", "yes"),
        )

    @classmethod
    def from_file(cls, path: str | Path) -> ACRConfig:
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ACRConfigurationError(
                f"Invalid JSON in config file {path}: {exc.msg}"
            ) from exc
        if not isinstance(data, dict):
            raise ACRConfigurationError(
                f"Config file {path} must contain a JSON object, got {type(data).__name__}"
            )
        known = {f.name for f in cls.__dataclass_fields__.values()}
        kwargs = {k: v for k, v in data.items() if k in known and k != "extra"}
        extra = data.get("extra", {})
        for k, v in data.items():
            if k not in known:
                extra[k] = v
        return cls(**kwargs, extra=extra)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def merge(self, overrides: Optional[Mapping[str, Any]] = None) -> ACRConfig:
        if not overrides:
            return self
        data = self.to_dict()
        extra = data.pop("extra", {}).copy()
        for key, value in overrides.items():
            if key in data:
                data[key] = value
            else:
                extra[key] = value
        return ACRConfig(**data, extra=extra)
