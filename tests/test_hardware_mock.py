"""
Hardware-layer tests with a fully mocked serial port.

CI's test-core job installs only the ``dev`` extra (no pyserial), so a fake
``serial`` module is injected into ``sys.modules`` before the ESP32 backend is
imported. These tests validate the wire protocol framing, error handling, and
the PhysicalAnalogDevice wrapper — no physical hardware required.
"""

import sys

import pytest

from runtime.hal import DeviceType

# --- Fake serial port -------------------------------------------------------


class FakeSerial:
    """Scripted serial port: maps command prefixes to canned responses."""

    def __init__(self, port, baud, timeout=None):
        self.port = port
        self.baud = baud
        self.timeout = timeout
        self.sent = []
        self.closed = False

    def write(self, data):
        self.sent.append(data.decode().strip())

    def readline(self):
        command = self.sent[-1]
        if command == "PING":
            return b"+OK\n"
        if command.startswith("READ"):
            return b"+OK 0.5123\n"
        if command.startswith("WRITE"):
            if "9,9" in command:
                return b"-ERR invalid cell\n"
            return b"+OK 0.4871\n"
        if command.startswith("PULSE"):
            return b"+OK 0.0012\n"
        if command.startswith("MUX"):
            return b"+OK\n"
        if command.startswith("STATUS"):
            return b"+OK 3.3,25.5\n"
        if command.startswith("CONFIGURE"):
            return b"+OK\n"
        if command == "CALIBRATE":
            return b"+OK\n"
        return b"??? garbage\n"

    def close(self):
        self.closed = True


@pytest.fixture
def serial_module(monkeypatch):
    """Inject a fake `serial` module so pyserial is not required.

    The backend module binds ``serial`` at import time, so we patch BOTH
    ``sys.modules`` (for the initial import) and the module attribute
    (for already-imported modules).
    """
    import types

    fake = types.SimpleNamespace(Serial=FakeSerial)
    monkeypatch.setitem(sys.modules, "serial", fake)

    import hardware.backends.esp32_backend as backend_module

    monkeypatch.setattr(backend_module, "serial", fake)


@pytest.fixture
def backend(serial_module, monkeypatch):
    from hardware.backends.esp32_backend import ESP32Backend

    monkeypatch.setattr("hardware.backends.esp32_backend.time.sleep", lambda s: None)
    return ESP32Backend(port="COM9", baud=115200)


def test_connect_ping_handshake(backend):
    assert backend.connect() is backend
    assert backend.ser.port == "COM9"
    assert backend.ser.sent[0] == "PING"


def test_connect_raises_on_bad_handshake(serial_module, monkeypatch):
    import types

    import hardware.backends.esp32_backend as backend_module
    from hardware.backends.esp32_backend import ESP32Backend

    class BadHandshake(FakeSerial):
        def readline(self):
            return b"+OK nope\n"

    monkeypatch.setattr(backend_module, "serial", types.SimpleNamespace(Serial=BadHandshake))
    monkeypatch.setattr(backend_module.time, "sleep", lambda s: None)
    with pytest.raises(ConnectionError, match="ESP32 not responding"):
        ESP32Backend().connect()


def test_read_conductance_parses_response(backend):
    backend.connect()
    assert backend.read_conductance(0, 1) == pytest.approx(0.5123)
    assert backend.ser.sent[-1] == "READ 0,1"


def test_write_conductance(backend):
    backend.connect()
    assert backend.write_conductance(2, 3, 0.5) == pytest.approx(0.4871)
    assert backend.ser.sent[-1] == "WRITE 2,3,0.5"


def test_pulse_direction_coding(backend):
    backend.connect()
    backend.apply_pulse(0, 0, "SET", 1.0)
    assert backend.ser.sent[-1] == "PULSE 0,0,0,1.0"
    backend.apply_pulse(0, 0, "reset", 0.5)
    assert backend.ser.sent[-1] == "PULSE 0,0,1,0.5"


def test_status_parses_csv(backend):
    backend.connect()
    status = backend.get_status()
    assert status == {"voltage": 3.3, "temp": 25.5}


def test_configure_and_calibrate(backend):
    backend.connect()
    backend.configure("gain", 0.9)
    assert backend.ser.sent[-1] == "CONFIGURE gain 0.9"
    assert backend.calibrate() is True


def test_error_response_raises_runtime_error(backend):
    backend.connect()
    with pytest.raises(RuntimeError, match="invalid cell"):
        backend.write_conductance(9, 9, 0.5)
    assert backend.ser.sent[-1] == "WRITE 9,9,0.5"


def test_unexpected_response_raises(backend):
    backend.connect()
    with pytest.raises(RuntimeError, match="Unexpected response"):
        backend._send("NOOP")
    assert backend.ser.sent[-1] == "NOOP"


def test_not_connected_raises(backend):
    with pytest.raises(RuntimeError, match="Not connected"):
        backend.read_conductance(0, 0)


def test_context_manager_connects_and_disconnects(serial_module, monkeypatch):
    from hardware.backends.esp32_backend import ESP32Backend

    monkeypatch.setattr("hardware.backends.esp32_backend.time.sleep", lambda s: None)
    with ESP32Backend(port="COM9") as backend:
        assert backend.ser is not None
        assert backend.ser.sent[0] == "PING"
    assert backend.ser.closed is True


def test_disconnect_closes_port(backend):
    backend.connect()
    backend.disconnect()
    assert backend.ser.closed is True


# --- PhysicalAnalogDevice ----------------------------------------------------


class FakeBackend:
    def __init__(self):
        self.connect_calls = 0
        self.grid = {}

    def connect(self):
        self.connect_calls += 1

    def read_conductance(self, row, col):
        return self.grid.get((row, col), 0.5)

    def write_conductance(self, row, col, target):
        self.grid[(row, col)] = float(target)
        return float(target)

    def apply_pulse(self, row, col, direction, strength):
        delta = 0.01 * strength if direction == "SET" else -0.01 * strength
        self.grid[(row, col)] = self.grid.get((row, col), 0.5) + delta
        return delta


@pytest.fixture
def physical(monkeypatch):
    from hardware.devices.physical_device import PhysicalAnalogDevice

    monkeypatch.setattr("hardware.devices.physical_device.time.time", lambda: 1234.0)
    return PhysicalAnalogDevice(rows=2, cols=2, backend=FakeBackend())


def test_physical_read_lazily_connects(physical):
    g = physical.read(0, 0, add_noise=False)
    assert g == pytest.approx(0.5)
    assert physical.backend.connect_calls == 1


def test_physical_connects_only_once(physical):
    physical.read(0, 0)
    physical.read(0, 0)
    physical.write(0, 0, 0.7)
    assert physical.backend.connect_calls == 1


def test_physical_write_delegates_and_clips(physical):
    physical.write(0, 0, 0.7)
    assert physical.read(0, 0, add_noise=False) == pytest.approx(0.7)


def test_physical_pulse_updates_state(physical):
    before = physical.read(0, 0, add_noise=False)
    physical.pulse(0, 0, "SET", 1.0)
    after = physical.read(0, 0, add_noise=False)
    assert after > before


def test_physical_step_time_resets_clock(physical):
    physical.step_time(5.0)
    assert physical._start_time == 1234.0


def test_physical_characteristics(physical):
    chars = physical.get_characteristics()
    assert chars.device_type == DeviceType.RRAM
    assert chars.drift_exponent == 0.05
    assert chars.max_conductance == 1.0
    assert chars.endurance == 10**6
