# Results

This directory contains experimental results from the CTQW project.

## Structure

```
results/
└── cloud/
    └── 3x3/
        ├── ctqw_3x3_t0.50us_results.json
        ├── ctqw_3x3_t1.00us_results.json
        ├── ctqw_3x3_t1.50us_results.json
        ├── ctqw_3x3_t2.00us_results.json
        ├── ctqw_3x3_t2.50us_results.json
        ├── ctqw_3x3_t3.00us_results.json
        ├── ctqw_3x3_t3.50us_results.json
        ├── ctqw_3x3_t4.00us_results.json
        ├── ctqw_3x3_t4.50us_results.json
        ├── ctqw_3x3_t5.00us_results.json
        └── figures/
            ├── ctqw_3x3_cloud_variance.png
            └── ctqw_3x3_cloud_distributions.png
```

## Cloud Results: 3×3 Lattice (Pasqal Cloud EMU_FREE)

**Date:** 1 June 2026  
**Backend:** Pasqal Cloud EMU_FREE  
**Device spec:** DigitalAnalogDevice (9 atoms, within EMU_FREE 12-qubit limit)  
**Shots per time point:** 500  
**Time points:** 10 (t = 0.5 to 5.0 μs in steps of 0.5 μs)  
**Total shots:** 5,000  

### JSON file format

Each file contains the raw Pasqal Cloud batch result for one evolution time.
The `counter` field gives the bitstring histogram. Atom order is:
`q0 q1 q2 q3 q4 q5 q6 q7 q8` corresponding to the 3×3 grid:

```
q0(-7,-7)  q1(0,-7)  q2(7,-7)
q3(-7, 0)  q4(0, 0)  q5(7, 0)   ← q4 is the walker start (centre)
q6(-7, 7)  q7(0, 7)  q8(7, 7)
```

Bit value `1` = Rydberg (excited) state, `0` = ground state.

### Key findings

- Probability spread across all 9 atoms at every time point, confirming coherent quantum transport
- 34 unique bitstring outcomes at t = 2.0 μs, demonstrating genuine quantum superposition
- Oscillating variance (σ² between ~0.95 and ~1.54) consistent with quantum revivals on a small lattice
- Both quantum and classical walkers show boundary saturation on 3×3 — expected finite-size physics
- The 3×3 run validates the complete pipeline end-to-end on Pasqal infrastructure

### Reproducing the analysis

```python
import json
import numpy as np

with open("results/cloud/3x3/ctqw_3x3_t2.00us_results.json") as f:
    data = json.load(f)

key = list(data.keys())[0]
counts = data[key]["counter"]

# Reconstruct probability distribution
prob = np.zeros((3, 3))
for bitstring, count in counts.items():
    for idx, bit in enumerate(bitstring):
        if bit == '1':
            row, col = divmod(idx, 3)
            prob[row, col] += count
prob /= prob.sum()
print(prob)
```

## Pending Results

| Experiment | Backend | Status |
|-----------|---------|--------|
| 5×5 emulator | EMU_FRESNEL | Pending access |
| 7×7 emulator | EMU_FRESNEL | Pending access |
| 3×3 QPU | FRESNEL | Pending QPU access |
| 5×5 QPU | FRESNEL | Pending QPU access |
| 7×7 QPU | FRESNEL | Pending QPU access |

Results will be added to this directory as they are obtained.
