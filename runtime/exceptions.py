"""
Structured exception hierarchy for ACR Runtime.

All public APIs should raise subclasses of ACRError so callers can handle
failures programmatically without parsing error strings.
"""


class ACRError(RuntimeError):
    """
    Base exception for all ACR runtime errors.

    Inherits from RuntimeError so callers that historically caught
    RuntimeError continue to work unchanged.
    """


class ACRConnectionError(ACRError):
    """Hardware is not connected or the connection failed."""


class ACRConfigurationError(ACRError):
    """Invalid configuration, device type, or runtime settings."""


class ACRCalibrationError(ACRError):
    """Calibration failed or was required but has not been performed."""


class ACRTileError(ACRError):
    """Tile allocation, deallocation, or lookup failed."""


class ACRDeviceError(ACRError):
    """Unsupported or misconfigured analog device."""


class ACRInstructionError(ACRError):
    """Invalid or unknown ISA instruction."""
