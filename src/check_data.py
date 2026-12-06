"""Vérifie l'empreinte md5 des données brutes avant tout entraînement.

En Python (hashlib) plutôt qu'avec md5sum : marche pareil sous Linux, Mac, Windows et dans la CI.
"""
import hashlib
import sys

import yaml


def md5(chemin):
    with open(chemin, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


if __name__ == "__main__":
    with open("params.yaml", encoding="utf-8") as f:
        params = yaml.safe_load(f)["data"]
    obtenue = md5(params["chemin"])
    if obtenue != params["md5"]:
        sys.exit(f"ERREUR : {params['chemin']} a changé (md5 {obtenue}, attendu {params['md5']})")
    print(f"Données OK : {params['chemin']} md5 {obtenue}")
