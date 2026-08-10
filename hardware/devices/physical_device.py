"""
PhysicalAnalogDevice — wraps a hardware backend in the AnalogDevice interface.

Plug this into DeviceFactory and the entire ACR runtime stack works
with real hardware instead of emulation.

Usage:
    from hardware.devices.physical_device import PhysicalAnalogDevice
    from runtime.hal import DeviceFactory, DeviceType

    DeviceFactory.register(DeviceType.RRAM, PhysicalAnalogDevice)
    device = DeviceFactory.create(DeviceType.RRAM, rows=1, cols=1)
    g = device.read(0, 0)
    device.pulse(0, 0, "SET", 1.0)
"""

import time

import numpy as np

from runtime.hal import AnalogDevice, DeviceCharacteristics, DeviceType


class PhysicalAnalogDevice(AnalogDevice):
    def __init__(self, rows, cols, backend=None, seed=None):
        if backend is None:
            from hardware.backends.esp32_backend import ESP32Backend
            self.backend = ESP32Backend()
        else:
            self.backend = backend

        self.rows = rows
        self.cols = cols
        self._connected = False
        self._start_time = time.time()
        self._calibration = {}

    def _ensure_connected(self):
        if not self._connected:
            self.backend.connect()
            self._connected = True

    def read(self, row, col, add_noise=True):
        self._ensure_connected()
        g = self.backend.read_conductance(row, col)
        if add_noise:
            g += np.random.randn() * 0.001
        return float(np.clip(g, 0.0, 1.0))

    def write(self, row, col, target):
        self._ensure_connected()
        actual = self.backend.write_conductance(row, col, float(target))
        return float(np.clip(actual, 0.0, 1.0))

    def pulse(self, row, col, direction, strength=1.0):
        self._ensure_connected()
        delta = self.backend.apply_pulse(row, col, direction, float(strength))
        return float(delta)

    def step_time(self, dt):
        self._start_time = time.time()

    def get_characteristics(self):
        return DeviceCharacteristics(
            device_type=DeviceType.RRAM,
            speed_ns=1e6,
            energy_pJ=10.0,
            endurance=10**6,
            drift_exponent=0.05,
            noise_std=0.002,
            gamma_up=1.2,
            gamma_down=1.2,
            min_conductance=0.0,
            max_conductance=1.0,
        )
