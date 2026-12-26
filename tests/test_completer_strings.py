"""Vérifie le rattachement des strings manquants. Lancer : python tests/test_completer_strings.py"""

import importlib.util
import sys
from pathlib import Path

import pandas as pd

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "02_ingest_aer_wells.py"
spec = importlib.util.spec_from_file_location("ingest_aer_wells", SCRIPT)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)

dim = pd.DataFrame({
    "uwi": ["100010100308W402", "1F1060600101W400"],
    "region": ["Sud", "Sud"], "status": ["ABANDONED", "ACTIVE"], "well_type": ["FARM", None],
})
petrinex = pd.Series([
    "100010100308W402",  # déjà présent : pas de doublon
    "100010100308W400",  # même forage, autre string : ajouté, sans statut
    "100010100308W400",  # répété : ajouté une seule fois
    "100999999999W400",  # forage inconnu : reste hors registre
    None,
])
res = module.completer_strings(dim, petrinex).set_index("uwi")

assert list(res.index) == ["100010100308W402", "1F1060600101W400", "100010100308W400"]
assert res.loc["100010100308W400", "region"] == "Sud"
assert pd.isna(res.loc["100010100308W400", "status"])
assert pd.isna(res.loc["100010100308W400", "well_type"])
assert res.loc["100010100308W402", "status"] == "ABANDONED"
print("OK")
