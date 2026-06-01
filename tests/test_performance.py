"""
tests/test_performance.py — Performance tests for emulator runtime scaling.

These tests verify that emulator runtime scales acceptably with lattice
size, and provide reference benchmarks for the resource estimation report.
Run with: pytest tests/test_performance.py -v --tb=short
"""

import time
import pytest
import numpy as np

from src.lattice import build_square_lattice, adjacency_matrix
from src.classical_rw import classical_random_walk_variance


# Maximum acceptable runtimes for emulator (seconds)
MAX_LATTICE_BUILD_TIME_S = 0.1
MAX_ADJACENCY_MATRIX_TIME_S = 0.5
MAX_CLASSICAL_RW_TIME_S = 5.0


class TestLatticePerformance:

    @pytest.mark.parametrize("n", [3, 5, 7])
    def test_register_build_time(self, n):
        start = time.perf_counter()
        reg = build_square_lattice(n)
        elapsed = time.perf_counter() - start
        assert elapsed < MAX_LATTICE_BUILD_TIME_S, (
            f"{n}x{n} register build took {elapsed:.3f}s, "
            f"expected < {MAX_LATTICE_BUILD_TIME_S}s"
        )

    @pytest.mark.parametrize("n", [3, 5, 7])
    def test_adjacency_matrix_time(self, n):
        start = time.perf_counter()
        A = adjacency_matrix(n)
        elapsed = time.perf_counter() - start
        assert elapsed < MAX_ADJACENCY_MATRIX_TIME_S


class TestClassicalSimulationPerformance:

    @pytest.mark.parametrize("n,t_steps", [(3, 10), (5, 12), (7, 15)])
    def test_classical_rw_runtime(self, n, t_steps):
        """Classical simulation should complete in under 5 seconds."""
        start = time.perf_counter()
        variances = classical_random_walk_variance(
            n, t_steps=t_steps, n_trials=10000
        )
        elapsed = time.perf_counter() - start
        assert elapsed < MAX_CLASSICAL_RW_TIME_S, (
            f"Classical RW {n}x{n} took {elapsed:.2f}s"
        )
        assert variances.shape == (t_steps,)
        # Variance should increase monotonically (approximately)
        assert variances[-1] > variances[0]

    def test_scaling_report(self, capsys):
        """Print runtime scaling table for resource estimation report."""
        print("\n--- Classical RW Runtime Scaling ---")
        print(f"{'Lattice':>10} {'Atoms':>8} {'Steps':>8} {'Time (s)':>10}")
        for n, steps in [(3, 10), (5, 12), (7, 15)]:
            start = time.perf_counter()
            classical_random_walk_variance(n, t_steps=steps, n_trials=10000)
            elapsed = time.perf_counter() - start
            print(f"{n}x{n:>8} {n*n:>8} {steps:>8} {elapsed:>10.3f}")
