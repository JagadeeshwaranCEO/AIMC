# ACR Hardware — Master Shopping List

**Budget:** ₹18,100 — ₹1,900 buffer for GST/shipping  
**Purpose:** Professional-grade 4×2 analog OTA crossbar with closed-loop correction  
**Standard:** Nothing "hobby grade." Every component is industrial or pro-sumer.

---

## 1. Controller — The Brain

| Item | Qty | ₹ | Why |
|------|-----|----|-----|
| STM32F411 "Black Pill" (WeAct, genuine ST) | 2 | 1,100 | Cortex-M4 100MHz, 12-bit DAC+ADC, HW timers. Used in real products |
| ST-Link V2 programmer (genuine) | 1 | 350 | Required for STM32. Counterfeits fail mid-flash |
| CP2102 USB-UART module | 2 | 200 | Isolated serial. Redundant |
| Dupont wires M-F (40 pack, quality) | 2 | 200 | Programming headers. Cheap ones cause random failures |

**₹1,850**

---

## 2. Analog Array — The Compute Engine

| Item | Qty | ₹ | Why |
|------|-----|----|-----|
| **LM13700N dual OTA** (TI, genuine) | **3** | **900** | 6 OTAs = 3×2 crossbar. Voltage-programmable transconductance = real analog neuron. Used in neuromorphic research |
| **TL074CN quad JFET op-amp** (TI, genuine) | **2** | **200** | 1.5pA bias current, 13nV/√Hz noise. Signal conditioning that doesn't leak |
| **LM358N dual op-amp** (TI, genuine) | **4** | **120** | Transimpedance for column readout. Rail-to-rail |
| **CD4051BE 8ch analog mux** (TI, genuine) | **3** | **180** | Expand to 8×8 crossbar. 80Ω ON resistance |
| **REF192 2.5V precision reference** | **2** | **300** | 2ppm/°C drift. Entire measurement chain is only as good as its reference |
| DS18B20 temperature sensor (Dallas, TO-92) | 2 | 200 | Log ambient temp. Analog cells drift with heat — you must track this |

**₹1,900**

---

## 3. Converters — The Measurement Backbone

| Item | Qty | ₹ | Why |
|------|-----|----|-----|
| **ADS1115 16-bit ADC module** (I²C, diff input) | **2** | **800** | 8 channels total. Differential = common-mode noise rejection. Real precision starts at 16 bits |
| **MCP4725 12-bit DAC module** (I²C) | **2** | **800** | Independent row programming. 4096 levels |
| **MCP4822 12-bit dual DAC** (SPI, 4.5µs settling) | **2** | **600** | Fast pulse generation. SPI is faster than I²C for real-time control |

**₹2,200**

---

## 4. Power — The Foundation (Non-Negotiable)

| Item | Qty | ₹ | Why |
|------|-----|----|-----|
| **Mean Well RD-35A ±15V dual supply** (EN55022 certified) | **1** | **800** | Industrial SMPS, not a phone charger. Clean ±15V @ 1A. EMI certified |
| **LM317 + LM337 adjustable regulators** (TI, genuine) | **2+2** | **200** | Post-regulate to ±10V or ±5V. Adjustable = tune for minimum noise |
| 1000µF Panasonic FM caps (low ESR) | 4 | 200 | Power supply filtering. Low ESR = low noise |
| 100nF WIMA film caps (decoupling) | 20 | 300 | Every IC gets one. No exceptions |
| Ferrite beads (Fair-Rite, 100MHz @ 100Ω) | 10 | 100 | Power line noise suppression |
| 5A fuse holder + 1A slow-blow fuse | 2 | 100 | Protection |

**₹1,700**

---

## 5. PCB & Connectors — The Structure

| Item | Qty | ₹ | Why |
|------|-----|----|-----|
| **JLCPCB 2-layer PCB, 10×10cm, ENIG, 5pcs** | **1 order** | **1,200** | Professionally fabricated. Solder mask + silkscreen + ENIG gold. Not perfboard |
| **BNC bulkhead connectors** (female, 50Ω) | **4** | **200** | Industry standard for analog IO. Not jumper wires |
| **SMA PCB edge connectors** | **4** | **200** | High-frequency pulse monitoring |
| **Molex KK crimp headers** (2-pin, locking) | **10** | **200** | Power connections that won't vibrate loose |
| **8-pin terminal blocks** (5mm, screw type) | **4** | **200** | External sensor connections |
| **20-pin IDC box header + rainbow cable** | **2+1m** | **200** | Organized signal routing |
| M3 brass standoffs + screws (10 sets) | 2 packs | 150 | Mount PCB. No shorts, no movement |
| RG174 coax cable (1m, shielded) | 1 | 100 | Analog signal wiring. No crosstalk |

**₹2,450**

---

## 6. Enclosure — The Professional Package

| Item | Qty | ₹ | Why |
|------|-----|----|-----|
| **Hammond 1590BB die-cast aluminum box** | **1** | **600** | Industry standard. RF shielding + heatsinking. Used in pro audio |
| Copper tape (conductive adhesive) | 1 roll | 200 | Lining = extra EMI shielding |
| Silicone rubber feet (self-adhesive) | 8 | 50 | Vibration isolation. Analog is microphonic |
| PG7 cable gland (for power entry) | 2 | 60 | Professional cable entry |
| Panel-mount fuse holder + switch + LED | 1 | 80 | Power entry in one unit |

**₹990**

---

## 7. Tools (If You Don't Own) — ₹7,700

| Item | ₹ | Why |
|------|----|-----|
| DSO138 digital oscilloscope kit | 2,500 | See the pulses. Signal integrity is critical |
| 10× scope probe | 500 | Compensation adjustment |
| Mastech MS8229 auto-ranging multimeter | 1,800 | CAT II rated. Won't explode. Measures temp/freq/cap |
| Soldering station (936 clone, temperature-controlled) | 900 | Not a 30W stick iron. Real temperature control |
| Kester 63/37 eutectic solder (100g) | 500 | Solidifies instantly. No cold joints |
| ESD mat (60×40cm) + wrist strap | 700 | All ICs are CMOS = static sensitive. Not optional |
| Wire stripper + flush cutters | 400 | Clean strips. Flush cuts |
| Third-hand tool + magnifying headset | 400 | SMD soldering requires both |

**₹7,700**

---

## Budget

| Section | ₹ |
|---------|----|
| 1. Controller | 1,850 |
| 2. Analog Array | 1,900 |
| 3. Converters | 2,200 |
| 4. Power Supply | 1,700 |
| 5. PCB + Connectors | 2,450 |
| 6. Enclosure | 990 |
| 7. Tools (if needed) | 7,700 |
| **Total** | **₹18,100** |
| **Buffer** | **₹1,900** |

If you already own a multimeter and soldering iron, subtract ₹2,700 → **₹15,400 total** → spend the extra on a 4th LM13700 chip (₹300) + 3rd ADS1115 (₹400) + better enclosure + more BNC connectors.

---

## Build Sequence (10 Weeks)

| Week | Phase | Milestone |
|------|-------|-----------|
| 1 | Order | All parts from Robu.in + Amazon.in + JLCPCB |
| 2 | Power | ±15V supply assembled. <5mV ripple verified on scope |
| 3 | MCU | STM32 blinks → serial → `PING` response on Python |
| 4 | ADC/DAC | I²C bus verified. DAC → ADC loopback. Measure accuracy |
| 5 | OTA cell | One OTA programmed. I-V curve plotted. Gamma measured |
| 6 | Crossbar | 3×2 array. All 6 cells addressable. VMM test against known input |
| 7 | PCB | Order from JLCPCB. Solder. No flying wires |
| 8 | Enclosure | Mount in Hammond box. BNC on front panel. Power switch |
| 9 | Calibration | `calibrate_cell.py` on every cell. Gamma, drift, noise logged |
| 10 | Runtime | `PhysicalAnalogDevice` connected. `test_acr_runtime.py` passes 42/42 |

---

## Order Links (India 2026)

| Item | Where | Link |
|------|-------|------|
| STM32F411 Black Pill | Robu.in | https://robu.in/product/weact-stm32f411ceu6-black-pill-development-board/ |
| ST-Link V2 | Robu.in | https://robu.in/product/st-link-v2-mini-stm8-stm32-simulator-downloader-programmer/ |
| LM13700N | Robu.in | https://robu.in/product/lm13700-dual-operational-transconductance-amplifier-ic/ |
| TL074CN | Robu.in | https://robu.in/product/tl074cn-quad-low-noise-jfet-input-operational-amplifier-ic/ |
| ADS1115 module | Robu.in | https://robu.in/product/ads1115-16-bit-analog-to-digital-converter-module/ |
| MCP4725 module | Robu.in | https://robu.in/product/mcp4725-12-bit-dac-module-i2c-interface/ |
| Mean Well RD-35A | Robu.in | https://robu.in/product/mean-well-rd-35a-35w-15v-1a-dual-output-smps/ |
| DS18B20 temp sensor | Robu.in | https://robu.in/product/ds18b20-temperature-sensor-1m-waterproof/ |
| REF192 precision ref | ElectronicsComp | https://www.electronicscomp.com/ref192gp-precision-voltage-reference-2.5v |
| Kester 63/37 solder | Amazon.in | Search "Kester 63/37 solder 100g" |
| Mastech MS8229 | Amazon.in | Search "Mastech MS8229 multimeter" |
| JLCPCB PCB | jlcpcb.com | Upload Gerbers from `hardware/pcb/` |
| Hammond 1590BB | Amazon.in | Search "Hammond 1590BB die-cast enclosure" |
| DSO138 scope | Amazon.in | Search "DSO138 digital oscilloscope kit" |

---

## When Someone Sees This Setup

They will see:
- **Hammond die-cast aluminum box** with BNC connectors and power switch
- **Shielded coax cable** between sections (not jumper wires)
- **Mean Well industrial power supply** (not a phone charger)
- **Oscilloscope** displaying real-time analog waveforms
- **JLCPCB with solder mask + silkscreen**, not perfboard
- **ESD mat** with temperature-controlled soldering station
- **ST-Link programmer** connected to a real STM32 board

And when you run `python tests/test_acr_runtime.py` and it prints:
```
Total: 42  Passed: 42  Failed: 0
```
— every one of those 42 tests is running against **real analog physics**, not a numpy simulation.

That's what commands respect.
