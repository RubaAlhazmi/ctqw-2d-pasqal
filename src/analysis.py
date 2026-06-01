"""
analysis.py — Variance extraction and quantum vs classical comparison.

Extracts the spatial variance sigma^2(t) from QPU shot results and
compares against classical random walk predictions.
"""

import numpy as np
from collections import Counter
from typing import Union

from src.lattice import get_atom_index


def bitstring_to_positions(bitstring: str, n: int) -> list[tuple[int, int]]:
    """
    Convert a measurement bitstring to a list of excited atom positions.

    Parameters
    ----------
    bitstring : str
        Binary string from Pasqal measurement, length n*n.
        '1' = atom in Rydberg state (excited), '0' = ground state.
    n : int
        Lattice side length.

    Returns
    -------
    list of (row, col) tuples for excited atoms.
    """
    positions = []
    for idx, bit in enumerate(bitstring):
        if bit == '1':
            row, col = divmod(idx, n)
            positions.append((row, col))
    return positions


def compute_probability_distribution(
    counts: dict[str, int],
    n: int,
) -> np.ndarray:
    """
    Compute the marginal probability distribution P(row, col) from
    measurement counts.

    Parameters
    ----------
    counts : dict mapping bitstring -> count
    n : int
        Lattice side length.

    Returns
    -------
    np.ndarray of shape (n, n), normalised probability distribution.
    """
    prob = np.zeros((n, n))
    total = sum(counts.values())

    for bitstring, count in counts.items():
        positions = bitstring_to_positions(bitstring, n)
        for row, col in positions:
            prob[row, col] += count

    # Normalise by total excitations (single-walker approximation)
    excitation_total = prob.sum()
    if excitation_total > 0:
        prob /= excitation_total
    return prob


def compute_variance(prob: np.ndarray) -> float:
    """
    Compute the spatial variance sigma^2 of the probability distribution
    relative to the centre of the lattice.

    sigma^2 = sum_{i,j} P(i,j) * [(i - i0)^2 + (j - j0)^2]

    where (i0, j0) is the initial walker position (lattice centre).

    Parameters
    ----------
    prob : np.ndarray of shape (n, n)
    
    Returns
    -------
    float : spatial variance in units of lattice spacings^2
    """
    n = prob.shape[0]
    centre = n // 2
    variance = 0.0
    for i in range(n):
        for j in range(n):
            variance += prob[i, j] * ((i - centre)**2 + (j - centre)**2)
    return variance


def fit_variance_scaling(
    t_values: np.ndarray,
    variances: np.ndarray,
) -> dict:
    """
    Fit variance(t) ~ t^alpha to extract the scaling exponent.

    For a quantum walk: alpha ~ 2 (ballistic spreading).
    For a classical random walk: alpha ~ 1 (diffusive spreading).

    Parameters
    ----------
    t_values : np.ndarray of evolution times
    variances : np.ndarray of measured variances

    Returns
    -------
    dict with keys: 'alpha', 'coefficient', 'r_squared'
    """
    # Log-log linear fit: log(sigma^2) = alpha * log(t) + log(C)
    log_t = np.log(t_values[variances > 0])
    log_v = np.log(variances[variances > 0])

    coeffs = np.polyfit(log_t, log_v, 1)
    alpha = coeffs[0]
    C = np.exp(coeffs[1])

    # R^2
    fitted = alpha * log_t + np.log(C)
    ss_res = np.sum((log_v - fitted) ** 2)
    ss_tot = np.sum((log_v - np.mean(log_v)) ** 2)
    r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0

    return {"alpha": alpha, "coefficient": C, "r_squared": r_squared}
