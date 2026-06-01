# Continuous-Time Quantum Walk on a 2D Lattice (Pasqal FRESNEL)

**La Trobe University — Master of Quantum Information Technology**  
**Author:** Ruba Alhazmi — 22398397@students.latrobe.edu.au

This repository contains all code, notebooks, analysis, and experimental results for a systematic study of continuous-time quantum walks (CTQW) on 2D square lattices, implemented natively on Pasqal's FRESNEL neutral-atom QPU using the Rydberg interaction Hamiltonian.

---

## Status

| Component | Status |
|-----------|--------|
| Source code | ✓ Complete |
| Unit tests (38/38) | ✓ Passing |
| Classical baseline | ✓ Complete |
| 3×3 cloud emulator (EMU_FREE) | ✓ Complete — real results in `results/cloud/3x3/` |
| 5×5 cloud emulator (EMU_FRESNEL) | Pending EMU_FRESNEL access |
| 7×7 cloud emulator (EMU_FRESNEL) | Pending EMU_FRESNEL access |
| QPU submission (FRESNEL) | Pending QPU access approval |

---

## Scientific Background

A CTQW evolves under the Hamiltonian **H = −γA**, where A is the graph adjacency matrix. On a 2D square lattice, the quantum walker spreads with variance **σ² ~ t²** — quadratically faster than the classical random walk baseline σ² ~ t. This quadratic speedup is directly observable as a broader, interference-fringed probability distribution.

On Pasqal's neutral atom hardware, atoms arranged in a 2D grid natively implement this Hamiltonian via Rydberg interactions — no Trotterisation required. This makes Pasqal uniquely suited to this experiment compared to gate-based quantum computers, which would require hundreds of CNOT gates per time step to approximate the same evolution.

The closest prior work is Gebremedhin et al. (2025), who demonstrated CTQWs on QuEra's Aquila processor using ring topologies with up to **23 qubits**. This experiment uses a **2D square lattice** geometry and targets up to **49 qubits** (7×7) — more than double the largest prior neutral-atom CTQW experiment, and in a distinct scientific regime (spatial spreading characterisation vs variational state preparation).

---

## Experimental Results

### 3×3 Lattice — Pasqal Cloud EMU_FREE (1 June 2026)

The complete CTQW pulse sequence has been successfully executed on Pasqal Cloud for the 3×3 lattice:

- **500 shots** at each of **10 evolution times** (t = 0.5 to 5.0 μs)
- Probability spread across all 9 atoms at every time point — confirming coherent quantum transport
- 34 unique bitstring outcomes at t = 2.0 μs — demonstrating genuine quantum superposition
- Oscillating variance consistent with expected quantum revivals on a small lattice

Raw results are in `results/cloud/3x3/`. See the results README for the JSON format and how to reproduce the analysis.

---

## Repository Structure

```
ctqw-2d-pasqal/
│
├── README.md
├── resource_estimation.md       # Shot budget, QPU time estimates, statistical power
├── src/
│   ├── __init__.py
│   ├── lattice.py               # Atom register construction for NxN grids
│   ├── pulse_sequence.py        # Pulser sequence builder for CTQW
│   ├── analysis.py              # Variance extraction, power-law fitting
│   └── classical_rw.py         # Classical Monte Carlo random walk baseline
│
├── notebooks/
│   ├── 01_ctqw_3x3.ipynb        # 9-atom lattice: proof of concept (EMU_FREE)
│   ├── 02_ctqw_5x5.ipynb        # 25-atom lattice: primary result (EMU_FRESNEL)
│   ├── 03_ctqw_7x7.ipynb        # 49-atom lattice: scaling study (EMU_FRESNEL)
│   └── 04_classical_benchmark.ipynb  # Classical random walk comparison
│
├── tests/
│   ├── __init__.py
│   ├── test_lattice.py          # Unit tests: register geometry
│   ├── test_analysis.py         # Unit tests: variance calculation and fitting
│   └── test_performance.py      # Performance tests: emulator runtime scaling
│
└── results/
    └── cloud/
        └── 3x3/
            ├── README.md                        # Format description and analysis guide
            ├── ctqw_3x3_t0.50us_results.json
            ├── ctqw_3x3_t1.00us_results.json
            ├── ...
            └── figures/
                ├── ctqw_3x3_cloud_variance.png
                └── ctqw_3x3_cloud_distributions.png
```

---

## Experiment Design

| Lattice | Atoms | Time steps | Shots/step | Total shots | Emulator |
|---------|-------|-----------|------------|-------------|----------|
| 3×3 | 9 | 10 | 500 | 5,000 | EMU_FREE ✓ |
| 5×5 | 25 | 12 | 750 | 9,000 | EMU_FRESNEL |
| 7×7 | 49 | 15 | 1,000 | 15,000 | EMU_FRESNEL |

**Total QPU shots: 29,000 — estimated QPU time: ~8 hours at 1 Hz**

See `resource_estimation.md` for the full shot budget and statistical power analysis.

---

## Success Criteria

| Criterion | Target | Priority |
|-----------|--------|----------|
| Variance scaling exponent α at 5×5 | 1.7 ≤ α ≤ 2.3 | Primary |
| R² of power-law fit | R² > 0.90 | Primary |
| Deviation from classical baseline | > 3σ at t > 2 μs | Primary |
| Interference fringes in P(row,col) | Visible at t > 2 μs | Secondary |
| Variance scaling exponent α at 7×7 | 1.7 ≤ α ≤ 2.3 | Bonus |

---

## Setup

```bash
pip install pulser pulser-simulation numpy scipy matplotlib jupyter
```

All notebooks are designed to run on Google Colab with Google Drive mounted. Each notebook includes a setup cell that installs dependencies and mounts the drive automatically.

### Running on Pasqal Cloud

```python
from pasqal_cloud import SDK
sdk = SDK(username="your_email", project_id="your_project_id")
# See notebooks 02 and 03 for the full cloud submission workflow
```

### Running tests

```bash
python -m pytest tests/ -v --tb=short -p no:warnings
# Expected: 38 passed
```

---

## References

- Farhi & Gutmann (1998). Quantum computation and decision trees. *Phys. Rev. A* 58, 915.
- Childs et al. (2003). Exponential algorithmic speedup by a quantum walk. *STOC '03*.
- Mulken & Blumen (2011). Continuous-time quantum walks. *Phys. Rep.* 502, 37.
- Gebremedhin et al. (2025). CTQW-based ansätze on neutral atom hardware. *arXiv:2509.00386*.
- de Léséleuc, S., et al. (2022). Pulser: An open-source package for the design of pulse sequences in programmable neutral-atom arrays. Quantum, 6, 629.
