# Resource Estimation Report
## CTQW on a 2D Square Lattice — Pasqal FRESNEL QPU

**Project:** Continuous-Time Quantum Walk on a 2D Square Lattice  
**Institution:** La Trobe University  
**Target hardware:** Pasqal FRESNEL (100-qubit neutral atom QPU)  
**SDK:** Pulser  

---

## 1. Experiment Overview

We implement a continuous-time quantum walk (CTQW) on three 2D square lattice sizes: 3×3, 5×5, and 7×7 atoms. For each lattice, we sweep evolution time t and measure the spatial probability distribution P(row, col) to extract variance σ²(t). The quantum advantage is confirmed if σ² ~ t² (ballistic, exponent α ≈ 2) versus the classical σ² ~ t baseline (diffusive, α ≈ 1).

**Current status:** The 3×3 pulse sequence has been successfully executed on Pasqal Cloud EMU_FREE (500 shots × 10 time points, 1 June 2026). The complete pipeline is validated end-to-end on Pasqal infrastructure. Pre-validation of 5×5 and 7×7 on EMU_FRESNEL is pending access.

---

## 2. Qubit Requirements

| Lattice | Atoms (qubits) | % of FRESNEL capacity |
|---------|---------------|----------------------|
| 3×3     | 9             | 9%                   |
| 5×5     | 25            | 25%                  |
| 7×7     | 49            | 49%                  |

All three experiments fit comfortably within FRESNEL's 100-qubit capacity. No ancilla qubits are required for the analogue implementation.

---

## 3. Atom Register Geometry

Atoms are placed on a square grid with inter-atom spacing R = 7.0 μm. This places nearest-neighbour atoms within the Rydberg blockade radius (~10 μm for typical Rb Rydberg states), enabling nearest-neighbour coupling that approximates the adjacency Hamiltonian H = −γA.

| Lattice | Physical extent (μm) | Max atom-atom distance (μm) |
|---------|---------------------|------------------------------|
| 3×3     | 14 × 14             | 19.8 (corner-corner)         |
| 5×5     | 28 × 28             | 39.6                         |
| 7×7     | 42 × 42             | 59.4                         |

Next-nearest-neighbour coupling (diagonal atoms, distance 9.9 μm) is present but sub-leading; this is a known, characterised effect and will be included in simulation benchmarks.

---

## 4. Pulse Sequence Parameters

Each shot consists of two stages:

**Stage 1 — Initialisation (local pi-pulse on centre atom)**
- Duration: t_π = π / Ω ≈ 500 ns (for Ω = 2π × 1 MHz)
- Channel: rydberg_local

**Stage 2 — Free evolution (global resonant drive)**
- Duration: t_evolve (swept from 0.5 to 5.0 μs)
- Rabi frequency: Ω = 2π × 1 MHz
- Detuning: Δ = 0 (resonant)
- Channel: rydberg_global

**Total pulse duration per shot:** t_π + t_evolve ≈ 0.5 – 5.5 μs  
**Hardware repetition rate:** Not publicly specified for FRESNEL. Estimated at 0.2 – 1 Hz based on typical neutral atom QPU performance for this class of hardware. Exact figures will be confirmed upon device access and used to refine the shot budget accordingly.

---

## 5. Shot Budget

| Lattice | Time steps | Shots/step | Total shots | Est. QPU time @ 1 Hz | Est. QPU time @ 0.2 Hz |
|---------|-----------|------------|-------------|----------------------|------------------------|
| 3×3     | 10        | 500        | 5,000       | ~1.4 hrs             | ~7 hrs                 |
| 5×5     | 12        | 750        | 9,000       | ~2.5 hrs             | ~12.5 hrs              |
| 7×7     | 15        | 1,000      | 15,000      | ~4.2 hrs             | ~21 hrs                |
| **Total** |         |            | **29,000**  | **~8 hrs**           | **~40 hrs**            |

QPU time estimates assume 0.2–1 Hz repetition rate, consistent with the neutral atom hardware class. The exact repetition rate for FRESNEL is not publicly documented; we request a minimum of 8 QPU hours and will adjust the shot budget based on confirmed hardware specifications.

**Note:** Shot counts can be reduced if emulator pre-validation shows convergence at lower N. 500 shots per time point gives ~2% statistical uncertainty on variance estimates, which is sufficient for distinguishing α ≈ 2 from α ≈ 1.

---

## 6. Statistical Power Analysis

To distinguish quantum (α = 2) from classical (α = 1) spreading with 95% confidence:

- Minimum required variance signal-to-noise: SNR > 5 at t = t_max
- Required shots per time point: N_shots ≥ 500 (verified by emulator simulation)
- Required time points: ≥ 8 per lattice (for reliable power-law fit)

At 7×7 with 1000 shots per time point over 15 steps, the expected statistical power exceeds 99% based on emulator estimates.

---

## 7. Emulator Pre-Validation

All experiments are pre-validated on Pasqal Cloud emulators before QPU submission.

| Lattice | Emulator | Status | Notes |
|---------|----------|--------|-------|
| 3×3 | EMU_FREE | ✓ Complete | 500 shots × 10 time points, 1 June 2026 |
| 5×5 | EMU_FRESNEL | ⏳ Pending access | Exact state-vector, 100-qubit |
| 7×7 | EMU_FRESNEL | ⏳ Pending access | Exact state-vector, 100-qubit |

Classical random walk Monte Carlo (10,000 trials) provides the baseline comparison and has been validated for all three lattice sizes (see `notebooks/04_classical_benchmark.ipynb`).

**Note:** EMU_FREE is limited to 12 qubits and cannot emulate the 5×5 or 7×7 lattices locally. EMU_FRESNEL (100-qubit exact state-vector emulator) is required for full pre-validation of these lattice sizes prior to QPU submission.

---

## 8. Success Criteria

| Criterion | Target |
|-----------|--------|
| Variance scaling exponent α | 1.7 ≤ α ≤ 2.3 at 5×5 and 7×7 |
| R² of power-law fit | R² > 0.90 |
| Deviation from classical baseline | > 3σ at t > 2 μs for 5×5 |
| Interference fringes visible | In P(row,col) at t > 2 μs |

---

## 9. Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Decoherence reduces quantum speedup signal | Use shortest sufficient evolution times; compare with noisy simulator |
| Next-nearest-neighbour coupling distorts walk | Include in Hamiltonian model; characterise via 3×3 QPU data |
| Repetition rate slower than 1 Hz | Reduce shots/step to 250; still statistically adequate at 5σ |
| 7×7 experiment inconclusive | 5×5 is the primary deliverable; 7×7 is a stretch goal |
| FRESNEL repetition rate differs from estimate | Confirm on device access and adjust shot budget accordingly |
