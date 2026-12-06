# Changelog

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/), versions [SemVer](https://semver.org/lang/fr/).

## [1.0.0] - 2026-12-06

Première version livrable : le prototype du data scientist corrigé.

### Ajouté
- Dépôt Git, `.gitignore`, `.gitattributes`.
- `run.sh` : contrôle md5 des données, préparation, entraînement, évaluation, porte de qualité.
- Porte de qualité : `roc_auc_min: 0.80`, `f1_min: 0.55` (`params.yaml`).
- Tests pytest : données, porte de qualité, API (28 tests).
- CI GitHub Actions : lint ruff, `./run.sh` deux fois (reproductibilité), pytest, image Docker.
- `Dockerfile` (python:3.12-slim, non-root), `compose.yaml` avec healthcheck.
- `/health` renvoie la version ; fichier `VERSION`.
- Bonus : pre-commit (ruff), Dependabot, publication sur GHCR à chaque étiquette.

### Corrigé
- Graines lues dans `params.yaml` : mêmes métriques à chaque exécution.
- Versions des dépendances épinglées (`==`).
- API : entrées invalides (`"meteo": "neige"`, `"heure": 25`…) refusées avec **422** au lieu de 500.

### Modèle
- `RandomForestClassifier(n_estimators=200, max_depth=8, class_weight="balanced")`.
- Métriques (test, 269 relevés) : **accuracy 0.7807, F1 0.5874, ROC AUC 0.8588**.
