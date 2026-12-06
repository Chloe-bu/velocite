#!/usr/bin/env bash
# Enchaîne toute la chaîne : contrôle des données -> préparation -> entraînement
# -> évaluation. S'arrête à la première erreur.
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python}"

"$PYTHON" src/check_data.py
"$PYTHON" src/prepare.py
"$PYTHON" src/train.py
"$PYTHON" src/evaluate.py
