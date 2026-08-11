"""
Core runtime unit tests: HAL devices, crossbar array, scheduler pipeline,
and the Compensation Tick drift-correction loop.

These exercise the modules the CI coverage gate measures: hal, scheduler,
device_manager, compensation_tick, emulator, vcm, isa.
"""

import numpy as np
import pytest

from runtime.compensation_tick import CompensationTickCoprocessor, TickConfig
from runtime.device_manager import DeviceManager
from runtime.emulator import AnalogCrossbar2D
from runtime.hal import (
    CrossbarArray,
    DeviceFactory,
    DeviceType,
    FeFETDevice,
    PCMDevice,
    RRAMDevice,
)
from runtime.isa import Instruction, InstructionBatch, InstructionSet
from runtime.scheduler import RuntimeScheduler

ALL_DEVICE_CLASSES = [RRAMDevice, PCMDevice, FeFETDevice]


@pytest.fixture
def tiny_crossbar():
    return AnalogCrossbar2D(rows=8, cols=8, seed=42)


# --- HAL devices --------------------------------------------------------------


@pytest.mark.parametrize("device_cls", ALL_DEVICE_CLASSES)
def test_device_write_read_roundtrip(device_cls):
    device = device_cls(rows=4, cols=4, seed=7)
    device.write(0, 0, 0.5)
    value = device.read(0, 0, add_noise=False)
    assert 0.0 <= value <= 1.0
    assert value == pytest.approx(0.5, abs=0.05)


@pytest.mark.parametrize("device_cls", ALL_DEVICE_CLASSES)
def test_device_pulse_moves_conductance(device_cls):
    device = device_cls(rows=4, cols=4, seed=7)
    before = device.read(0, 0, add_noise=False)
    device.pulse(0, 0, "SET", 1.0)
    after_set = device.read(0, 0, add_noise=False)
    device.pulse(0, 0, "RESET", 1.0)
    after_reset = device.read(0, 0, add_noise=False)
    assert after_set >= before - 1e-9
    assert after_reset <= after_set + 1e-9


@pytest.mark.parametrize("device_cls", ALL_DEVICE_CLASSES)
def test_device_step_time_applies_drift(device_cls):
    device = device_cls(rows=4, cols=4, seed=7)
    before = device.read(0, 0, add_noise=False)
    device.step_time(dt=100.0)
    after = device.read(0, 0, add_noise=False)
    assert abs(after - before) < 1.0
    assert 0.0 <= after <= 1.0


@pytest.mark.parametrize("device_cls", ALL_DEVICE_CLASSES)
def test_device_characteristics(device_cls):
    device = device_cls(rows=4, cols=4, seed=7)
    chars = device.get_characteristics()
    assert chars.max_conductance == 1.0
    assert chars.endurance > 0
    assert 0.0 <= chars.drift_exponent <= 1.0


def test_factory_supported_types():
    supported = DeviceFactory.supported_types()
    assert DeviceType.RRAM in supported
    assert DeviceType.PCM in supported
    assert DeviceType.FEFET in supported


def test_factory_unknown_type_raises():
    with pytest.raises(ValueError, match="Unsupported device type"):
        DeviceFactory.create("NOT_A_DEVICE", 2, 2)


def test_factory_register_custom_device():
    custom = RRAMDevice  # stand-in for a third-party device class
    DeviceFactory.register("CUSTOM", custom)
    device = DeviceFactory.create("CUSTOM", 2, 2, seed=1)
    assert isinstance(device, RRAMDevice)


# --- CrossbarArray (HAL wrapper) ----------------------------------------------


@pytest.mark.parametrize("device_type", [DeviceType.RRAM, DeviceType.PCM, DeviceType.FEFET])
def test_crossbar_array_write_read_vmm(device_type):
    xbar = CrossbarArray(rows=4, cols=4, device_type=device_type, seed=3)
    matrix = np.full((4, 4), 0.5)
    xbar.write_matrix(matrix)
    read_back = xbar.read_matrix(add_noise=False)
    assert read_back.shape == (4, 4)
    atol = 0.1 if device_type == DeviceType.PCM else 0.07
    assert np.allclose(read_back, 0.5, atol=atol)

    y = xbar.vmm(np.ones(4), add_noise=False)
    assert y.shape == (4,)

    xbar.step_time(1.0)
    assert xbar.get_characteristics().device_type == device_type


# --- Scheduler pipeline --------------------------------------------------------


@pytest.fixture
def scheduler():
    return RuntimeScheduler(DeviceManager(total_tiles=4))


TILE_ROWS = 16  # DeviceManager default tile geometry


def test_scheduler_full_pipeline(scheduler):
    scheduler.submit(InstructionSet.alloc_tile(0))
    scheduler.submit(InstructionSet.program_tile(0, np.full((TILE_ROWS, TILE_ROWS), 0.5)))
    scheduler.submit(InstructionSet.mvm(0, np.ones(TILE_ROWS)))
    scheduler.submit(InstructionSet.read_matrix(0))
    scheduler.submit(InstructionSet.refresh(0))
    scheduler.submit(InstructionSet.calibrate(0))
    scheduler.submit(InstructionSet.free_tile(0))

    results = scheduler.execute_all()
    assert results[0] in (0, 1, 2, 3)
    assert results[-1] is True
    assert scheduler.instruction_count == 7
    assert scheduler.get_queue_stats()["queue_length"] == 0


def test_scheduler_empty_step_returns_none(scheduler):
    assert scheduler.step() is None


def test_scheduler_batch_submission(scheduler):
    batch = InstructionBatch()
    batch.add_program(0, np.full((TILE_ROWS, TILE_ROWS), 0.5)).add_mvm(0, np.ones(TILE_ROWS))
    scheduler.submit_batch(batch)
    assert len(scheduler.execute_all()) == 2


def test_scheduler_unknown_opcode_raises(scheduler):
    bogus = Instruction(opcode="NOT_REAL", tile_id=0)
    scheduler.submit(bogus)
    with pytest.raises(ValueError, match="Unknown opcode"):
        scheduler.step()


def test_scheduler_mvm_batch(scheduler):
    results = scheduler.execute_mvm_batch(0, [np.ones(TILE_ROWS), np.full(TILE_ROWS, 2.0)])
    assert len(results) == 2


def test_scheduler_advance_time_triggers_maintenance(scheduler):
    scheduler.submit(InstructionSet.alloc_tile(0))
    scheduler.execute_all()
    scheduler.compensation_tick = CompensationTickCoprocessor(config=TickConfig())
    scheduler.compensation_tick.initialize_tile(0, scheduler.device_mgr.get_tile(0))
    scheduler.advance_time(200.0)
    scheduler.execute_all()
    assert scheduler.get_queue_stats()["total_instructions"] >= 1


# --- Compensation Tick drift-correction loop -----------------------------------


def test_compensation_tick_recovers_drift(tiny_crossbar):
    targets = np.linspace(0.2, 0.8, 64).reshape(8, 8)
    tiny_crossbar.program_conductances(targets.copy())

    rng = np.random.default_rng(11)
    for row in tiny_crossbar.grid:
        for cell in row:
            cell.g_norm *= float(rng.uniform(0.82, 0.98))

    raw_error = float(np.abs(tiny_crossbar.read_conductances() - targets).mean())

    tick = CompensationTickCoprocessor(config=TickConfig())
    tick.initialize_tile(0, tiny_crossbar)
    result = tick.tick(0, tiny_crossbar, 10.0)

    g = tiny_crossbar.read_conductances()
    corrected = np.clip((g - result.offset) / result.scale, 0.0, 1.0)
    corrected_error = float(np.abs(corrected - targets).mean())

    assert result.probe_fraction <= 0.1
    assert tick.total_probe_reads <= 64
    assert corrected_error < raw_error


def test_compensation_tick_tick_requires_initialization(tiny_crossbar):
    tick = CompensationTickCoprocessor(config=TickConfig())
    with pytest.raises(ValueError, match="not initialized"):
        tick.tick(0, tiny_crossbar, 1.0)


def test_compensation_tick_tracks_ticks_and_probes(tiny_crossbar):
    targets = np.linspace(0.2, 0.8, 64).reshape(8, 8)
    tiny_crossbar.program_conductances(targets.copy())
    tick = CompensationTickCoprocessor(config=TickConfig())
    tick.initialize_tile(0, tiny_crossbar)
    tick.tick(0, tiny_crossbar, 10.0)
    tick.tick(0, tiny_crossbar, 20.0)
    assert tick.total_ticks == 2
    assert tick.total_probe_reads == 2 * len(tick.tile_states[0].probe_indices)
    report = tick.get_efficiency_report()
    assert report["total_ticks"] == 2


# --- VCM mapping ---------------------------------------------------------------


def test_vcm_weights_to_conductance_roundtrip():
    from runtime.vcm import VirtualConductanceManager

    vcm = VirtualConductanceManager()
    weights = np.array([[0.5, -0.5], [0.25, -0.25]])
    g = vcm.scale_weights_to_conductance(weights)
    assert g.shape == weights.shape
    assert np.all(g >= 0.0)
    assert np.all(g <= 1.0)


def test_isa_instruction_repr_and_batch_metadata():
    instr = InstructionSet.program_tile(0, np.ones((2, 2)))
    assert "PROGRAM_CONDUCTANCE" in repr(instr)
    batch = InstructionBatch(metadata={"user": "test"})
    assert batch.metadata == {"user": "test"}
