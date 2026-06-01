"""
lattice.py — Atom register construction for NxN square lattices.

Builds a Pasqal RegisterLayout with atoms placed at grid positions
separated by spacing R (in micrometres). The spacing is chosen to
place atoms within the Rydberg blockade radius for nearest-neighbour
coupling, approximating the 2D adjacency Hamiltonian H = -gamma * A.
"""

import numpy as np
from pulser import Register


def build_square_lattice(n: int, spacing_um: float = 7.0) -> Register:
    """
    Build an n x n square lattice Register for Pasqal ORION.

    Parameters
    ----------
    n : int
        Side length of the lattice (total atoms = n*n).
    spacing_um : float
        Inter-atom spacing in micrometres. Default 7.0 um places
        atoms within typical Rydberg blockade radius (~10 um).

    Returns
    -------
    Register
        Pulser Register object with atoms labelled 'q{row}_{col}'.

    Raises
    ------
    ValueError
        If n*n exceeds 100 (ORION qubit limit).
    """
    if n * n > 100:
        raise ValueError(f"Lattice {n}x{n}={n*n} atoms exceeds ORION 100-qubit limit.")
    if n < 2:
        raise ValueError("Lattice must be at least 2x2.")

    coords = {}
    for row in range(n):
        for col in range(n):
            label = f"q{row}_{col}"
            x = col * spacing_um
            y = row * spacing_um
            coords[label] = (x, y)

    return Register(coords)


def get_centre_atom(n: int) -> str:
    """
    Return the label of the central atom for odd-n lattices.
    For even n, returns the atom closest to the geometric centre.
    """
    centre = n // 2
    return f"q{centre}_{centre}"


def get_atom_index(label: str) -> tuple[int, int]:
    """Parse 'q{row}_{col}' label into (row, col) tuple."""
    _, rest = label.split("q", 1)
    row, col = rest.split("_")
    return int(row), int(col)


def adjacency_matrix(n: int) -> np.ndarray:
    """
    Compute the adjacency matrix for an n x n square lattice
    (nearest-neighbour connectivity only).

    Returns
    -------
    np.ndarray of shape (n*n, n*n)
    """
    size = n * n
    A = np.zeros((size, size), dtype=int)

    def idx(r, c):
        return r * n + c

    for r in range(n):
        for c in range(n):
            if c + 1 < n:
                A[idx(r, c), idx(r, c + 1)] = 1
                A[idx(r, c + 1), idx(r, c)] = 1
            if r + 1 < n:
                A[idx(r, c), idx(r + 1, c)] = 1
                A[idx(r + 1, c), idx(r, c)] = 1
    return A
