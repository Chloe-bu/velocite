"""Tests de la porte de qualité (seuils de params.yaml)."""
import json
from pathlib import Path

import pytest
import yaml

from quality_gate import verifier

with open("params.yaml", encoding="utf-8") as f:
    SEUILS = yaml.safe_load(f)["qualite"]


def test_seuils_definis_et_plausibles():
    assert 0.5 < SEUILS["roc_auc_min"] <= 1      # mieux que le hasard
    assert 0 < SEUILS["f1_min"] <= 1


def test_un_bon_modele_passe():
    assert verifier({"roc_auc": 0.95, "f1": 0.80}, SEUILS) == []


def test_un_modele_au_hasard_est_refuse():
    assert verifier({"roc_auc": 0.50, "f1": 0.33}, SEUILS) != []


def test_un_seul_seuil_rate_suffit_a_refuser():
    assert len(verifier({"roc_auc": 0.95, "f1": 0.10}, SEUILS)) == 1
    assert len(verifier({"roc_auc": 0.60, "f1": 0.90}, SEUILS)) == 1


def test_le_modele_entraine_passe_la_porte():
    if not Path("metrics.json").exists():
        pytest.skip("lancer ./run.sh d'abord")
    metrics = json.loads(Path("metrics.json").read_text(encoding="utf-8"))
    assert verifier(metrics, SEUILS) == []
