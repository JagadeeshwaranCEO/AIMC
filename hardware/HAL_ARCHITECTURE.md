# ACR Hardware Abstraction Layer Architecture

## Goal
Plug real physical analog devices into the existing ACR runtime stack without changing a single line of runtime code. The runtime already calls `AnalogDevice.read()`, `.write()`, `.pulse()`, `.step_time()` — we just swap the backend.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│              ACR Runtime Stack                      │
│  VCM → ISA → Scheduler → CompTick → ACRRuntime     │
│  (completely unchanged)                             │
├─────────────────────────────────────────────────────┤
│              Hardware Abstraction Layer             │
│  ┌─────────────────────────────────────────────┐    │
│  │         AnalogDevice (abstract)             │    │
│  │  read(row,col)  write(row,col,target)       │    │
│  │  pulse(row,col,dir,strength)  step_time(dt) │    │
│  └─────────────────────────────────────────────┘    │
│              ▲  implements                          │
│  ┌─────────────────────────────────────────────┐    │
│  │         PhysicalDeviceBackend               │    │
│  │  Calls hardware via I²C / SPI / UART        │    │
│  │  Translates runtime calls → physical ops    │    │
│  └─────────────────────────────────────────────┘    │
├─────────────────────────────────────────────────────┤
│              Physical Hardware Layer                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │ ESP32    │  │ ADS1115  │  │ MCP4725 / PWM    │   │
│  │ Controller │  │ 16-bit ADC│  │ Pulse Generator  │   │
│  │ (I²C master)│  │          │  │                  │   │
│  └──────────┴──┴──────────┴──┴──────────────────┘   │
│                 │         │         │                 │
│         ┌───────┴─────────┴─────────┴───────┐         │
│         │     Analog Device Under Test       │         │
│         │  (LDR+LED, Flash cell, RRAM, etc.) │         │
│         └─────────────────────────────────────┘         │
└─────────────────────────────────────────────────────┘
```

## Communication Protocol (ESP32 ↔ Python)

The PC (ACR runtime) talks to ESP32 over USB-Serial (UART) at 115200 baud.

### Command Format

```
CMD:<command>[,<arg1>,<arg2>,...]\n
```

### Commands

| Command | Args | Response | Description |
|---------|------|----------|-------------|
| `PING` | none | `+OK` | Health check |
| `WRITE` | row, col, target_val | `+OK <actual_val>` | Program cell |
| `READ` | row, col | `+OK <conductance>` | Read cell conductance |
| `PULSE` | row, col, direction(0=SET/1=RESET), strength | `+OK <delta>` | Apply pulse |
| `MUX` | row, col | `+OK` | Set analog mux to address cell |
| `STATUS` | none | `+OK <voltage>,<current>,<temp>` | Read system state |
| `CALIBRATE` | none | `+OK` | Run calibration routine |
| `CONFIGURE` | param, value | `+OK` | Set parameter (pulse_width, bias, etc.) |

### Response Format

```
+OK <data>\n    — success
-ERR <msg>\n    — failure
```

## Python Backend Implementation

### `hardware/physical_backend.py`

```python
class PhysicalDeviceBackend:
    """Communicates with ESP32 over USB-Serial."""
    
    def __init__(self, port="/dev/ttyUSB0", baud=115200):
        self.ser = serial.Serial(port, baud, timeout=1)
    
    def send_command(self, cmd): ...
    def read_conductance(self, row, col): ...
    def write_conductance(self, row, col, target): ...
    def apply_pulse(self, row, col, direction, strength): ...
```

### `hardware/backends/esp32.py`

ESP32-specific implementation with commands, timeouts, error handling.

### `hardware/devices/physical_device.py`

Wraps `PhysicalDeviceBackend` in `AnalogDevice` interface, registered via `DeviceFactory`.

```python
class PhysicalAnalogDevice(AnalogDevice):
    def __init__(self, rows, cols, backend):
        self.backend = backend
        self.rows = rows
        self.cols = cols
        self.calibration = {}
```

## ESP32 Firmware

### `hardware/firmware/acr_hal_firmware.ino`

Arduino/PlatformIO firmware for ESP32 that:
1. Listens on USB-Serial for commands
2. Controls I²C ADC (ADS1115) and DAC (MCP4725)
3. Drives row/col selection via GPIO (analog mux or transistor array)
4. Generates SET/RESET pulses with configurable width and amplitude
5. Reports measured conductance values back to PC

## Device Under Test Options (₹20,000 Budget)

### Tier 1: LDR + LED Opto-Isolator (~₹200)
A light-dependent resistor glued to an LED in a light-tight enclosure.
- LED intensity → LDR conductance (analog memory)
- Slow drift when LED turns off
- Demonstrates: programming, drift, read noise, non-linearity

### Tier 2: Floating-Gate MOSFET from Old Flash Drive (~₹500)
Desolder flash chip, access individual floating-gate cells.
- Real analog storage behavior
- Demonstrates: endurance, retention, disturb effects

### Tier 3: Electrochemical Cell (~₹100)
Copper electrodes in copper sulfate solution.
- Plating changes resistance (analog memory)
- Demonstrates: gradual programming, volatility

## Migration Path

1. Install `hardware/physical_backend.py` alongside existing emulator
2. Flash ESP32 with `acr_hal_firmware.ino`
3. Connect device under test
4. Swap `DeviceFactory` registration:
   ```python
   DeviceFactory.register(DeviceType.RRAM, PhysicalAnalogDevice)
   # instead of
   DeviceFactory.register(DeviceType.RRAM, RRAMDevice)
   ```
5. Run existing tests — they now hit real hardware
6. The compensation tick system now corrects real drift
