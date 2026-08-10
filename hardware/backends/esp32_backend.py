"""
ESP32 Physical Backend — communicates with ACR HAL firmware over USB-Serial.

Usage:
    backend = ESP32Backend(port="/dev/ttyUSB0")
    backend.connect()
    g = backend.read_conductance(row=0, col=0)
    delta = backend.apply_pulse(row=0, col=0, direction="SET", strength=1.0)
"""

import time

import serial


class ESP32Backend:
    def __init__(self, port="/dev/ttyUSB0", baud=115200, timeout=2):
        self.port = port
        self.baud = baud
        self.timeout = timeout
        self.ser = None

    def connect(self):
        self.ser = serial.Serial(self.port, self.baud, timeout=self.timeout)
        time.sleep(2)
        resp = self._send("PING")
        if resp != "OK":
            raise ConnectionError(f"ESP32 not responding: {resp}")
        return self

    def disconnect(self):
        if self.ser:
            self.ser.close()

    def read_conductance(self, row=0, col=0):
        resp = self._send(f"READ {row},{col}")
        return float(resp)

    def write_conductance(self, row, col, target):
        resp = self._send(f"WRITE {row},{col},{target}")
        return float(resp)

    def apply_pulse(self, row, col, direction, strength=1.0):
        dir_val = 0 if direction.upper() == "SET" else 1
        resp = self._send(f"PULSE {row},{col},{dir_val},{strength}")
        return float(resp)

    def set_mux(self, row, col):
        self._send(f"MUX {row},{col}")

    def get_status(self):
        resp = self._send("STATUS")
        parts = resp.split(",")
        return {"voltage": float(parts[0]), "temp": float(parts[1])}

    def configure(self, param, value):
        self._send(f"CONFIGURE {param} {value}")

    def calibrate(self):
        resp = self._send("CALIBRATE")
        return resp == "OK"

    def _send(self, command):
        if not self.ser:
            raise RuntimeError("Not connected. Call connect() first.")
        self.ser.write((command + "\n").encode())
        response = self.ser.readline().decode().strip()
        if response.startswith("+OK "):
            return response[4:]
        elif response == "+OK":
            return "OK"
        elif response.startswith("-ERR "):
            raise RuntimeError(response[5:])
        else:
            raise RuntimeError(f"Unexpected response: {response}")

    def __enter__(self):
        return self.connect()

    def __exit__(self, *args):
        self.disconnect()
