"""Which calculators run in a sidecar interpreter, and how one is bound to them.

The sidecar calculators (pKa and its relatives, ADMET, solubility's two baselines) take
the path of a Python interpreter that has the model installed. `CalculatorRegistry.compute`
passes a calculator only `(mol, molecule_uuid, parameters)`, and `chem/` must not read the
application's settings, so whoever builds a registry binds the path in at registration.
There are two such callers: the composition root (`bootstrap`, which reads the person's
settings per call, so reconfiguring takes effect without a restart) and the command line
(`openchem-cli --interpreter`, which is handed the paths on its command line and never
opens the settings store). They share this table and this wrapper, so a calculator cannot
be a sidecar calculator in one and not the other.
"""

from __future__ import annotations

import dataclasses
import functools
from collections.abc import Callable

from openchem.chem.admet_providers import ADMET_PYTHON_SETTING
from openchem.chem.pka_providers import PKASOLVER_PYTHON_SETTING
from openchem.domain.calculator import CalculatorDefinition, RegistryExecution

#: Three sidecars of two kinds, each with its own interpreter, so this maps a calculator to
#: the setting holding ITS interpreter rather than branching per sidecar. A dict VALUE names
#: one keyword argument each, for the calculators that need more than one sidecar:
#: solubility's pKa comes from pkasolver while its optional AqSolDB baseline comes from the
#: ADMET environment, and either can be configured without the other. A plain string means
#: the keyword `interpreter_path`.
CALCULATOR_INTERPRETER_SETTING: dict[str, str | dict[str, str]] = {
    # pkasolver
    "pka": PKASOLVER_PYTHON_SETTING,
    "ionisable_sites": PKASOLVER_PYTHON_SETTING,
    "logd": PKASOLVER_PYTHON_SETTING,
    "pka_microspecies": PKASOLVER_PYTHON_SETTING,
    "isoelectric_point": PKASOLVER_PYTHON_SETTING,
    "cns_mpo": PKASOLVER_PYTHON_SETTING,
    "bbb_descriptors": PKASOLVER_PYTHON_SETTING,
    # For its ionization-model cross-check only: the charges are computed on
    # Dimorphite-DL's species with or without it.
    "gasteiger_charge_at_ph": PKASOLVER_PYTHON_SETTING,
    # ADMET-AI (hERG / CYP / Ames)
    "admet_ml": ADMET_PYTHON_SETTING,
    # Both, independently.
    "solubility": {
        "interpreter_path": PKASOLVER_PYTHON_SETTING,
        "admet_interpreter_path": ADMET_PYTHON_SETTING,
    },
}

#: The sidecars by the short name a person types, each to the setting it stands for.
SIDECAR_SETTINGS: dict[str, str] = {
    "pkasolver": PKASOLVER_PYTHON_SETTING,
    "admet": ADMET_PYTHON_SETTING,
}


def bind_interpreters(
    definition: CalculatorDefinition, read: Callable[[str], str]
) -> CalculatorDefinition:
    """`definition` with its sidecar interpreter paths bound, or untouched if it has none.

    `read(setting_key)` is called on EVERY compute, not once, so a path that changes
    between calls is honoured.

    **`functools.wraps` IS LOAD-BEARING, NOT TIDINESS.** A bare closure keeps none of the
    wrapped function's metadata, so every sidecar-backed calculator presented itself as a
    nameless `compute` with no docstring and NO RETURN ANNOTATION. Measured when the
    calculator reference was generated: 12 of 59 calculators could not say what they
    produce, and 9 of those 12 had an annotation all along.
    """
    setting_key = CALCULATOR_INTERPRETER_SETTING.get(definition.calculator_id)
    if setting_key is None:
        return definition
    keys = {"interpreter_path": setting_key} if isinstance(setting_key, str) else dict(setting_key)
    inner = definition.execution.compute

    @functools.wraps(inner)
    def compute(mol, molecule_uuid, parameters, _inner=inner, _keys=keys):
        paths = {name: read(key) for name, key in _keys.items()}
        return _inner(mol, molecule_uuid, parameters, **paths)

    return dataclasses.replace(definition, execution=RegistryExecution(compute=compute))
