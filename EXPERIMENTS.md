# Experiment Suite

This repository now includes a reproducible benchmark script:

- `experimentos/experiment_suite.py`

## Environment

Use the local virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install pulp pandas openpyxl
```

## Run (Quick)

```powershell
.\.venv\Scripts\python.exe "experimentos\experiment_suite.py" --instances 3 --seeds 2 --horizons 360,720 --methods baseline,heuristic,exact --exact-max-horizon 360
```

## Run (Paper-Ready Batch)

```powershell
.\.venv\Scripts\python.exe "experimentos\experiment_suite.py" --instances 12 --seeds 10 --horizons 360,720,1440,2160 --methods baseline,heuristic,exact --exact-max-horizon 360 --exact-time-limit 180 --heuristic-restarts 20 --heuristic-iters 10
```

## Outputs

Files are written to `experimentos/outputs`:

- `benchmark_detailed_<timestamp>.csv`
- `benchmark_summary_<timestamp>.csv`
- `benchmark_meta_<timestamp>.json`

Use the detailed CSV for robustness, sensitivity, and statistical comparisons in the manuscript.
