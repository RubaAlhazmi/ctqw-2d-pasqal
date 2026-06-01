"""
classical_rw.py — Classical random walk on a 2D square lattice (Monte Carlo).

Provides the classical σ² ~ t baseline for comparison with CTQW results.
"""

import numpy as np


def classical_random_walk_variance(
    n: int,
    t_steps: int,
    n_trials: int = 10000,
    rng_seed: int = 42,
) -> np.ndarray:
    """
    Simulate classical random walks on an n x n square lattice and
    return variance at each time step.

    Walker starts at centre (n//2, n//2). At each step it moves to
    a random nearest neighbour (reflecting boundary conditions).

    Parameters
    ----------
    n : int
        Lattice side length.
    t_steps : int
        Number of time steps.
    n_trials : int
        Number of independent trials for Monte Carlo averaging.
    rng_seed : int
        Random seed for reproducibility.

    Returns
    -------
    np.ndarray of shape (t_steps,) containing variance at each step.
    """
    rng = np.random.default_rng(rng_seed)
    centre = n // 2

    # Positions for all trials: shape (n_trials, 2) = (row, col)
    positions = np.full((n_trials, 2), centre, dtype=int)
    variances = np.zeros(t_steps)

    directions = np.array([[0, 1], [0, -1], [1, 0], [-1, 0]])

    for step in range(t_steps):
        moves = directions[rng.integers(0, 4, size=n_trials)]
        positions = positions + moves
        # Reflecting boundaries: clip to [0, n-1]
        positions = np.clip(positions, 0, n - 1)
        # Variance relative to centre
        displacements_sq = np.sum((positions - centre) ** 2, axis=1)
        variances[step] = np.mean(displacements_sq)

    return variances
