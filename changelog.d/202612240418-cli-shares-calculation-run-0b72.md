### The command line and the application share one calculator run
- The steps around a calculator call (look it up, resolve the structure it is handed, compute, stamp geometry and parameters) are `CalculationRun` in `services/calculation_run.py`; `_CalculationTask` and `openchem-cli` both call it, and the CLI's copy is gone.
- This fixes a drift: the CLI never applied the non-finite guard, so a calculator returning NaN printed it as a number where the application refuses it. A test now pins it.
