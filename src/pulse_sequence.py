"""
pulse_sequence.py — Pulser sequence builder for CTQW on a 2D lattice.

The CTQW Hamiltonian H = -gamma * A is approximated on Pasqal hardware
by driving the register with a global Rydberg pulse. Atoms placed at
lattice spacing within the blockade radius couple to nearest neighbours,
reproducing the adjacency structure natively.

The walker is initialised at the central atom via a local pi-pulse,
then evolves freely for duration t_evolve under the global drive.
"""

import numpy as np
from pulser import Sequence, Pulse
from pulser.devices import DigitalAnalogDevice as AnalogDevice
from pulser.waveforms import ConstantWaveform, RampWaveform

from src.lattice import build_square_lattice, get_centre_atom


# Physical constants (tuned for ORION, may need calibration on hardware)
RABI_FREQ_RAD_PER_US = 2 * np.pi * 1.0   # Omega = 1 MHz (rad/us)
DETUNING_RAD_PER_US = 0.0                 # Delta = 0: resonant drive


def build_ctqw_sequence(
    n: int,
    t_evolve_us: float,
    spacing_um: float = 7.0,
) -> Sequence:
    """
    Build a Pulser Sequence implementing a CTQW on an n x n lattice.

    The sequence has two stages:
    1. Local initialisation: pi-pulse on the central atom to create |1>.
    2. Global free evolution: constant Rabi drive for t_evolve_us,
       allowing coherent spreading via nearest-neighbour Rydberg coupling.

    Parameters
    ----------
    n : int
        Lattice side length.
    t_evolve_us : float
        Evolution time in microseconds (typically 0.5 – 5.0 us).
    spacing_um : float
        Inter-atom spacing in micrometres.

    Returns
    -------
    Sequence
        A valid Pulser Sequence ready for emulation or QPU submission.
    """
    reg = build_square_lattice(n, spacing_um)
    seq = Sequence(reg, AnalogDevice)

    # ------------------------------------------------------------------ #
    # Stage 1: Initialise walker at centre atom via pi-pulse
    # pi-pulse duration: t_pi = pi / Omega
    # ------------------------------------------------------------------ #
    centre = get_centre_atom(n)
    t_pi_us = np.pi / RABI_FREQ_RAD_PER_US          # ~0.5 us for Omega=2pi MHz
    t_pi_ns = int(round(t_pi_us * 1000 / 4) * 4)    # round to nearest 4 ns (hardware constraint)

    seq.declare_channel("local_init", "rydberg_local", initial_target=centre)
    init_pulse = Pulse.ConstantPulse(
        duration=t_pi_ns,
        amplitude=RABI_FREQ_RAD_PER_US,
        detuning=DETUNING_RAD_PER_US,
        phase=0.0,
    )
    seq.add(init_pulse, "local_init")

    # ------------------------------------------------------------------ #
    # Stage 2: Global evolution — free spreading under Rydberg Hamiltonian
    # ------------------------------------------------------------------ #
    t_evolve_ns = int(round(t_evolve_us * 1000 / 4) * 4)

    seq.declare_channel("global_drive", "rydberg_global")
    evolve_pulse = Pulse.ConstantPulse(
        duration=t_evolve_ns,
        amplitude=RABI_FREQ_RAD_PER_US,
        detuning=DETUNING_RAD_PER_US,
        phase=0.0,
    )
    seq.add(evolve_pulse, "global_drive")

    return seq


def time_sweep(
    n: int,
    t_values_us: list[float],
    spacing_um: float = 7.0,
) -> list[Sequence]:
    """
    Build a list of sequences for a sweep over evolution times.

    Parameters
    ----------
    n : int
        Lattice side length.
    t_values_us : list of float
        Evolution times to sweep over (microseconds).
    spacing_um : float
        Inter-atom spacing.

    Returns
    -------
    list of Sequence
        One Sequence per time point, ready for batch submission.
    """
    return [
        build_ctqw_sequence(n, t, spacing_um)
        for t in t_values_us
    ]
