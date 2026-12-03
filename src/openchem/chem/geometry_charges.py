"""Geometry-dependent partial charges on the stored conformer.

The registered calculator in front of `chem/charge_equilibration.py`. That
module is pure arithmetic on element symbols and coordinates; this one reads
an RDKit conformer, refuses what it cannot compute honestly, and says what
the numbers are.

**ONLY METHODS WHOSE CURRENT SHIPPING VALIDATION SCOPE IS SATISFIED ARE
OFFERED.** Bultinck 2002 part I EEM passed its pre-registered gate.
Rappé–Goddard QEq did NOT pass its original gate (O4/O5, which stay failed);
it is offered under the narrower scope of amendment A8 of
`benchmarks/charges/rappe_goddard/preregistration.md`: lambda = 1/2, the
experimental hydrogen set only, refusing non-convergence and any solution
with an active charge bound, and noting silicon as a source discrepancy.
Each method is its own stored code, so the two never share a result.

**"AS DRAWN", DEFINED.** The stored conformer's own atoms, its own explicit
hydrogens and their coordinates, and its net formal charge. It does NOT mean
each atom keeps its formal charge: EEM distributes the net charge over the
whole molecule, so a nitro group's N+ and O- or a zwitterion's two centres
come back as partial charges that only SUM to the net. No protonation is
applied: no Dimorphite, no pKa.

**ATOM IDENTITY IS CARRIED, NOT INFERRED.** The solver sees the conformer's
atoms in the conformer's order and returns `solver_to_source`; every value is
written back through it. Keys are the conformer's atom indices, as for
`atom_sasa`, which agree with the drawing's because conformer generation
appends hydrogens. That last step is the shared OPEN item "GEOMETRY per-atom
datasets assume heavy atoms come first" in Known TODOs.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import numpy as np
from rdkit import Chem

from openchem.chem import charge_equilibration as ce
from openchem.chem import open_shell_charges as osc
from openchem.chem import resonance_forms as rf
from openchem.chem import typed_eem as te
from openchem.chem.calculator_options import decimals
from openchem.chem.checkers.valence import accepted_hypervalent_atoms
from openchem.chem.geometry_analysis import NoConformerError, _require_conformer
from openchem.chem.protonation_geometry import (
    PROTONATION_SELECTION_POLICY_VERSION,
    REFUSE_AMBIGUOUS_H_IDENTITY,
    REFUSE_H_PLACEMENT,
    REFUSE_NOT_IONISATION_ONLY,
    REFUSE_PROTONATION_FAILED,
    protonate_conformer,
)
from openchem.chem.result_structure import structure_fingerprint
from openchem.domain.common import ATOM_BASIS, EXPLICIT_H, HEAVY_ATOMS, TOTAL, CacheState, Provenance, declare_total
from openchem.domain.scientific_result import PerAtomDataset

#: The dataset id, and the calculator id it is registered under -- for BOTH modes.
PROPERTY_ID = "geometry_partial_charge"
#: RETIRED 2026-09-17. The pH mode was once its own calculator with its own dataset id, so both
#: results sat side by side in Results (0.00 e and 1.00 e for one molecule, with nothing relating
#: them). It is now a parameter of `PROPERTY_ID`; one result per molecule and input, the latest run,
#: which is the rule every other calculator already follows. Kept only so stored results carrying
#: it can be recognised and dropped (`result_store.RETIRED_RESULT_IDS`).
PROPERTY_ID_AT_PH = "geometry_partial_charge_at_ph"

#: The stored method codes. Each names its parameter set and reading, not just
#: the model, so another parameterisation is another code, never a reinterpretation.
EEM_BULTINCK2002_PART1 = "eem_bultinck2002_part1"
#: Rappé–Goddard 1991 QEq, lambda = 1/2 (eq 17'), experimental hydrogen set:
#: the one QEq reading amendment A8 ships.
QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL = "qeq_rg1991_lambda_half_h_experimental"
#: Ionescu et al. 2013's E-typing Mulliken model at 6-31G*, gas phase -- one of the two of its 24
#: parameterisations that ship (`benchmarks/charges/models/ionescu_src_preregistration.md` §10).
EEM_IONESCU2013_E_MPA_631GS_GAS = "eem_ionescu2013_e_mpa_631gs_gas"
#: The same at 6-31G**. See `EEM_IONESCU2013_E_MPA_631GS_GAS`.
EEM_IONESCU2013_E_MPA_631GSS_GAS = "eem_ionescu2013_e_mpa_631gss_gas"
#: NEEMP 2016's Ccd2016 model (the CCD_gen, DE-MIN with RMSD, B3LYP/6-311G NPA file of that paper's Additional file 6): an EEM typed by element and highest bond order, fitted to
#: the NPA charges of wwPDB ligands. Its plan, checks and result are `benchmarks/charges/models/eem_second_models_preregistration.md`; the nitro and carboxylate option is
#: `benchmarks/charges/models/eem_resonance_typing_design.md`.
EEM_NEEMP2016_CCD_GEN_NPA = "eem_neemp2016_ccd_gen_npa"
#: Jiroušková 2009's Merz-Kollman EEM (B3LYP/6-31G*), typed like NEEMP's. **Offered only for molecules containing chlorine, bromine or sulfur** (2026-11-05), because that is all
#: that was shown to hold: on 40 such atoms in 26 neutral molecules it came within 0.23 e of Merz-Kollman charges computed here (mean 0.087 e), under a rule registered first
#: (`eem_second_models_preregistration.md` sections 19 and 20). Its general rule (section 13: no heavy atom over 0.5 e) FAILED, at 0.65 e on a carbon or nitrogen, and
#: stays failed: the model is not "unpaused", it is offered for the elements it was checked on, with a warning on every result.
EEM_JIROUSKOVA2009_B3LYP_MK = "eem_jirouskova2009_b3lyp_mk"
#: The typed models' ids in `typed_eem`, by stored method code.
_TYPED_MODELS = {
    EEM_NEEMP2016_CCD_GEN_NPA: te.NEEMP2016_CCD_GEN_NPA,
    EEM_JIROUSKOVA2009_B3LYP_MK: te.JIROUSKOVA2009_B3LYP_MK,
}
#: Each Ionescu code's scheme name in the paper and in `data/eem_ionescu2013.json`.
IONESCU_SCHEMES = {
    EEM_IONESCU2013_E_MPA_631GS_GAS: "E-MPA/6-31G*/gas",
    EEM_IONESCU2013_E_MPA_631GSS_GAS: "E-MPA/6-31G**/gas",
}
#: Every method offered, in combo order; EEM first and the default. Anything else raises.
#: **Ionescu's models are appended, never inserted**, so the default and every existing result's
#: identity stay what they were.
GEOMETRY_CHARGE_METHODS = (
    EEM_BULTINCK2002_PART1, QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL,
    EEM_IONESCU2013_E_MPA_631GS_GAS, EEM_IONESCU2013_E_MPA_631GSS_GAS,
    EEM_NEEMP2016_CCD_GEN_NPA, EEM_JIROUSKOVA2009_B3LYP_MK,
)
#: What each stored code is called on screen.
GEOMETRY_CHARGE_METHOD_LABELS = {
    EEM_BULTINCK2002_PART1: "EEM, Bultinck 2002",
    QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL: "QEq, Rappé–Goddard 1991",
    EEM_IONESCU2013_E_MPA_631GS_GAS: "EEM, Ionescu 2013, Mulliken 6-31G*",
    EEM_IONESCU2013_E_MPA_631GSS_GAS: "EEM, Ionescu 2013, Mulliken 6-31G**",
    EEM_NEEMP2016_CCD_GEN_NPA: "EEM, NEEMP 2016, NPA 6-311G",
    EEM_JIROUSKOVA2009_B3LYP_MK: "EEM, Jiroušková 2009, Merz-Kollman 6-31G* (Cl, Br, S only)",
}
#: The short name each refusal message speaks of.
_METHOD_SHORT = {
    EEM_BULTINCK2002_PART1: "EEM",
    QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL: "QEq",
    EEM_IONESCU2013_E_MPA_631GS_GAS: "Ionescu EEM",
    EEM_IONESCU2013_E_MPA_631GSS_GAS: "Ionescu EEM",
    EEM_NEEMP2016_CCD_GEN_NPA: "NEEMP EEM",
    EEM_JIROUSKOVA2009_B3LYP_MK: "Jiroušková EEM",
}

#: A stable identifier for how an Ionescu result was validated, persisted with every result and
#: resolved to wording by the help layer -- the same reasoning as stable method codes: an English
#: sentence stored per result would drift from the one the help shows.
IONESCU_SCOPE_ID = "ionescu2013_protein_fragment_validation_v1"
#: What `IONESCU_SCOPE_ID` means, for the help layer and the user guide.
IONESCU_VALIDATION_SCOPE = (
    "Ionescu et al. 2013's EEM, as the paper parameterised it, reproduced exactly on the protein "
    "fragments it was fitted and tested on (36 of 36 model-by-dataset rows). This application ships 2 "
    "of its 24 parameterisations: the E-typing Mulliken gas-phase models, the only two whose behaviour "
    "on other molecules was measured. On molecules unlike proteins it is an extrapolation, and it can "
    "be wrong in sign and by more than 1.5 e without any refusal firing; molecules with a sulfur bonded "
    "to oxygen are refused because every one measured was. For any molecule containing an element whose "
    "effective hardness is negative in the model, the charges are the model's unique stationary point "
    "and not an energy minimum."
)

#: What the reader shows beside every computed Ionescu result.
IONESCU_EXTRAPOLATION_NOTE = (
    "An extrapolation: Ionescu's model was validated on protein fragments, and nothing here checks "
    "whether this molecule is like one. It can be wrong in sign without refusing."
)
#: Added when an element with a negative effective hardness is present (preregistration §4).
IONESCU_SADDLE_NOTE = "These charges are the model's stationary point, not an energy minimum."

#: A stable identifier for how a NEEMP result was checked, persisted with every result and resolved to wording by the help layer.
NEEMP_SCOPE_ID = "neemp2016_ccd_gen_npa_checks_v1"
#: What `NEEMP_SCOPE_ID` means, for the help layer and the user guide. Every sentence is a measured or a stated limit, none a claim of accuracy.
NEEMP_VALIDATION_SCOPE = (
    "NEEMP 2016's Ccd2016 EEM, typed by element and highest bond order (H, C with 1 to 3, N with 1 to 3, O, F, S with 1 or 2, Cl, Br, P with 2), fitted by its authors to the B3LYP/6-311G "
    "NPA charges of wwPDB ligands whose structures were generated and not optimised. These charges are NPA-like: they are not Mulliken and not Merz-Kollman charges, and are not the "
    "charges of this application's other EEM methods. Checked here: the published parameters are reproduced exactly and the solver agrees with an independent one to 1e-12 e; "
    "the charges move by about 0.02 e on average (up to 0.1 e) between the raw and the force-field-optimised conformer; the largest charges, up to 2.7 e, are all on sulfur "
    "bonded to two oxygens or phosphorus, which have not yet been compared with a reference. Not checked: that the charges agree with NPA charges of this molecule (NPA could not be "
    "computed here). Boron, iodine, metals and trivalent phosphorus are refused."
)
#: Above this charge on an S2 or P2 atom a result carries a warning (check C7, `eem_second_models_preregistration.md` section 12).
NEEMP_OXIDISED_WARN_E = 1.5
#: What the reader shows beside every computed NEEMP result.
NEEMP_NOTE = (
    "NEEMP 2016's EEM, fitted to NPA charges of PDB ligands. NPA-like charges, not Mulliken or Merz-Kollman ones; not checked against NPA charges of this molecule; moves by about 0.02 e "
    "with the geometry; sulfur bonded to two oxygens and phosphorus can carry charges above 2 e that have not been checked."
)

#: Elements Jiroušková's model is offered for here: the only ones its check covered. A molecule with none of them is refused.
JIROUSKOVA_SCOPE_ELEMENTS = ("Cl", "Br", "S")
#: A stable identifier for how a Jiroušková result was checked, persisted with every result and resolved to wording by the help layer.
JIROUSKOVA_SCOPE_ID = "jirouskova2009_b3lyp_mk_cl_br_s_v1"
#: What `JIROUSKOVA_SCOPE_ID` means. Every number is from `eem_second_models_preregistration.md` sections 17, 19 and 20.
JIROUSKOVA_VALIDATION_SCOPE = (
    "Jiroušková et al. 2009's EEM, typed by element and highest bond order (H; C, N and O with 1 or 2; F; S with 1; Cl; Br; its zinc type is not accepted), fitted by its authors to B3LYP/6-31G* Merz-Kollman charges. "
    "Checked here against Merz-Kollman charges computed from ORCA's electrostatic potential at B3LYP/6-31G*, on conformers made like this application's: on 40 chlorine, bromine and sulfur "
    "atoms in 26 neutral molecules the mean difference was 0.087 e and the largest 0.23 e (Model N, NEEMP, on the same atoms: 0.125 e). The same model failed a general rule on 37 "
    "molecules of H, C, N, O, F, S and Cl: one carbon or nitrogen was 0.65 e off, and the carbons beside chlorine, bromine and sulfur ran up to 0.68 e (mean 0.18 e). So this method is "
    "offered only for molecules that contain chlorine, bromine or sulfur, and its charges on other atoms carry that error. Not checked: charged molecules, molecules larger than "
    "4-chloroacetanilide, iodine (refused). Sulfur bonded to oxygen or by a double bond, acetylenes and nitriles, boron, metals and several components are refused."
)
#: What the reader shows beside every computed Jiroušková result.
JIROUSKOVA_NOTE = (
    "Jiroušková 2009's EEM, fitted to Merz-Kollman charges. On chlorine, bromine and sulfur atoms it agreed with Merz-Kollman charges computed here to within 0.23 e (mean 0.09 e, 40 atoms "
    "in 26 neutral molecules). The carbons and other atoms in the same molecules were less reliable: up to 0.68 e off, 0.18 e on average. Not checked on charged molecules."
)
#: The refusal for a molecule with none of the elements the check covered.
REFUSE_OUTSIDE_MEASURED_SCOPE = "REFUSE_OUTSIDE_MEASURED_SCOPE"
#: What that refusal says.
REFUSAL_OUTSIDE_SCOPE_MESSAGE = (
    "Jiroušková's model is offered here only for molecules that contain chlorine, bromine or sulfur, the only atoms its charges were checked on. This molecule has none, "
    "so no charges are returned. The other EEM methods cover it."
)

#: A8's validation scope, verbatim. Recorded beside a QEq result as how the
#: method was validated; it is not part of what was computed.
QEQ_VALIDATION_SCOPE = (
    "This calculator implements the Rappé–Goddard 1991 QEq formulation using the λ = ½ "
    "interpretation (eq 17′) and the experimental hydrogen parameter set. It reproduces the "
    "validated benchmark subset recorded in amendment A8. The published LiH value is not a "
    "self-consistent solution of the implemented equations, and such cases are refused. The "
    "published 1991 SiH₄ value is inconsistent with the later Rappé-group implementation and is "
    "treated as a source discrepancy, not as an oracle. Results whose final solution requires an "
    "active charge bound are refused pending the O9 study."
)
#: The silicon source discrepancy (A7, A8): a limitation note, not a numerical warning.
QEQ_SILICON_NOTE = (
    "Does not reproduce the published 1991 SiH₄ hydrogen charge; Rappé-group calculations "
    "(Ramachandran et al. 1996) support the sign returned here."
)

#: A held hypervalent structure (ClF3, BrF3, ClF5, BrF5, IF7, XeF2 ...: the ones RDKit refuses) handed to a charge method other than QEq. Measured 2026-12-03
#: (`benchmarks/hypervalent/held_charges.py`): Gasteiger is undefined on every atom, the Bultinck and both Ionescu sets have no Cl, Br, I or F parameter, and the two typed
#: models (Jirouskova 2009, NEEMP 2016) have no hypervalent halogen type and would type the centre as an ordinary halogen WITHOUT refusing, returning a number that
#: describes a different bonding.
REFUSE_HELD_HYPERVALENT_METHOD = "REFUSE_HELD_HYPERVALENT_METHOD"
#: What that refusal says for a method with no parameters; `{method}` is its short name.
REFUSAL_HELD_METHOD_MESSAGE = (
    "{method} has no parameters for a hypervalent halogen or noble-gas centre (measured on ClF3, BrF3, ClF5, BrF5 and IF7), so it gives no charges for this structure. "
    "QEq (Rappé–Goddard) is the one method with parameters for every atom of these molecules; choose it to see charges, with its stated error."
)
#: What it says for the pH-dependent mode, which has no protonation state to start from on a held structure.
REFUSAL_HELD_PH_MESSAGE ="A pH-dependent charge needs a protonation state, which is not defined for this hypervalent structure. Use the as-drawn charges with QEq."
#: What QEq on a held structure carries as a finding. The numbers are `benchmarks/hypervalent/held_charges_result.txt`: the largest heavy-atom error against ORCA Hirshfeld was 0.221 e
#: (the centre of ClF5), 0.12 to 0.22 e over the five molecules, and 0.94 e against Loewdin. No QEq parameter set was published for these oxidation states, so this is an
#: observation on five molecules, not a validation; the preregistered rule passed only because its ordinary-molecule baseline was 1.24 e off (QEq on the carbon of CF4).
QEQ_HELD_HYPERVALENT_NOTE = (
    "QEq was not parameterised for a hypervalent halogen. On ClF3, BrF3, ClF5, BrF5 and IF7 its heavy-atom charges came within 0.12 to 0.22 e of ORCA Hirshfeld and 0.94 e of Loewdin, "
    "so the size depends on the reference. On ClF3, ClF5 and BrF5, which a second program (Psi4 MBIS and Loewdin) could also partition, the Cl or Br centre charge was below all four reference partitions (and the fluorines of ClF3 and ClF5 less negative): treat the centre as a lower bound. "
    "An observation on five molecules, not a validation; the carbon of CF4, an ordinary molecule, is 1.2 e off."
)

#: No 3D conformer: the resolver handed over the drawing, or a flat one.
REFUSE_NO_3D_GEOMETRY = "REFUSE_NO_3D_GEOMETRY"
#: Hydrogens implied by H counts rather than present as atoms with positions.
REFUSE_IMPLICIT_HYDROGENS = "REFUSE_IMPLICIT_HYDROGENS"
#: Hydrogen atoms present, but without finite coordinates.
REFUSE_MISSING_H_COORDINATES = "REFUSE_MISSING_H_COORDINATES"
#: QEq only: the converged final solution has an atom fixed at a charge bound.
#: The paper's bound procedure is unresolved (O9), so that domain is refused.
REFUSE_BOUND_ACTIVE = "REFUSE_BOUND_ACTIVE"
#: Ionescu only: a sulfur bonded to oxygen. Every such molecule measured -- the sulfonamides, dimethyl
#: sulfone, and the sulfoxides -- came back wrong by 0.84 to 1.75 e, several with the sign flipped, at
#: magnitudes no charge bound catches (preregistration §9-R, and sulfuric acid in §8-R).
REFUSE_OXIDISED_SULFUR = "REFUSE_OXIDISED_SULFUR"

#: What each refusal says, with {method} the method's short name. Stable,
#: because help and the user guide quote them.
REFUSAL_MESSAGES = {
    REFUSE_NO_3D_GEOMETRY: (
        "{method} needs 3D coordinates, and this molecule has no 3D conformer. "
        "Generate conformers first (Structure ▸ Generate Conformers...)."
    ),
    REFUSE_IMPLICIT_HYDROGENS: (
        "{method} needs every hydrogen as an atom with a 3D position; this conformer "
        "implies hydrogens it does not contain, and the calculator will not invent them."
    ),
    REFUSE_MISSING_H_COORDINATES: (
        "{method} requires explicit hydrogen coordinates for this stored conformer. "
        "Some hydrogen atoms have no valid position, and the calculator will not invent them."
    ),
    REFUSE_BOUND_ACTIVE: (
        "QEq's converged solution needs {atoms} held at a charge bound. How the paper's bound "
        "procedure should behave there is unresolved, so no charges are returned for this molecule."
    ),
    REFUSE_AMBIGUOUS_H_IDENTITY: (
        "At this pH a proton leaves an atom carrying several hydrogens that are not equivalent, "
        "so which of them goes is not determined by the structure. Charges are not computed rather "
        "than computed on an arbitrary choice."
    ),
    REFUSE_NOT_IONISATION_ONLY: (
        "The dominant state at this pH differs from the drawing by more than protons on its own "
        "atoms, so it is not an ionisation of this structure."
    ),
    REFUSE_H_PLACEMENT: (
        "MMFF94 could not place the hydrogens this pH adds, so no geometry was produced for them "
        "and no charges are returned."
    ),
    REFUSE_PROTONATION_FAILED: (
        "The dominant ionization state at this pH could not be determined for this structure."
    ),
    REFUSE_OXIDISED_SULFUR: (
        "This molecule has a sulfur bonded to oxygen ({atoms}). Ionescu's model was wrong on every such "
        "molecule it was checked against -- sulfonamides, sulfones and sulfoxides, by up to 1.75 e and "
        "sometimes in sign -- so no charges are returned rather than numbers that look plausible."
    ),
}
#: The table-cell form of each refusal; the full sentence is the error.
_SHORT = {
    REFUSE_NO_3D_GEOMETRY: "Needs a 3D conformer",
    REFUSE_IMPLICIT_HYDROGENS: "Hydrogens are not atoms",
    REFUSE_MISSING_H_COORDINATES: "Hydrogen positions missing",
    ce.REFUSE_ELEMENT_NOT_PARAMETERISED: "Element not parameterised",
    ce.REFUSE_OVERLAPPING_ATOMS: "Atoms overlap",
    ce.REFUSE_NOT_CONVERGED: "Did not converge",
    REFUSE_BOUND_ACTIVE: "Charge bound reached",
    REFUSE_AMBIGUOUS_H_IDENTITY: "Which hydrogen is ambiguous",
    REFUSE_NOT_IONISATION_ONLY: "Not an ionisation",
    REFUSE_H_PLACEMENT: "Hydrogen placement failed",
    REFUSE_PROTONATION_FAILED: "Protonation state unavailable",
    REFUSE_OXIDISED_SULFUR: "Sulfur bonded to oxygen",
    ce.REFUSE_CHARGE_BOUND_EXCEEDED: "Runaway charge",
    te.REFUSE_TYPE_NOT_PARAMETERISED: "Atom type not parameterised",
    te.REFUSE_BAD_BONDS: "Bonds not usable",
    te.REFUSE_RESONANCE_DEPENDENT: "Depends on how it is drawn",
    rf.REFUSE_MULTIPLE_COMPONENTS: "Several components",
    rf.REFUSE_UNPAIRED_ELECTRON: "Unpaired electron",
    rf.REFUSE_TOO_MANY_RESONANCE_FORMS: "Too many resonance forms",
    rf.REFUSE_NOT_KEKULISABLE: "Cannot be kekulised",
    REFUSE_OUTSIDE_MEASURED_SCOPE: "No Cl, Br or S",
    REFUSE_HELD_HYPERVALENT_METHOD: "QEq only on this structure",
}

#: Sigma q must equal the net charge to this. A necessary check, never evidence
#: the distribution is right: a wholly wrong one can still sum correctly.
_CONSERVATION_TOLERANCE = 1e-8

#: The structure as the conformer holds it. The default, and the mode the plain 3D calculator uses.
AS_DRAWN_MODE = "as_drawn"
#: The dominant ionization state at a pH, carried onto that conformer (the `ph_dependent` option).
AT_PH_MODE = "at_ph"
#: Every mode `compute_geometry_charges` accepts; anything else is a ValueError, never a default.
PROTONATION_MODES = (AS_DRAWN_MODE, AT_PH_MODE)
#: What the user reads for each mode; never stored.
PROTONATION_MODE_LABELS = {AS_DRAWN_MODE: "As drawn", AT_PH_MODE: "Dominant state at a pH"}

#: What "at a pH" means, written into every result computed that way.
AT_PH = (
    "The dominant ionization state at the given pH, carried onto the stored conformer: every heavy "
    "atom and every retained hydrogen keeps its coordinates exactly, and only hydrogens this "
    "calculation adds are placed (MMFF94, with every other atom fixed). Ionization states only, "
    "never tautomers."
)

#: What "as drawn" means, written into every result's provenance.
AS_DRAWN = (
    "The stored conformer's atoms, explicit hydrogens and coordinates, with its net "
    "formal charge. Per-atom formal charges are not kept: the net charge is "
    "redistributed, so only the sum equals it. No protonation is applied."
)


def _refusal(
    code: str, name: str, method: str, places: int, molecule_uuid: str,
    message: str | None = None, diagnostics: dict | None = None, property_id: str = PROPERTY_ID,
) -> PerAtomDataset:
    parameters = _plain({"refusal": code, "decimal_places": places, **(diagnostics or {})})
    return PerAtomDataset(
        property_id=property_id,
        name=name,
        units="e",
        method=method,
        molecule_uuid=molecule_uuid,
        cache_state=CacheState.FAILED,
        inapplicable=True,
        error=message or REFUSAL_MESSAGES[code].format(method=_METHOD_SHORT[method]),
        error_summary=_SHORT.get(code, "Not computed"),
        provenance=Provenance(created_by="core", method=method, parameters=parameters),
    )


def _plain(value: Any) -> Any:
    """`value` with every numpy scalar made a Python number, recursively.

    The result codec's allowlist refuses numpy types, and it should: a project
    file is emailed, and the codec is its security boundary. So the conversion
    happens HERE, at the producer. Measured 2026-09-17: QEq's `final_metrics`
    carried `dQ_H` and `dhardness_diag_H` as float64, so every QEq result was
    logged "Not saving ... unknown_type" and silently absent from the project.
    """
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    if isinstance(value, tuple):
        return tuple(_plain(v) for v in value)
    return value


#: Measured 2026-11-30 (`benchmarks/hypervalent/ACCEPTED_RESULT.md`, rule in `accepted_oracles.py`): QEq's charge on a hypervalent P or S centre ran 0.28 to 0.95 e ABOVE ORCA Hirshfeld (P in PF5 1.637 against 0.687,
#: P in PCl5 1.017 against 0.394, S in SF6 1.059 against 0.692, S in SF4 0.871 against 0.589); the Loewdin sensitivity row did not fail, so the size depends on the reference. A warning, not a refusal (owner's choice).
QEQ_HYPERVALENT_NOTE = (
    "QEq overestimates the charge on a hypervalent {elements} centre: 0.28 to 0.95 e above ORCA Hirshfeld on PF5, PCl5, SF6 and SF4 (the Loewdin reference disagrees, so the size depends on the reference). "
    "Treat the {elements} charge as an upper bound, not a value."
)


def qeq_hypervalent_centres(mol: Chem.Mol) -> list[str]:
    """Symbols of P or S atoms that are hypervalent in the measured sense: five or more neighbours, or four neighbours that are all halogens (PF5, PCl5, SF6, SF4). Sorted, empty when none."""
    found = set()
    for atom in mol.GetAtoms():
        if atom.GetSymbol() not in ("P", "S"):
            continue
        neighbours = [n.GetSymbol() for n in atom.GetNeighbors()]
        if len(neighbours) >= 5 or (len(neighbours) == 4 and all(n in ("F", "Cl", "Br", "I") for n in neighbours)):
            found.add(atom.GetSymbol())
    return sorted(found)


def qeq_hypervalent_note(mol: Chem.Mol) -> str:
    """The warning for QEq on a hypervalent P or S centre, else ''."""
    elements = qeq_hypervalent_centres(mol)
    return QEQ_HYPERVALENT_NOTE.format(elements="/".join(elements)) if elements else ""


def compute_geometry_charges(mol: Chem.Mol, molecule_uuid: str, parameters: dict[str, Any] | None = None) -> PerAtomDataset:
    """Partial charges from the conformer's own coordinates.

    `mol` is the ONE resolved snapshot the descriptor service hands every
    calculator: coordinates, atom order, the charges and the dataset all come
    from it, and nothing here reads the live molecule model.
    """
    parameters = parameters or {}
    places = decimals(parameters)
    method = str(parameters.get("method", EEM_BULTINCK2002_PART1))
    if method not in GEOMETRY_CHARGE_METHODS:
        raise ValueError(f"Unknown geometry charge method {method!r}; expected one of {GEOMETRY_CHARGE_METHODS}")
    include_hydrogens = bool(parameters.get("include_hydrogens", False))
    # Only the NEEMP method has an atom whose type can depend on how the structure is drawn; the others ignore this and do not record it. Checked always: a wrong code is a bug, not a default.
    resonance = str(parameters.get("resonance", te.RESONANCE_AVERAGED))
    if resonance not in te.RESONANCE_VALUES:
        raise ValueError(f"Unknown resonance option {resonance!r}; expected one of {te.RESONANCE_VALUES}")
    # `ph_dependent` is the registered, user-facing switch; `protonation` is the internal mode it
    # selects, still accepted so a caller can name the mode directly.
    mode = str(parameters.get("protonation", AT_PH_MODE if parameters.get("ph_dependent") else AS_DRAWN_MODE))
    property_id = PROPERTY_ID
    if mode not in PROTONATION_MODES:
        raise ValueError(f"Unknown protonation mode {mode!r}; expected one of {PROTONATION_MODES}")
    ph = float(parameters.get("pH", 7.4))
    label = GEOMETRY_CHARGE_METHOD_LABELS[method]
    name = f"Partial Charge ({label}, 3D){' incl. H' if include_hydrogens else ''}"
    if mode == AT_PH_MODE:  # the pH is part of what was computed, so it is part of what it is called
        name = f"Partial Charge ({label}, 3D, pH {ph:g}){' incl. H' if include_hydrogens else ''}"

    def refuse(code: str, message: str | None = None, diagnostics: dict | None = None) -> PerAtomDataset:
        return _refusal(code, name, method, places, molecule_uuid, message, diagnostics, property_id)

    # A model that failed the radical measurement (`open_shell_charges`) gives no charges for an open-shell structure; the typed models refuse it themselves below. The same code as theirs.
    open_shell = osc.open_shell_charge_refusal(mol, method, label)
    if open_shell:
        return refuse(rf.REFUSE_UNPAIRED_ELECTRON, open_shell)

    # A structure RDKit refuses (held by the application's own path): QEq is the only method with parameters for it, and nothing here may type its centre as an ordinary halogen.
    held = bool(accepted_hypervalent_atoms(mol))
    if held and method != QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL:
        return refuse(REFUSE_HELD_HYPERVALENT_METHOD, REFUSAL_HELD_METHOD_MESSAGE.format(method=_METHOD_SHORT[method]))
    if held and mode == AT_PH_MODE:
        return refuse(REFUSE_HELD_HYPERVALENT_METHOD, REFUSAL_HELD_PH_MESSAGE)

    try:
        conformer = _require_conformer(mol)
    except NoConformerError:
        return refuse(REFUSE_NO_3D_GEOMETRY)
    if not held and any(atom.GetTotalNumHs() > 0 for atom in mol.GetAtoms()):  # an unsanitised Mol has no implicit-hydrogen cache; a held structure is built with explicit atoms
        return refuse(REFUSE_IMPLICIT_HYDROGENS)

    # The state change comes FIRST, because everything below reads coordinates and the net charge,
    # and at a pH both belong to the protonated structure rather than the drawn one.
    species, protonation = AS_DRAWN, {"protonation": AS_DRAWN_MODE}
    if mode == AT_PH_MODE:
        state = protonate_conformer(mol, ph)
        if state.refusal:
            return refuse(state.refusal, state.message)
        mol = state.mol
        conformer = mol.GetConformer()
        species = AT_PH
        protonation = {
            "protonation": AT_PH_MODE,
            "pH": ph,
            "state_id": state.state_id,
            "state_changed": state.changed,
            "site_changes": [
                {"atom": c.heavy_atom, "removed_hydrogen": c.removed_hydrogen,
                 "delta_h": c.delta_h, "delta_formal_charge": c.delta_charge}
                for c in state.site_changes
            ],
            "source_heavy_map": [list(pair) for pair in state.source_heavy_map],
            "placed_hydrogens": list(state.placed_hydrogens),
            "recorded_hydrogen_choices": [list(pair) for pair in state.recorded_choices],
            "selection_policy_version": PROTONATION_SELECTION_POLICY_VERSION,
            "tautomers": "not enumerated (ropp2019: Dimorphite-DL computes ionization states only)",
        }
    # From here `mol` is the structure every number below is computed from -- the selected
    # microspecies, or the input as drawn -- and the result records exactly it, as a molblock string
    # written after the solve, so nothing that later edits a molecule can change what was recorded.
    positions = np.array(conformer.GetPositions(), dtype=float)
    elements = [atom.GetSymbol() for atom in mol.GetAtoms()]
    finite = np.all(np.isfinite(positions), axis=1)
    if not np.all(finite):
        if any(not finite[i] and elements[i] == "H" for i in range(len(elements))):
            return refuse(REFUSE_MISSING_H_COORDINATES)
        return refuse(REFUSE_NO_3D_GEOMETRY)

    net_charge = float(Chem.GetFormalCharge(mol))
    if method == QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL:
        result = ce.qeq_charges(elements, positions, net_charge, hydrogen="experimental", readings=ce.ADOPTED)
        if result.status == ce.REFUSE_NOT_CONVERGED:
            return refuse(result.status, result.message, {
                "iterations": result.iterations,
                "final_metrics": dict(result.final_metrics),
                "trace_class": result.trace_class,
                "ever_clamped": result.ever_clamped,
            })
        if result.status != "converged":
            return refuse(result.status, result.message)
        if result.final_active_atoms:
            # The refusal is decided on the FINAL active set alone (A8): a
            # trajectory that touched a bound and left it is a valid result.
            active = [
                {"atom": result.solver_to_source[i], "element": elements[i], "bound": bound, "final_charge": float(result.charges[i])}
                for i, bound in sorted(result.final_active_atoms.items())
            ]
            atoms = ", ".join(f"{a['element']}{a['atom']}" for a in active)
            return refuse(REFUSE_BOUND_ACTIVE, REFUSAL_MESSAGES[REFUSE_BOUND_ACTIVE].format(atoms=atoms), {
                "final_active_atoms": active,
                "iterations": result.iterations,
                "ever_clamped": result.ever_clamped,
            })
    elif method in IONESCU_SCHEMES:
        # Refused BEFORE any solve, from the bonds, because this is a failure no charge magnitude
        # reveals: the wrong answers came back at ordinary sizes (preregistration §9-R).
        oxidised = sorted(
            atom.GetIdx() for atom in mol.GetAtoms()
            if atom.GetSymbol() == "S" and any(n.GetSymbol() == "O" for n in atom.GetNeighbors())
        )
        if oxidised:
            atoms = ", ".join(f"S{i}" for i in oxidised)
            return refuse(REFUSE_OXIDISED_SULFUR, REFUSAL_MESSAGES[REFUSE_OXIDISED_SULFUR].format(atoms=atoms),
                          {"oxidised_sulfur_atoms": oxidised})
        result = ce.ionescu_charges(elements, positions, IONESCU_SCHEMES[method], net_charge)
        if result.status != "converged":
            return refuse(result.status, result.message)
    elif method in _TYPED_MODELS:
        if method == EEM_JIROUSKOVA2009_B3LYP_MK and not any(e in JIROUSKOVA_SCOPE_ELEMENTS for e in elements):
            # Before any solve: this model was checked on these elements only, and its general rule failed (see `EEM_JIROUSKOVA2009_B3LYP_MK`).
            return refuse(REFUSE_OUTSIDE_MEASURED_SCOPE, REFUSAL_OUTSIDE_SCOPE_MESSAGE, {"scope_elements": list(JIROUSKOVA_SCOPE_ELEMENTS)})
        # The conformer is handed over whole: the typed solver reads its bonds (kekulised), finds the resonance forms and refuses what it cannot type, each by name.
        typed = rf.typed_eem_for_molecule(mol, _TYPED_MODELS[method], resonance=resonance)
        if typed.status != "converged":
            return refuse(typed.status, typed.message, {"resonance": resonance, "atom_types": list(typed.atom_types), "variable_atoms": list(typed.variable_atoms), "alternative": typed.alternative})
        result = SimpleNamespace(charges=typed.charges, solver_to_source=list(range(len(elements))), status="converged")
    else:
        result = ce.eem_charges(elements, positions, net_charge)
        if result.status != "converged":
            return refuse(result.status, result.message)

    own = {result.solver_to_source[k]: float(result.charges[k]) for k in range(len(elements))}
    every_atom = sum(own.values())
    if abs(every_atom - net_charge) > _CONSERVATION_TOLERANCE:
        raise ValueError(f"{_METHOD_SHORT[method]} charges sum to {every_atom:+.10f} on a conformer of net charge {net_charge:+.0f}")

    if include_hydrogens:
        values: dict[int, float] = {}
        for atom in mol.GetAtoms():
            index = atom.GetIdx()
            heavy_neighbours = [n.GetIdx() for n in atom.GetNeighbors() if n.GetAtomicNum() != 1]
            if atom.GetAtomicNum() == 1 and heavy_neighbours:
                continue
            values[index] = own[index]
        for atom in mol.GetAtoms():
            if atom.GetAtomicNum() != 1:
                continue
            heavy_neighbours = [n.GetIdx() for n in atom.GetNeighbors() if n.GetAtomicNum() != 1]
            if heavy_neighbours:
                values[heavy_neighbours[0]] += own[atom.GetIdx()]
        basis = EXPLICIT_H if any(mol.GetAtomWithIdx(i).GetAtomicNum() == 1 for i in values) else HEAVY_ATOMS
        if abs(sum(values.values()) - net_charge) > _CONSERVATION_TOLERANCE:
            raise ValueError("Folding hydrogens onto their neighbours lost or doubled a charge")
    else:
        values = own
        basis = EXPLICIT_H if any(e == "H" for e in elements) else HEAVY_ATOMS

    if method == QEQ_RG1991_LAMBDA_HALF_H_EXPERIMENTAL:
        computed = {
            "parameter_set": "rappe_1991_table_I",
            "hydrogen_parameter_set": "experimental",
            "zeta_parameterization": "rappe_1991_eq17_prime_lambda_half",
            "lambda": 0.5,
            "zeta_h_in_pairs": ce.ADOPTED.zeta_h_in_pairs,
            "hydrogen_self_term": ce.ADOPTED.hydrogen_self_term,
            "integral_model": "ns_slater_exact",
            "source": "rappe1991 (J. Phys. Chem. 1991, 95, 3358; doi:10.1021/j100161a070)",
            "hartree_ev": ce.HARTREE_EV,
            "bohr_angstrom": ce.QEQ_BOHR_ANGSTROM,
            "iterations": result.iterations,
            "final_metrics": dict(result.final_metrics),
            "bound_passes_max": result.bound_passes_max,
            "ever_clamped": result.ever_clamped,
            "validation": {"amendment": "A8", "scope": QEQ_VALIDATION_SCOPE},
        }
        if "Si" in elements:
            computed["source_discrepancy"] = QEQ_SILICON_NOTE
        open_shell_note = osc.open_shell_charge_note(mol, method)
        if open_shell_note:
            computed["open_shell_note"] = open_shell_note
        hypervalent_note = qeq_hypervalent_note(mol)
        if hypervalent_note:
            computed["hypervalent_note"] = hypervalent_note
        if held:
            computed["held_hypervalent_note"] = QEQ_HELD_HYPERVALENT_NOTE
            computed["summary"] = QEQ_HELD_HYPERVALENT_NOTE
    elif method in IONESCU_SCHEMES:
        scheme = IONESCU_SCHEMES[method]
        model = ce.ionescu_parameters()[scheme]
        stationary = ce.ionescu_stationary_point(elements, scheme)
        computed = {
            "parameter_set": f"ionescu_2013_table_S1_{scheme}",
            "scheme": scheme,
            "source": "ionescu2013 (J. Chem. Inf. Model. 2013, 53, 2548; doi:10.1021/ci400448n)",
            "equation_convention": "ionescu2013_eqs_3_4_kappa_over_r_angstrom",
            "kappa": model["kappa"],
            "units": "the paper's own; not eV, and not established here",
            "parameter_checksum": ce.payload_checksum(model),
            "equalized_electronegativity_paper_units": result.equalized_electronegativity_paper_units,
            # Exact, not estimated: preregistration §4 checked it on 1644 solves.
            "stationary_point": stationary,
            # No detector can say "this is a protein fragment" (§10.4 option A is deferred), so every
            # computed result is labelled an extrapolation rather than claiming a domain it cannot test.
            "applicability": "extrapolation",
            "charge_bound": ce.IONESCU_CHARGE_BOUND,
            # The reader's "Finding" row: the one channel a provenance field reaches the screen by, so
            # the extrapolation is read beside the numbers rather than only stored with them.
            "summary": IONESCU_EXTRAPOLATION_NOTE + (f" {IONESCU_SADDLE_NOTE}" if stationary == "saddle" else ""),
            "validation": {"preregistration": "benchmarks/charges/models/ionescu_src_preregistration.md",
                           "scope_id": IONESCU_SCOPE_ID},
        }
    elif method == EEM_JIROUSKOVA2009_B3LYP_MK:
        entry = te.parameters()[te.JIROUSKOVA2009_B3LYP_MK]
        notes = [JIROUSKOVA_NOTE]
        if net_charge != 0:
            notes.append("This molecule is charged; the check was made on neutral molecules only.")
        if typed.claim:
            notes.append(typed.claim)
        notes.extend(typed.warnings)
        computed = {
            "parameter_set": "jirouskova_2009_table_2_b3lyp_631gs_mk",
            "scheme": entry["scheme"],
            "source": "jirouskova2009 (J. Comput. Chem. 2009, 30, 1174-1178)",
            "equation_convention": "typed_eem_B_diagonal_kappa_over_r_angstrom_A_B_pauling_units",
            "kappa": entry["kappa"],
            "units": "the paper's own (A and B in Pauling units); r in angstrom",
            "parameter_fixture_sha256": entry["fixture_sha256"],
            "atom_types": list(typed.atom_types),
            "resonance": typed.resonance,
            "resonance_variable_atoms": list(typed.variable_atoms),
            "resonance_forms_averaged": typed.forms_used,
            "equalized_electronegativity_paper_units": typed.equalized_electronegativity,
            "applicability": "measured on chlorine, bromine and sulfur only",
            "scope_elements": list(JIROUSKOVA_SCOPE_ELEMENTS),
            "summary": " ".join(notes),
            "validation": {"preregistration": "benchmarks/charges/models/eem_second_models_preregistration.md", "scope_id": JIROUSKOVA_SCOPE_ID},
        }
    elif method == EEM_NEEMP2016_CCD_GEN_NPA:
        entry = te.parameters()[te.NEEMP2016_CCD_GEN_NPA]
        notes = [NEEMP_NOTE]
        if typed.claim:
            notes.append(typed.claim)
        notes.extend(typed.warnings)
        # C7 (run 2026-10-31): against CHELPG and Loewdin charges at B3LYP/6-31G*, the S2 and P2 charges of this model were over 0.5 e too high in 9 of 10 and 4 of 4
        # molecules. The references are not NPA, so this is a warning on the atom and not a refusal.
        big = [i for i, t in enumerate(typed.atom_types) if t in ("S2", "P2") and abs(typed.charges[i]) > NEEMP_OXIDISED_WARN_E]
        if big:
            notes.append(f"Atom(s) {', '.join(str(i) for i in big)} (sulfur bonded to two oxygens, or phosphorus) carry more than {NEEMP_OXIDISED_WARN_E} e; "
                         "in the check against CHELPG and Loewdin charges this model ran about 1 e higher on such atoms. Treat them as unreliable.")
        computed = {
            "parameter_set": "neemp_2016_ccd2016_ccd_gen_de_rmsd_b3lyp_6311g_npa",
            "scheme": entry["scheme"],
            "source": "neemp2016 (J. Cheminform. 2016, 8, 57; doi:10.1186/s13321-016-0171-1)",
            "equation_convention": "neemp_eem_B_diagonal_kappa_over_r_angstrom_A_B_pauling_units",
            "kappa": entry["kappa"],
            "units": "the paper's own (A and B in Pauling units); r in angstrom",
            "parameter_fixture_sha256": entry["fixture_sha256"],
            "atom_types": list(typed.atom_types),
            "resonance": typed.resonance,
            "resonance_variable_atoms": list(typed.variable_atoms),
            "resonance_forms_averaged": typed.forms_used,
            "equalized_electronegativity_paper_units": typed.equalized_electronegativity,
            "applicability": "extrapolation",
            "summary": " ".join(notes),
            "validation": {"preregistration": "benchmarks/charges/models/eem_second_models_preregistration.md", "scope_id": NEEMP_SCOPE_ID},
        }
    else:
        computed = {
            "parameter_set": "bultinck_2002_part_I_table_1",
            "source": "bultinck2002a (J. Phys. Chem. A 2002, 106, 7887; doi:10.1021/jp0205463)",
            "equation_convention": ce.EEM_EQUATION_CONVENTION,
            "kappa": "1 hartree bohr",
            "hartree_ev": ce.HARTREE_EV,
            "bohr_angstrom": ce.EEM_BOHR_ANGSTROM,
            "equalized_electronegativity_ev": result.equalized_electronegativity_ev,
        }
    structure_molblock = Chem.MolToMolBlock(mol)
    fingerprint = structure_fingerprint(structure_molblock)
    atom_count = mol.GetNumAtoms()
    if any(not 0 <= index < atom_count for index in values):
        raise ValueError("A charge is keyed to an atom the computed structure does not have")
    return PerAtomDataset(
        property_id=property_id,
        name=name,
        units="e",
        method=method,
        molecule_uuid=molecule_uuid,
        values=values,
        structure_molblock=structure_molblock,
        structure_fingerprint=fingerprint,
        provenance=Provenance(
            created_by="core",
            method=method,
            parameters=_plain({
                "method": method,
                **computed,
                "species": species,
                **protonation,
                # Preregistration (benchmarks/charges/protonation) section 3: what was EVALUATED, kept
                # apart from what was requested. Registered there and, until 2026-09-17, never written.
                "effective_structure_fingerprint": fingerprint,
                "net_charge": net_charge,
                "include_hydrogens": include_hydrogens,
                "hydrogen_aggregation": "folded" if include_hydrogens else "separate",
                "solver_to_source": list(result.solver_to_source),
                "decimal_places": places,
                **({"not_applied": "protonation at a pH"} if mode == AS_DRAWN_MODE else {}),
                ATOM_BASIS: basis,
                TOTAL: declare_total(every_atom, "Net calculated charge", units="e", basis=basis),
            }),
        ),
    )
