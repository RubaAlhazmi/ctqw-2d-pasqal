"""
tests/test_analysis.py — Unit tests for analysis.py
"""

import pytest
import numpy as np
from src.analysis import (
    bitstring_to_positions,
    compute_probability_distribution,
    compute_variance,
    fit_variance_scaling,
)


class TestBitstringToPositions:

    def test_single_excitation_centre(self):
        # 3x3 lattice, centre atom (index 4) excited
        bs = "000010000"
        positions = bitstring_to_positions(bs, n=3)
        assert positions == [(1, 1)]

    def test_no_excitations(self):
        bs = "000000000"
        assert bitstring_to_positions(bs, n=3) == []

    def test_multiple_excitations(self):
        bs = "100000001"
        positions = bitstring_to_positions(bs, n=3)
        assert (0, 0) in positions
        assert (2, 2) in positions


class TestComputeProbabilityDistribution:

    def test_normalised(self):
        counts = {"000010000": 1000}
        prob = compute_probability_distribution(counts, n=3)
        assert abs(prob.sum() - 1.0) < 1e-9

    def test_all_weight_at_centre(self):
        counts = {"000010000": 500}
        prob = compute_probability_distribution(counts, n=3)
        assert prob[1, 1] == pytest.approx(1.0)

    def test_shape(self):
        counts = {"000010000": 100}
        prob = compute_probability_distribution(counts, n=3)
        assert prob.shape == (3, 3)


class TestComputeVariance:

    def test_walker_at_centre_has_zero_variance(self):
        prob = np.zeros((3, 3))
        prob[1, 1] = 1.0
        assert compute_variance(prob) == pytest.approx(0.0)

    def test_uniform_distribution_has_positive_variance(self):
        prob = np.ones((3, 3)) / 9
        assert compute_variance(prob) > 0

    def test_variance_increases_with_spreading(self):
        # Concentrated distribution
        prob_narrow = np.zeros((5, 5))
        prob_narrow[2, 2] = 1.0
        # Spread distribution
        prob_wide = np.zeros((5, 5))
        prob_wide[0, 0] = prob_wide[0, 4] = prob_wide[4, 0] = prob_wide[4, 4] = 0.25
        assert compute_variance(prob_wide) > compute_variance(prob_narrow)


class TestFitVarianceScaling:

    def test_quantum_walk_alpha_near_2(self):
        t = np.linspace(0.5, 5.0, 20)
        variances = 1.5 * t ** 2  # perfect quantum walk
        result = fit_variance_scaling(t, variances)
        assert result["alpha"] == pytest.approx(2.0, abs=0.01)

    def test_classical_walk_alpha_near_1(self):
        t = np.linspace(0.5, 5.0, 20)
        variances = 2.0 * t  # perfect classical walk
        result = fit_variance_scaling(t, variances)
        assert result["alpha"] == pytest.approx(1.0, abs=0.01)

    def test_r_squared_perfect_fit(self):
        t = np.linspace(1.0, 5.0, 20)
        variances = 3.0 * t ** 1.8
        result = fit_variance_scaling(t, variances)
        assert result["r_squared"] > 0.999
