"""
ACR Runtime — Analog Compute Runtime.

A hardware-agnostic runtime that provides deterministic software semantics
over nondeterministic analog memory hardware (RRAM, PCM, FeFET).
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("acr-runtime")
except PackageNotFoundError:  # editable/source checkout without install
    __version__ = "1.1.0"

from runtime.acr_runtime import ACRRuntime
from runtime.adaptive_calibration import AdaptiveCalibrationEngine
from runtime.analog_virtual_memory import AnalogVirtualMemory
from runtime.calibration import fit_cell_profile, fit_power_law
from runtime.closed_loop import closed_loop_program
from runtime.compensation_tick import CompensationTickCoprocessor, TickConfig
from runtime.device_manager import DeviceManager
from runtime.emulator import AnalogCell, AnalogCrossbar, AnalogCrossbar2D
from runtime.fault_injection import FaultDetector, FaultInjector, FaultTolerantCrossbar
from runtime.hal import AnalogDevice, DeviceFactory, FeFETDevice, PCMDevice, RRAMDevice
from runtime.hal import DeviceType as HALDeviceType
from runtime.isa import Instruction, InstructionBatch, InstructionSet, OpCode
from runtime.kalman_filter import KalmanDriftTracker, MultiTileKalmanManager
from runtime.optimizer import AnalogRuntimeOptimizer
from runtime.profiler import DeviceProfiler
from runtime.pulse_compiler import compile_pulse
from runtime.scheduler import RuntimeScheduler
from runtime.sparse_probe import ProbeSetManager, select_probe_set, tile_linear_regression
from runtime.telemetry import RuntimeTelemetry
from runtime.tick_scheduler import AdaptiveTickController, TickScheduler
from runtime.tiki_taka import MultiTileTikiTaka, TikiTakaCorrector
from runtime.vcm import VirtualConductanceManager

try:
    from runtime.analog_training import HAS_RUNTIME, AnalogLinear, AnalogMLP, AnalogTrainer
except ImportError:
    pass
try:
    from runtime.torch_bridge import ACRAnalogLinear
except ImportError:
    pass
try:
    from runtime.acr_revolution import (
        ComplexValuedComputation,
        DeviceParameters,
        EnergyOptimizer,
        PredictiveDriftCompensator,
        SelfAdaptiveCalibrator,
    )
    from runtime.acr_revolution import (
        DeviceType as RevolutionDeviceType,
    )
except ImportError:
    pass
try:
    from runtime.acr_holy_trinity import (
        CrossbarArray as ThermodynamicCrossbarArray,
    )
    from runtime.acr_holy_trinity import (
        NeuralODE,
        ThermodynamicComputer,
        ThermodynamicNeuralODE,
    )
except ImportError:
    pass

__all__ = [
    "AnalogCell", "AnalogCrossbar", "AnalogCrossbar2D",
    "VirtualConductanceManager",
    "AnalogDevice", "RRAMDevice", "PCMDevice", "FeFETDevice", "DeviceFactory",
    "HALDeviceType", "RevolutionDeviceType",
    "OpCode", "Instruction", "InstructionBatch", "InstructionSet",
    "DeviceManager", "RuntimeScheduler",
    "CompensationTickCoprocessor", "TickConfig",
    "ProbeSetManager", "select_probe_set", "tile_linear_regression",
    "KalmanDriftTracker", "MultiTileKalmanManager",
    "TikiTakaCorrector", "MultiTileTikiTaka",
    "TickScheduler", "AdaptiveTickController",
    "compile_pulse", "closed_loop_program",
    "fit_power_law", "fit_cell_profile", "DeviceProfiler",
    "AnalogLinear", "AnalogMLP", "AnalogTrainer",
    "ACRAnalogLinear",
    "ComplexValuedComputation", "DeviceParameters",
    "SelfAdaptiveCalibrator", "PredictiveDriftCompensator", "EnergyOptimizer",
    "ThermodynamicComputer", "NeuralODE",
    "ThermodynamicCrossbarArray", "ThermodynamicNeuralODE",
    "FaultInjector", "FaultDetector", "FaultTolerantCrossbar",
    "AdaptiveCalibrationEngine", "AnalogVirtualMemory",
    "AnalogRuntimeOptimizer", "RuntimeTelemetry",
    "ACRRuntime",
]

# Structured configuration and error contract
from runtime.config import ACRConfig
from runtime.exceptions import (
    ACRCalibrationError,
    ACRConfigurationError,
    ACRConnectionError,
    ACRDeviceError,
    ACRError,
    ACRInstructionError,
    ACRTileError,
)

__all__ += [
    "ACRConfig",
    "ACRError",
    "ACRCalibrationError",
    "ACRConfigurationError",
    "ACRConnectionError",
    "ACRDeviceError",
    "ACRInstructionError",
    "ACRTileError",
]
