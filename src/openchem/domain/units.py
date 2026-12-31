"""Mass, amount and volume units for quantities a person types.

One table, so the reaction table and the solution calculator cannot convert
the same unit two ways. Arithmetic is done in g, mol and L.
"""

from __future__ import annotations

#: unit -> grams in one of it.
MASS = {"g": 1.0, "mg": 1e-3, "kg": 1e3}
#: unit -> moles in one of it.
AMOUNT = {"mol": 1.0, "mmol": 1e-3}
#: unit -> litres in one of it.
VOLUME = {"L": 1.0, "mL": 1e-3, "uL": 1e-6}
#: unit -> mol/L in one of it.
CONCENTRATION = {"mol/L": 1.0, "mmol/L": 1e-3, "umol/L": 1e-6}
