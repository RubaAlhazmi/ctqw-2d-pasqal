"""
tests/test_lattice.py — Unit tests for lattice.py
"""

import pytest
import numpy as np
from src.lattice import build_square_lattice, get_centre_atom, adjacency_matrix


class TestBuildSquareLattice:

    def test_3x3_has_9_atoms(self):
        reg = build_square_lattice(3)
        assert len(reg.qubit_ids) == 9

    def test_5x5_has_25_atoms(self):
        reg = build_square_lattice(5)
        assert len(reg.qubit_ids) == 25

    def test_7x7_has_49_atoms(self):
        reg = build_square_lattice(7)
        assert len(reg.qubit_ids) == 49

    def test_exceeds_orion_limit_raises(self):
        with pytest.raises(ValueError, match="100-qubit limit"):
            build_square_lattice(11)  # 121 atoms

    def test_too_small_raises(self):
        with pytest.raises(ValueError):
            build_square_lattice(1)

    def test_spacing_is_correct(self):
        import numpy as np
        reg = build_square_lattice(3, spacing_um=7.0)
        coords = reg.qubits
        # Use np.allclose or compare element-by-element
        assert np.allclose(coords["q0_0"], [0.0, 0.0])
        assert np.allclose(coords["q0_1"], [7.0, 0.0])

    def test_atom_labels_correct_format(self):
        reg = build_square_lattice(3)
        assert "q0_0" in reg.qubit_ids
        assert "q2_2" in reg.qubit_ids


class TestGetCentreAtom:

    def test_3x3_centre(self):
        assert get_centre_atom(3) == "q1_1"

    def test_5x5_centre(self):
        assert get_centre_atom(5) == "q2_2"

    def test_7x7_centre(self):
        assert get_centre_atom(7) == "q3_3"


class TestAdjacencyMatrix:

    def test_shape(self):
        A = adjacency_matrix(3)
        assert A.shape == (9, 9)

    def test_symmetric(self):
        A = adjacency_matrix(5)
        np.testing.assert_array_equal(A, A.T)

    def test_corner_atom_has_2_neighbours(self):
        A = adjacency_matrix(3)
        # Atom 0 (corner: row=0, col=0) connects to atom 1 (right) and atom 3 (below)
        assert A[0].sum() == 2

    def test_centre_atom_has_4_neighbours(self):
        A = adjacency_matrix(3)
        # Atom 4 (centre: row=1, col=1) connects to 4 neighbours
        assert A[4].sum() == 4

    def test_edge_atom_has_3_neighbours(self):
        A = adjacency_matrix(3)
        # Atom 1 (top edge: row=0, col=1) has 3 neighbours
        assert A[1].sum() == 3

    def test_no_self_loops(self):
        A = adjacency_matrix(5)
        assert np.trace(A) == 0
