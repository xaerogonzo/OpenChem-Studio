"""What a reaction row's structure says: formula, molar mass, elements, charge.

The whole drawn structure counts, so a salt or hydrate is weighed as drawn
(all its pieces), which the formula shows. The molar mass is the average one
(`Descriptors.MolWt`), the value reports give, never the exact mass.
"""

from __future__ import annotations

from collections import Counter

from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

from openchem.chem.engine import ChemistryEngine, InvalidStructureError
from openchem.domain.reaction import ReactionModel
from openchem.domain.reaction_math import ReactionResult, RowProperties, evaluate


def describe(engine: ChemistryEngine, smiles: str) -> RowProperties:
    try:
        mol = engine.mol_from_smiles(smiles)
    except InvalidStructureError as error:
        return RowProperties(problem=str(error))
    if mol.GetNumAtoms() == 0:
        return RowProperties(problem="the structure has no atoms")
    if any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms()):
        return RowProperties(problem="a structure with an unspecified atom (*) has no molar mass")
    return RowProperties(
        formula=rdMolDescriptors.CalcMolFormula(mol),
        molar_mass=Descriptors.MolWt(mol),
        elements=dict(Counter(atom.GetSymbol() for atom in Chem.AddHs(mol).GetAtoms())),
        charge=Chem.GetFormalCharge(mol),
    )


def evaluate_reaction(engine: ChemistryEngine, reaction: ReactionModel) -> ReactionResult:
    """The whole table worked out from what is stored."""
    return evaluate(reaction, [describe(engine, row.smiles) if row.smiles.strip() else None for row in reaction.rows])
