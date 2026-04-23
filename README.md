# Experiment Reproduction Package

This repository contains the scripts and output data used to reproduce the computational experiments reported in the article:

> **"A Five-Phase Computational Pipeline for Safety-Driven Maintenance Scheduling of Nuclear Shore Infrastructure"**

---

## Repository Contents

| File | Description |
|------|-------------|
| `exact_solution.py` | Exact MIP formulation (CBC solver via PuLP): Phase II CMR interval optimization + Phase V timetabling over a 1,440-day horizon |
| `heuristic_solution_Xy.py` | CRP (Conflict-and-Random-Perturbation) heuristic for large-scale scheduling |
| `experiment_suite.py` | Automated benchmark script for robustness campaigns across multiple instances, seeds, and horizons |
| `heuristic_solution_Xy.xlsx` | Output schedule produced by the CRP heuristic (4-year horizon) |
| `solucao_manutencao_4y.xlsx` | Maintenance schedule — 4-year case study results |
| `solucao_manutencao__30y.xlsx` | Maintenance schedule — 30-year lifecycle results |

---

## Requirements

Python 3.8+ with the following packages:

```bash
pip install pulp pandas openpyxl
```

---

## Running the Exact Solution

```bash
python exact_solution.py
```

Solves the two-stage model: (1) CMR interval optimization under the ANSI/ANS-51.1 risk constraint, then (2) timetabling with workforce, zone-capacity, precedence, and blocked-period constraints over 1,440 days.

---

## Running the CRP Heuristic

```bash
python heuristic_solution_Xy.py
```

Applies the Conflict-and-Random-Perturbation heuristic to generate a feasible schedule. Results are written to an Excel file.

---

## Running the Robustness Benchmark

**Quick run (for testing):**

```bash
python experiment_suite.py --instances 3 --seeds 2 --horizons 360,720 \
    --methods baseline,heuristic,exact --exact-max-horizon 360
```

**Paper-ready batch (192 runs per method):**

```bash
python experiment_suite.py --instances 12 --seeds 10 \
    --horizons 360,720,1440,2160 \
    --methods baseline,heuristic,exact \
    --exact-max-horizon 360 --exact-time-limit 180 \
    --heuristic-restarts 20 --heuristic-iters 10
```

### Outputs

Results are written to `outputs/`:

| File | Description |
|------|-------------|
| `benchmark_detailed_<timestamp>.csv` | Per-run results (availability, cost, downtime, runtime) |
| `benchmark_summary_<timestamp>.csv` | Aggregated statistics per method and horizon |
| `benchmark_meta_<timestamp>.json` | Run configuration and environment metadata |

Use the detailed CSV for robustness, sensitivity, and statistical comparisons reported in the manuscript.

---

## Computational Environment

Results reported in the paper were obtained on:

- OS: Ubuntu 24.04.4 LTS
- CPU: Intel Xeon E3-1225 v6 @ 3.30 GHz (4 physical cores)
- RAM: 32 GiB
- Solver: CBC (via PuLP)

---

## License

This code is released for reproducibility purposes under the [MIT License](LICENSE).
