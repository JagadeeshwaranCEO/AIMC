"""
Structured exception contract tests.

Every public API must raise subclasses of ``ACRError`` so callers can handle
failures programmatically without parsing error strings (CHANGELOG 1.1.0).
"""

import pytest

from runtime.acr_runtime import ACRRuntime
from runtime.device_manager import DeviceManager
from runtime.exceptions import (
    ACRCalibrationError,
    ACRConfigurationError,
    ACRConnectionError,
    ACRDeviceError,
    ACRError,
    ACRInstructionError,
    ACRTileError,
)

ALL_EXCEPTIONS = [
    ACRError,
    ACRCalibrationError,
    ACRConfigurationError,
    ACRConnectionError,
    ACRDeviceError,
    ACRInstructionError,
    ACRTileError,
]


@pytest.mark.parametrize("exc_cls", ALL_EXCEPTIONS)
def test_exception_hierarchy(exc_cls):
    assert issubclass(exc_cls, ACRError)
    assert issubclass(ACRError, Exception)


@pytest.mark.parametrize("exc_cls", ALL_EXCEPTIONS)
def test_exceptions_carry_message(exc_cls):
    err = exc_cls("boom")
    assert str(err) == "boom"
    assert isinstance(err, ACRError)


def test_catch_base_error_catches_all():
    with pytest.raises(ACRError):
        raise ACRDeviceError("unsupported device")


def test_connect_unknown_device_raises_device_error():
    runtime = ACRRuntime()
    with pytest.raises(ACRDeviceError, match="Unknown device_type"):
        runtime.connect(rows=4, cols=4, device_type="bogus")


def test_connect_unsupported_configure_raises_configuration_error():
    runtime = ACRRuntime()
    with pytest.raises(ACRConfigurationError, match="does not support runtime configuration"):
        runtime.connect(rows=4, cols=4, device_type="pcm", config={"mode": "fast"})


@pytest.mark.parametrize(
    "operation",
    [
        lambda r: r.read(),
        lambda r: r.calibrate(),
        lambda r: r.program(__import__("numpy").ones((4, 4))),
        lambda r: r.forward_vmm(__import__("numpy").ones(4)),
        lambda r: r.predict_drift(3600.0),
    ],
    ids=["read", "calibrate", "program", "forward_vmm", "predict_drift"],
)
def test_unconnected_runtime_raises_connection_error(operation):
    runtime = ACRRuntime()
    with pytest.raises(ACRConnectionError, match="Not connected"):
        operation(runtime)


def test_device_manager_tile_errors():
    manager = DeviceManager(total_tiles=2)
    allocated = manager.allocate_tiles(2)
    assert len(allocated) == 2

    with pytest.raises(ACRTileError, match="Out of hardware crossbar tiles"):
        manager.allocate_tile()

    with pytest.raises(ACRTileError, match="Invalid tile_id"):
        manager.free_tile(99)

    with pytest.raises(ACRTileError, match="Invalid tile_id"):
        manager.get_tile(99)

    manager.free_tile(allocated[0])
    with pytest.raises(ACRTileError, match="not currently allocated"):
        manager.free_tile(allocated[0])

    with pytest.raises(ACRTileError, match=r"only \d+ available"):
        manager.allocate_tiles(5)


def test_connected_runtime_does_not_raise():
    runtime = ACRRuntime()
    runtime.connect(rows=4, cols=4, device_type="emulator")
    assert runtime.read().shape == (4, 4)
