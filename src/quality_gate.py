"""Porte de qualité : refuse un modèle sous les seuils de params.yaml (code de sortie 1)."""
import json
import sys

import yaml


def verifier(metrics, seuils):
    """Renvoie la liste des seuils non atteints (vide si le modèle est accepté)."""
    echecs = []
    if metrics["roc_auc"] < seuils["roc_auc_min"]:
        echecs.append(f"roc_auc {metrics['roc_auc']} < {seuils['roc_auc_min']}")
    if metrics["f1"] < seuils["f1_min"]:
        echecs.append(f"f1 {metrics['f1']} < {seuils['f1_min']}")
    return echecs


if __name__ == "__main__":
    with open("params.yaml", encoding="utf-8") as f:
        seuils = yaml.safe_load(f)["qualite"]
    with open("metrics.json", encoding="utf-8") as f:
        metrics = json.load(f)
    echecs = verifier(metrics, seuils)
    if echecs:
        sys.exit("Porte de qualité : modèle REFUSÉ (" + " ; ".join(echecs) + ")")
    print(f"Porte de qualité : modèle accepté ({metrics} ; seuils {seuils})")
