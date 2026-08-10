"""
Characterization script for a physical analog cell (e.g., LDR+LED opto-isolator).

Measures:
  - Conductance range (min/max)
  - Pulse response (gamma_up, gamma_down)
  - Drift characteristics
  - Read noise

Usage:
    python hardware/calibrate_cell.py
"""

import sys
import time

import numpy as np


def main():
    print("ACR Hardware Cell Calibration")
    print("=" * 60)
    print("Connecting to hardware backend...")
    sys.path.insert(0, ".")

    from hardware.backends.esp32_backend import ESP32Backend

    try:
        backend = ESP32Backend()
        backend.connect()
    except Exception as e:
        print(f"Connection failed: {e}")
        print("Running in simulation mode instead.\n")
        backend = None

    if backend:
        run_hardware_calibration(backend)
        backend.disconnect()
    else:
        run_simulated_calibration()


def run_hardware_calibration(backend):
    """Run calibration on real physical device."""
    print("\n[1/6] Measuring conductance range...")
    g_min, g_max = measure_range(backend)
    print(f"  Min conductance: {g_min:.6f}")
    print(f"  Max conductance: {g_max:.6f}")
    print(f"  Dynamic range: {g_max/g_min:.1f}x" if g_min > 0 else "  Infinite (off->on)")

    print("\n[2/6] Characterizing SET response (gamma_up)...")
    gammas_up = measure_gamma(backend, direction="SET", steps=10)
    gamma_up = np.mean(gammas_up)
    print(f"  Gamma_up = {gamma_up:.3f} ± {np.std(gammas_up):.3f}")

    print("\n[3/6] Characterizing RESET response (gamma_down)...")
    gammas_down = measure_gamma(backend, direction="RESET", steps=10)
    gamma_down = np.mean(gammas_down)
    print(f"  Gamma_down = {gamma_down:.3f} ± {np.std(gammas_down):.3f}")

    print("\n[4/6] Measuring read noise...")
    noise_std = measure_noise(backend, samples=50)
    print(f"  Read noise std = {noise_std:.6f}")

    print("\n[5/6] Measuring drift...")
    drift_exp = measure_drift(backend, duration_s=30)
    print(f"  Drift exponent = {drift_exp:.4f}")

    print("\n[6/6] Pulse gain estimate...")
    gain = measure_pulse_gain(backend)
    print(f"  Pulse gain = {gain:.6f} per pulse")

    print("\n" + "=" * 60)
    print("CALIBRATION COMPLETE")
    print("=" * 60)
    print(f"""
Cell Profile:
  gamma_up_est: {gamma_up:.4f}
  gamma_down_est: {gamma_down:.4f}
  pulse_gain_est: {gain:.6f}
  noise_std: {noise_std:.6f}
  drift_exponent: {drift_exp:.4f}
  min_conductance: {g_min:.6f}
  max_conductance: {g_max:.6f}
""")


def measure_range(backend, row=0, col=0, max_pulses=30):
    """Measure min and max conductance."""
    backend.write_conductance(row, col, 0.0)
    time.sleep(0.5)
    g_min = backend.read_conductance(row, col)
    for _ in range(max_pulses):
        backend.apply_pulse(row, col, "SET", 1.0)
        time.sleep(0.1)
    g_max = backend.read_conductance(row, col)
    return g_min, g_max


def measure_gamma(backend, direction="SET", steps=10, row=0, col=0):
    """Estimate gamma exponent for pulse response."""
    backend.configure("pulse_width", 5)
    gammas = []
    g = backend.read_conductance(row, col)
    for _ in range(steps):
        before = g
        backend.apply_pulse(row, col, direction, 1.0)
        time.sleep(0.2)
        after = backend.read_conductance(row, col)
        delta = abs(after - before)
        if delta > 1e-8:
            if direction == "SET":
                gamma = np.log(delta / 0.05) / np.log(1.0 - before)
            else:
                gamma = np.log(delta / 0.05) / np.log(before)
            gammas.append(gamma)
        g = after
    return gammas


def measure_noise(backend, samples=50, row=0, col=0):
    """Measure read noise standard deviation."""
    readings = []
    for _ in range(samples):
        g = backend.read_conductance(row, col)
        readings.append(g)
        time.sleep(0.01)
    return float(np.std(readings))


def measure_drift(backend, duration_s=30, row=0, col=0):
    """Measure conductance drift over time."""
    backend.configure("pulse_width", 1)
    backend.apply_pulse(row, col, "SET", 0.5)
    time.sleep(0.5)
    g0 = backend.read_conductance(row, col)
    readings = [(0.0, g0)]
    t0 = time.time()
    while time.time() - t0 < duration_s:
        dt = time.time() - t0
        g = backend.read_conductance(row, col)
        readings.append((dt, g))
        time.sleep(1)
    if len(readings) < 2:
        return 0.0
    ts = np.array([r[0] for r in readings])
    gs = np.array([r[1] for r in readings])
    if gs[-1] <= 0 or gs[0] <= 0:
        return 0.0
    log_gs = np.log(gs / gs[0])
    log_ts = np.log(np.clip(ts / ts[1] if ts[1] > 0 else 1.0, 1e-10, None))
    mask = np.isfinite(log_gs) & np.isfinite(log_ts)
    if mask.sum() < 2:
        return 0.0
    slope = np.polyfit(log_ts[mask], log_gs[mask], 1)[0]
    return float(-slope)


def measure_pulse_gain(backend, row=0, col=0):
    """Estimate conductance change per pulse."""
    g_before = backend.read_conductance(row, col)
    backend.apply_pulse(row, col, "SET", 0.5)
    time.sleep(0.2)
    g_after = backend.read_conductance(row, col)
    return float(abs(g_after - g_before))


def run_simulated_calibration():
    """Run calibration against emulated device (for testing)."""
    from runtime.hal import DeviceFactory, DeviceType
    device = DeviceFactory.create(DeviceType.RRAM, 1, 1)
    profile = {
        "gamma_up_est": float(np.mean(device.gamma_up)),
        "gamma_down_est": float(np.mean(device.gamma_down)),
        "pulse_gain_est": 0.05,
        "noise_std": float(np.mean(device.noise_std)),
        "drift_exponent": 0.01,
        "min_conductance": 0.0,
        "max_conductance": 1.0,
    }
    print("EMULATED DEVICE PROFILE:")
    for k, v in profile.items():
        print(f"  {k}: {v}")
    print("\n(Hardware calibration requires ESP32 connection)")
    print("Run this script with hardware connected for real calibration.")


if __name__ == "__main__":
    main()
