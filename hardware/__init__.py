"""
Hardware Abstraction Layer package.

Physical device backends (ESP32) and device wrappers. Requires the optional
``hardware`` extra (``pyserial``) at runtime; tests mock the serial layer so
CI can exercise the wire protocol without hardware.
"""
