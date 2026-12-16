"""Check ChatGPT (or other) template drafts: parse, stereo, duplicates.

    python tools/template_draft_check.py exclude
    python tools/template_draft_check.py check path.json
    python tools/template_draft_check.py check path.json --pubchem-key

Drafts are research JSON. This does not write shipped catalogs.
PubChem is asked by InChIKey only, never by name.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SHIPPED_DIR = ROOT / "src" / "openchem" / "chem" / "data" / "structure_templates"

#: Tokens in a display name that mean the SMILES must carry stereo.
#: Parentheses match CIP labels such as (R), (S), or (1R,4R) — not any
#: letter r/s inside a substituent name ((4-chlorophenyl), (propyl)).
_STEREO_IN_NAME = re.compile(
    r"(?ix)"
    r"\b(?:cis|trans|endo|exo|syn|anti|anomer)\b"
    r"|[αβ]\b"
    r"|\b(?:alpha|beta)-"
    r"|\b[LD]-"
    r"|\((?:[0-9]+)?[RS](?:\s*,\s*[0-9]*[RS])*\)"
)

_STEREO_IN_SMILES = re.compile(r"[@/\\]")


def name_implies_stereo(name: str) -> bool:
    """True when the English (or IUPAC-ish) name claims a stereoisomer."""
    return bool(_STEREO_IN_NAME.search(name or ""))


def smiles_has_stereo(smiles: str) -> bool:
    """True when the SMILES writes tetrahedral or double-bond stereo."""
    return bool(_STEREO_IN_SMILES.search(smiles or ""))


def load_shipped_index() -> dict[str, Any]:
    """Shipped stems, names, and InChIKeys. Complete-molecule and fragment maps stay separate."""
    from openchem.chem.engine import ChemistryEngine
    from openchem.chem.fragment_fuse import dummy_canonical_smiles, hydrogen_capped_inchikey
    from openchem.domain.structure_template import SHIPPED_FRAGMENT_CATEGORY_IDS, parse_kind, TemplateKind

    engine = ChemistryEngine()
    stems: list[dict[str, str]] = []
    complete_keys: dict[str, str] = {}
    fragment_hcaps: dict[str, str] = {}
    fragment_dummies: dict[str, str] = {}
    complete_ids: set[str] = set()
    fragment_ids: set[str] = set()
    complete_names: set[str] = set()
    fragment_names: set[str] = set()
    for path in sorted(SHIPPED_DIR.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        category = raw["id"]
        file_kind = parse_kind(raw.get("kind"))
        if category in SHIPPED_FRAGMENT_CATEGORY_IDS:
            file_kind = TemplateKind.FRAGMENT
        for entry in raw.get("entries") or []:
            eid = entry["id"]
            stem = eid.split(".", 1)[1] if "." in eid else eid
            name = entry["name"]
            smiles = entry.get("smiles") or ""
            molblock = entry.get("molblock") or ""
            record = {
                "id": stem,
                "shipped_id": eid,
                "name": name,
                "category_id": category,
                "inchikey": "",
                "dummy_smiles": "",
                "kind": file_kind.value,
            }
            if file_kind is TemplateKind.FRAGMENT:
                fragment_ids.add(stem)
                fragment_names.add(name.casefold())
                if smiles or molblock:
                    record["dummy_smiles"] = dummy_canonical_smiles(
                        smiles=smiles or None, molblock=molblock or None, engine=engine
                    )
                    fragment_dummies[record["dummy_smiles"]] = eid
                    record["inchikey"] = hydrogen_capped_inchikey(
                        smiles=smiles or None, molblock=molblock or None, engine=engine
                    )
                    fragment_hcaps[record["inchikey"]] = eid
            else:
                complete_ids.add(stem)
                complete_names.add(name.casefold())
                if smiles:
                    from rdkit.Chem.inchi import MolToInchiKey

                    mol = engine.mol_from_smiles(smiles)
                    if any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms()):
                        continue
                    record["inchikey"] = MolToInchiKey(mol)
                    complete_keys[record["inchikey"]] = eid
            stems.append(record)
    return {
        "entries": stems,
        "ids": complete_ids | fragment_ids,
        "names": complete_names | fragment_names,
        "inchikeys": complete_keys,
        "complete_ids": complete_ids,
        "complete_names": complete_names,
        "complete_inchikeys": complete_keys,
        "fragment_ids": fragment_ids,
        "fragment_names": fragment_names,
        "fragment_inchikeys": fragment_hcaps,
        "fragment_dummy_smiles": fragment_dummies,
    }


def resolve_draft_kind(entry: dict[str, Any], file_kind: str | None = None) -> str:
    """Return complete_molecule or fragment from file kind, entry kind, then category."""
    from openchem.domain.structure_template import (
        SHIPPED_FRAGMENT_CATEGORY_IDS,
        TemplateKind,
        parse_kind,
    )

    if file_kind:
        return parse_kind(file_kind).value
    raw_kind = entry.get("kind")
    if raw_kind not in (None, ""):
        return parse_kind(raw_kind).value
    category = str(entry.get("category_id") or "").strip()
    if category in SHIPPED_FRAGMENT_CATEGORY_IDS:
        return TemplateKind.FRAGMENT.value
    return TemplateKind.COMPLETE_MOLECULE.value


def _parse_draft_file(path: Path) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict) and isinstance(raw.get("entries"), list):
        return raw["entries"]
    raise ValueError(f"{path}: expected a list or an object with 'entries'")


def check_entry(
    entry: dict[str, Any],
    shipped: dict[str, Any],
    *,
    file_kind: str | None = None,
) -> dict[str, Any]:
    """One draft row: parse, stereo gate, duplicate against the matching catalog."""
    from openchem.chem.engine import ChemistryEngine, InvalidStructureError
    from openchem.domain.structure_template import (
        SHIPPED_FRAGMENT_CATEGORY_IDS,
        TemplateError,
        TemplateKind,
        parse_kind,
    )
    from rdkit.Chem.inchi import MolToInchiKey

    stem = str(entry.get("id") or "").strip()
    name = str(entry.get("name") or "").strip()
    smiles = str(entry.get("smiles") or "").strip()
    category = str(entry.get("category_id") or "").strip()
    kind = resolve_draft_kind(entry, file_kind)
    row: dict[str, Any] = {
        "id": stem,
        "name": name,
        "category_id": category,
        "kind": kind,
        "status": "ok",
        "reasons": [],
        "inchikey": "",
    }
    if not stem or not name or not smiles or not category:
        row["status"] = "refused"
        row["reasons"].append("missing id, name, smiles, or category_id")
        return row
    try:
        resolved = parse_kind(kind)
    except TemplateError as exc:
        row["status"] = "refused"
        row["reasons"].append(str(exc))
        return row
    if resolved is TemplateKind.FRAGMENT:
        if category not in SHIPPED_FRAGMENT_CATEGORY_IDS:
            row["status"] = "refused"
            row["reasons"].append("category is not a designated fragment catalog")
            return row
        return _check_fragment_entry(row, stem, name, smiles, category, shipped, entry)
    if "*" in smiles:
        row["status"] = "refused"
        row["reasons"].append("dummy atom")
        return row
    if stem in shipped["complete_ids"] or name.casefold() in shipped["complete_names"]:
        row["status"] = "duplicate_shipped"
        row["reasons"].append("id or name already shipped")
    stereo_name = bool(entry.get("stereo_in_name")) or name_implies_stereo(name)
    if stereo_name and not smiles_has_stereo(smiles):
        row["status"] = "needs_stereo"
        row["reasons"].append("name implies stereo but SMILES has no @ / or \\")
    engine = ChemistryEngine()
    try:
        mol = engine.mol_from_smiles(smiles)
    except InvalidStructureError as exc:
        row["status"] = "refused"
        row["reasons"].append(f"parse: {exc}")
        return row
    if any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms()):
        row["status"] = "refused"
        row["reasons"].append("dummy or query atom")
        return row
    key = MolToInchiKey(mol)
    row["inchikey"] = key
    if key in shipped["complete_inchikeys"]:
        row["status"] = "duplicate_shipped"
        row["reasons"].append(f"same InChIKey as {shipped['complete_inchikeys'][key]}")
    return row


def _check_fragment_entry(
    row: dict[str, Any],
    stem: str,
    name: str,
    smiles: str,
    category: str,
    shipped: dict[str, Any],
    entry: dict[str, Any],
) -> dict[str, Any]:
    from openchem.chem.engine import ChemistryEngine, InvalidStructureError
    from openchem.chem.fragment_fuse import (
        FragmentAttachError,
        dummy_canonical_smiles,
        fragment_molblock_from_entry,
        hydrogen_capped_inchikey,
        methyl_capped_inchikey,
    )
    from openchem.domain.structure_template import TemplateEntry, TemplateKind

    if stem in shipped["fragment_ids"] or name.casefold() in shipped["fragment_names"]:
        row["status"] = "duplicate_shipped"
        row["reasons"].append("id or name already shipped as a fragment")
    stereo_name = bool(entry.get("stereo_in_name")) or name_implies_stereo(name)
    if stereo_name and not smiles_has_stereo(smiles):
        row["status"] = "needs_stereo"
        row["reasons"].append("name implies stereo but SMILES has no @ / or \\")
    engine = ChemistryEngine()
    try:
        entry = TemplateEntry(
            id=f"{category}.{stem}" if "." not in stem else stem,
            name=name,
            category_id=category,
            smiles=smiles,
            kind=TemplateKind.FRAGMENT,
        )
        fragment_molblock_from_entry(entry, engine)
        dummy_key = dummy_canonical_smiles(smiles=smiles, engine=engine)
        key = hydrogen_capped_inchikey(smiles=smiles, engine=engine)
        methyl_key = methyl_capped_inchikey(smiles=smiles, engine=engine)
    except InvalidStructureError as exc:
        row["status"] = "refused"
        row["reasons"].append(f"parse: {exc}")
        return row
    except FragmentAttachError as exc:
        message = str(exc)
        row["status"] = "refused"
        if "could not be read" in message:
            row["reasons"].append(f"parse: {message}")
        elif "hydrogen-capped" in message or "methyl-capped" in message or "InChIKey" in message:
            row["reasons"].append(f"hcap: {message}")
        else:
            row["reasons"].append(f"topology: {message}")
        return row
    row["dummy_smiles"] = dummy_key
    row["inchikey"] = key
    row["methyl_inchikey"] = methyl_key
    row["hcap_collides"] = key in shipped["fragment_inchikeys"]
    if dummy_key in shipped["fragment_dummy_smiles"]:
        row["status"] = "duplicate_shipped"
        row["reasons"].append(
            f"same dummy identity as {shipped['fragment_dummy_smiles'][dummy_key]}"
        )
    return row


def check_drafts(path: Path) -> dict[str, Any]:
    """Score every entry in a draft file against the shipped catalog."""
    shipped = load_shipped_index()
    from openchem.domain.structure_template import SHIPPED_FRAGMENT_CATEGORY_IDS

    raw = json.loads(path.read_text(encoding="utf-8"))
    file_kind = None
    if isinstance(raw, dict):
        if raw.get("kind") not in (None, ""):
            file_kind = str(raw.get("kind"))
        elif str(raw.get("id") or "") in SHIPPED_FRAGMENT_CATEGORY_IDS:
            file_kind = "fragment"
    entries = _parse_draft_file(path)
    seen_ids: set[str] = set()
    seen_complete: dict[str, str] = {}
    seen_dummy: dict[str, str] = {}
    seen_hcap: dict[str, str] = {}
    rows = []
    for entry in entries:
        row = check_entry(entry, shipped, file_kind=file_kind if isinstance(file_kind, str) else None)
        stem = row["id"]
        if stem in seen_ids:
            row["status"] = "duplicate_draft"
            row["reasons"].append("id repeated in this file")
        seen_ids.add(stem)
        kind = row.get("kind") or ""
        dummy_key = row.get("dummy_smiles") or ""
        key = row.get("inchikey") or ""
        if kind == "fragment":
            if dummy_key and dummy_key in seen_dummy:
                row["status"] = "duplicate_draft"
                row["reasons"].append(f"same dummy identity as draft {seen_dummy[dummy_key]}")
            if dummy_key:
                seen_dummy[dummy_key] = stem
            if key:
                if key in seen_hcap:
                    row["hcap_collides"] = True
                seen_hcap[key] = stem
        else:
            if key and key in seen_complete:
                row["status"] = "duplicate_draft"
                row["reasons"].append(f"same InChIKey as draft {seen_complete[key]}")
            if key:
                seen_complete[key] = stem
        rows.append(row)
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return {"file": str(path), "n": len(rows), "counts": counts, "rows": rows}


def _pubchem_by_inchikey(inchikey: str) -> dict[str, Any]:
    from openchem.net import open_url

    quoted = urllib.parse.quote(inchikey, safe="")
    url = (
        "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/inchikey/"
        f"{quoted}/property/Title,MolecularFormula,IsomericSMILES,InChIKey/JSON"
    )
    with open_url(url, timeout=25) as response:
        payload = json.loads(response.read().decode("utf-8"))
    props = (payload.get("PropertyTable") or {}).get("Properties") or []
    if not props:
        return {"found": False}
    rec = props[0]
    return {
        "found": True,
        "cid": rec.get("CID"),
        "title": rec.get("Title"),
        "formula": rec.get("MolecularFormula"),
        "isomeric_smiles": rec.get("IsomericSMILES"),
        "inchikey": rec.get("InChIKey"),
    }


def _apply_pubchem_hit(row: dict[str, Any], hit: dict[str, Any], expected_key: str) -> None:
    row["pubchem"] = hit
    row["pubchem"]["queried_inchikey"] = expected_key
    if not hit.get("found"):
        hit["outcome"] = "no_identity"
        return
    if hit.get("inchikey") and hit["inchikey"] != expected_key:
        hit["outcome"] = "unexpected"
        if row["status"] == "ok":
            row["status"] = "pubchem_unexpected"
            row["reasons"].append("PubChem InChIKey does not match")
    else:
        hit["outcome"] = "ok"


def attach_pubchem(report: dict[str, Any]) -> None:
    """Fill PubChem-by-key on rows that parsed. Sleeps between calls."""
    for row in report["rows"]:
        if row["status"] == "refused" or not row.get("inchikey"):
            row["pubchem"] = {"found": False, "skipped": True}
            continue
        kind = row.get("kind") or ""
        hcap_key = row["inchikey"]
        methyl_key = row.get("methyl_inchikey") or ""
        use_methyl_first = kind == "fragment" and bool(row.get("hcap_collides"))
        query_order = []
        if use_methyl_first and methyl_key:
            query_order.append(("methyl_cap", methyl_key))
        else:
            query_order.append(("hcap", hcap_key))
            if kind == "fragment" and methyl_key:
                query_order.append(("methyl_cap", methyl_key))
        last_error = None
        applied = False
        for representation, key in query_order:
            try:
                hit = _pubchem_by_inchikey(key)
            except Exception as exc:  # noqa: BLE001 — network/parse, report and continue
                message = str(exc)
                not_found = "404" in message or "NotFound" in message
                last_error = (representation, key, message, not_found)
                if not_found:
                    time.sleep(0.25)
                    continue
                row["pubchem"] = {
                    "found": False,
                    "error": message,
                    "outcome": "network",
                    "representation": representation,
                    "queried_inchikey": key,
                }
                if row["status"] == "ok":
                    row["status"] = "pubchem_network"
                    row["reasons"].append(f"PubChem network: {exc}")
                applied = True
                break
            row["pubchem_representation"] = representation
            _apply_pubchem_hit(row, hit, key)
            row["pubchem"]["representation"] = representation
            if hit.get("outcome") == "ok":
                applied = True
                break
            if hit.get("outcome") == "no_identity":
                time.sleep(0.25)
                continue
            applied = True
            break
        if not applied:
            if last_error is not None:
                representation, key, message, not_found = last_error
                row["pubchem"] = {
                    "found": False,
                    "error": message,
                    "outcome": "no_identity" if not_found else "network",
                    "representation": representation,
                    "queried_inchikey": key,
                }
                if row["status"] == "ok":
                    if not_found:
                        row["status"] = "pubchem_no_identity"
                        row["reasons"].append("PubChem returned no exact identity")
                    else:
                        row["status"] = "pubchem_network"
                        row["reasons"].append(f"PubChem network: {message}")
            elif row.get("pubchem", {}).get("outcome") == "no_identity" and row["status"] == "ok":
                row["status"] = "pubchem_no_identity"
                row["reasons"].append("PubChem returned no exact identity")
        time.sleep(0.25)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("exclude", help="print shipped {id, name} JSON for the ChatGPT prompt")
    check = sub.add_parser("check", help="score a draft JSON file")
    check.add_argument("path", type=Path)
    check.add_argument(
        "--pubchem-key",
        action="store_true",
        help="confirm each InChIKey on PubChem (never look up by name)",
    )
    args = parser.parse_args(argv)
    if args.cmd == "exclude":
        shipped = load_shipped_index()
        payload = [{"id": e["id"], "name": e["name"]} for e in shipped["entries"]]
        json.dump(payload, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0
    report = check_drafts(args.path)
    if args.pubchem_key:
        attach_pubchem(report)
    json.dump(report, sys.stdout, indent=2, ensure_ascii=False)
    sys.stdout.write("\n")
    bad = report["n"] - report["counts"].get("ok", 0)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
