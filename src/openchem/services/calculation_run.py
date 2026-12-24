"""The steps of one registered calculator's run, with no Qt and no events.

`descriptor_service._CalculationTask` (the application) and `cli.calculation` (the
command line) used to carry two copies of these steps, kept equal by a parity test.
The copies had already drifted: the command line never asked for the hypervalent
allowance and never applied the non-finite guard, so it could print a NaN or refuse a
structure the application computes. There is one copy now; each caller wraps it in
what is its own (events and the result store for the task, an envelope for the CLI).

The run reads `calculation_input` and `fingerprint` from the object rather than from a
return value on purpose: the task publishes a FAILURE stamped with the fingerprint of
the structure it was working on, so the values must survive an exception raised after
they are set.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Any

from openchem.chem.calculation_input import (
    HYPERVALENT_VERIFIED_CALCULATORS,
    INPUT_PREFIX,
    geometry_provenance,
    input_fingerprint,
    recordable_parameters,
    resolve_calculation_input,
)
from openchem.chem.engine import ChemistryEngine
from openchem.domain.calculator import DRAWING
from openchem.domain.finite_guard import refusal_for
from openchem.domain.molecule import MoleculeModel
from openchem.domain.report import StructureReport
from openchem.services.calculator_registry import CalculatorRegistry

logger = logging.getLogger(__name__)


class UnknownCalculator(LookupError):
    """The registry has no calculator of that id."""


def with_geometry_provenance(
    result, model: MoleculeModel, calculation_input: str, parameters: dict | None = None,
    geometry: dict | None = None,
):
    """`result` with which-geometry-was-used merged into its provenance.

    `parameters` records WHAT IT WAS RUN WITH, under the same prefix and for the same
    reason the geometry keys are here: the calculator knows what it computed, and only
    this layer knows what it was asked for. Without it a result cannot be replayed --
    anything recomputing it (the 3D overlay, for the conformer actually on screen)
    would use today's defaults and quietly produce a different calculation under the
    original's name. See `recordable_parameters` for why unpersistable values are
    dropped rather than stringified.

    THE KEYS DO NOT COLLIDE BY CONSTRUCTION -- `geometry_provenance` prefixes all of
    its own (see `INPUT_PREFIX`), because this layer records what a calculator was
    HANDED while the calculator records what it DID, and the two want the same words.
    Two really did collide before the prefix: `steric_analysis.geometry_source` and
    `molecular_dynamics.force_field`. The calculator still wins on any collision that
    somehow remains, but that is a safety net rather than the mechanism, and
    `test_no_calculator_provenance_key_collides_with_the_routing_layer` fails if it
    ever becomes load-bearing again.

    A result whose provenance cannot be replaced (no `provenance` field, or a shape
    that will not take it) is returned untouched -- recording where a number came from
    must never be able to lose the number.
    """
    provenance = getattr(result, "provenance", None)
    if provenance is None:
        return result
    try:
        merged = dict(geometry if geometry is not None else geometry_provenance(model, calculation_input))
        merged[f"{INPUT_PREFIX}parameters"] = recordable_parameters(parameters)
        merged.update(provenance.parameters)
        return replace(result, provenance=replace(provenance, parameters=merged))
    except Exception:
        logger.exception("Could not record geometry provenance for %s", model.uuid)
        return result


def with_structure_version(result, structure_version_of: Callable[[str], int] | None):
    """`result` stamped with the structure revision it describes.

    **REPORT-LEVEL, NEVER PER FACT.** A fact belongs to a report and a report belongs
    to one revision of one molecule; making every fact independently responsible for
    molecule-version state would be dozens of copies of one number, all of which have
    to agree. Only a `StructureReport` has the field -- a per-atom dataset, a spectrum
    and a pH curve do not -- so anything else is returned untouched.

    A calculator that set the version ITSELF is left alone: it knows what it computed,
    and this only knows what the checker's counter said when the result came back.
    Never lose a result over its metadata.
    """
    if structure_version_of is None or not isinstance(result, StructureReport):
        return result
    if result.structure_version:
        return result
    try:
        return replace(result, structure_version=int(structure_version_of(result.molecule_uuid)))
    except Exception:
        logger.exception("Could not record the structure version for %s", result.molecule_uuid)
        return result


@dataclass
class CalculationRun:
    """One calculator on one molecule: resolve its input, compute, stamp the result."""

    registry: CalculatorRegistry
    engine: ChemistryEngine
    model: MoleculeModel
    calculator_id: str
    parameters: dict[str, Any]
    #: The editor's revision counter. A one-shot run (the command line) has none.
    structure_version_of: Callable[[str], int] | None = None
    #: Set as soon as each is known, so a caller can still read them after `execute`
    #: raised (a refusal is as bound to its structure as a result).
    calculation_input: str = DRAWING
    fingerprint: str = ""

    def execute(self):
        """The stamped result. Raises `UnknownCalculator`, `CalculationRefusal` (a decline,
        not a crash) or whatever a calculator raised; never publishes or records."""
        definition = self.registry.get(self.calculator_id)
        if definition is None:
            raise UnknownCalculator(self.calculator_id)
        self.calculation_input = definition.calculation_input
        # THE GAP THIS CLOSES: every registered calculator once ran on the 2D DRAWING,
        # so Properties reported "The available conformer is 2D" while the 3D viewer
        # showed "Conformer 3/3". Only calculators that DECLARE they want geometry get
        # it, resolved WITH its fingerprint so the result is recorded against exactly
        # the input it was computed on.
        self.fingerprint = input_fingerprint(self.engine, self.model, DRAWING)
        resolved = resolve_calculation_input(
            self.engine, self.model, definition.calculation_input,
            # A held hypervalent structure reaches ONLY the calculators verified on one
            # (`HYPERVALENT_VERIFIED_CALCULATORS`); every other one gets the refusal.
            allow_hypervalent=self.calculator_id in HYPERVALENT_VERIFIED_CALCULATORS,
        )
        self.fingerprint = resolved.fingerprint
        mol = resolved.mol
        # WHICH CONFORMER, READ WITH THE RESOLUTION, NOT AFTER THE RUN: a conformer
        # search finishing mid-run must not file the result under the NEW conformer's
        # id beside the OLD one's fingerprint.
        geometry = geometry_provenance(self.model, definition.calculation_input)
        result = self.registry.compute(self.calculator_id, mol, self.model.uuid, self.parameters)
        # NO NON-FINITE NUMBER IS PUBLISHED (WP1): NaN or infinity means no parameters
        # for part of this structure; that is the calculator's limit, stated.
        not_finite = refusal_for(
            result, self.calculator_id, lambda index: mol.GetAtomWithIdx(index).GetSymbol()
        )
        if not_finite is not None:
            raise not_finite
        # Which geometry produced this, and which structure it describes, are recorded
        # on the way out: a calculator is handed a molecule and knows neither.
        result = with_geometry_provenance(
            result, self.model, definition.calculation_input, self.parameters, geometry=geometry
        )
        return with_structure_version(result, self.structure_version_of)
