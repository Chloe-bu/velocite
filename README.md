# VéloCité : la station de vélos de l'Accor Arena sera-t-elle vide dans l'heure ?

[![CI](https://github.com/Chloe-bu/velocite/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Chloe-bu/velocite/actions/workflows/ci.yml)

TP maison du cours MLOps (aivancity, PGE3, 2026-2027). Le prototype d'un data scientist,
qui « marchait sur son PC », est devenu un service **versionné, reproductible, testé,
vérifié par une CI, conteneurisé et livré en deux versions** (`v1.0.0`, `v1.1.0`).

> **Travail réalisé seule** (pas de binôme). Chaque étape a quand même été faite sur une
> **branche** avec une **pull request** (#1 à #4, #7, #8), fusionnée après vérification de la
> CI. Les PR #5 et #6 ont été ouvertes automatiquement par Dependabot (bonus).

## Le cas

VéloCité est une équipe **fictive** d'exploitation de vélos en libre-service. Elle
s'occupe de la station de **Paris-Bercy, devant l'Accor Arena** (12e). À la sortie d'un
concert, des centaines de spectateurs cherchent un vélo en même temps ; le week-end, Bercy
Village et le parc de Bercy attirent du monde. L'équipe veut prévoir **si la station sera
vide dans l'heure** pour y envoyer à l'avance un camion de vélos.

Modèle : forêt aléatoire (`RandomForestClassifier`) qui prédit `vide_dans_1h` à partir de
l'heure, du jour, des vacances, des jours fériés, de la météo, de la température, du nombre
de vélos présents et de l'événement à l'Arena.

## Les données (`data/raw/`)

`releves.csv` : un relevé par heure, du 1er octobre au 25 novembre 2026 (1344 lignes).
Empreinte md5 vérifiée à chaque exécution : `085c66ad831a5ad760de91d04b73a920`.

- **Réel** : dates, vacances de la Toussaint (zone C), 1er et 11 Novembre, programmation
  de l'Accor Arena, météo heure par heure à Bercy (`meteo_bercy.csv`, Open-Meteo, CC BY 4.0).
- **Simulé** : le nombre de vélos et la cible (`src/generer_donnees.py` les recrée à l'identique).

| Colonne | Signification |
|---|---|
| `date_heure` | date et heure du relevé (heure de Paris) |
| `heure` | 0 à 23 |
| `jour_semaine` | `lundi` … `dimanche` |
| `vacances_scolaires` | 1 pendant les vacances de la Toussaint |
| `jour_ferie` | 1 le 1er et le 11 novembre |
| `meteo` | `soleil`, `nuageux` ou `pluie` |
| `temperature` | température de l'heure, en °C |
| `velos_dispo` | vélos présents au moment du relevé (0 à 35) |
| `evenement_arena` | `aucun`, `concert` ou `spectacle` (de 18 h à 23 h les soirs d'événement) |
| `evenement_nom` | nom de l'artiste ou du spectacle (vide sinon) |
| `vide_dans_1h` | **cible** : 1 si la station a été vide dans l'heure suivante |

## Structure

```
params.yaml                 tous les paramètres : md5, graines, hyperparamètres, seuils de qualité
run.sh                      toute la chaîne : md5 -> prepare -> train -> evaluate -> porte de qualité
src/check_data.py           contrôle de l'empreinte md5 des données (hashlib)
src/prepare.py              encodage + découpage -> data/processed/
src/train.py                entraînement -> models/model.pkl
src/evaluate.py             évaluation -> metrics.json
src/quality_gate.py         porte de qualité (seuils ROC AUC et F1)
src/predict.py              encodage partagé + prédiction sur un CSV
app/main.py                 API FastAPI (/health, /predict), entrées validées
tests/                      pytest : données, porte de qualité, API, encodage
Dockerfile, compose.yaml    image python:3.12-slim non-root, healthcheck
.github/workflows/ci.yml    CI : lint, run.sh x2, pytest, git status propre, Docker
.github/workflows/release.yml  publication de l'image sur GHCR à chaque étiquette v*
VERSION, CHANGELOG.md       version livrée et historique des versions
```

## Tout relancer depuis un poste neuf

Prérequis : Git, Python 3.12, Docker. Sous Windows, lancer `./run.sh` depuis **Git Bash**.

```bash
git clone https://github.com/Chloe-bu/velocite.git
cd velocite
python3.12 -m venv .venv
source .venv/bin/activate              # Windows (Git Bash) : source .venv/Scripts/activate
pip install -r requirements.txt

./run.sh                               # md5 -> prepare -> train -> evaluate -> porte de qualité
pytest                                 # 28 tests
python src/predict.py data/raw/releves.csv   # les 10 heures les plus à risque

docker compose up -d --build --wait    # API sur http://localhost:8000 (docs : /docs)
docker compose ps                      # doit afficher (healthy)
```

Outils de développement (bonus) : `pip install -r requirements-dev.txt && pre-commit install`.

## Métriques et preuve de reproductibilité

Jeu de test : 269 relevés (20 %, découpage stratifié, graine 42).

| Version | Réglage | Accuracy | F1 | ROC AUC |
|---|---|---|---|---|
| v1.0.0 | `max_depth: 8` | 0.7807 | 0.5874 | 0.8588 |
| **v1.1.0** (actuelle) | `max_depth: 4` | 0.7658 | 0.5882 | 0.8628 |

Deux `./run.sh` de suite donnent exactement le même `metrics.json` (la CI le vérifie à chaque
push avec `diff`, et Windows comme Linux trouvent les mêmes valeurs) :

```
$ ./run.sh && cp metrics.json /tmp/m1.json && ./run.sh && diff /tmp/m1.json metrics.json && echo IDENTIQUES
Données OK : data/raw/releves.csv md5 085c66ad831a5ad760de91d04b73a920
train : (1075, 9) test : (269, 9)
Modèle enregistré dans models/model.pkl
{'accuracy': 0.7807, 'f1': 0.5874, 'roc_auc': 0.8588}
Porte de qualité : modèle accepté (...)
[... 2e exécution identique ...]
IDENTIQUES
```

Avant correction, deux exécutions du kit donnaient par exemple ROC AUC **0.8784** puis **0.8996**.

## Deux versions : v1.0.0 → v1.1.0

Un seul réglage changé, par la pull request #8 : `max_depth` **8 → 4** (détail des métriques
avant / après dans [`CHANGELOG.md`](CHANGELOG.md)). Étiquettes Git `v1.0.0` et `v1.1.0`,
images `velocite:1.0.0` et `velocite:1.1.0`.

**La v1.1.0 est-elle meilleure ?** Légèrement : ROC AUC 0.8588 → 0.8628, F1 stable, et surtout
rappel 0.778 → 0.833 (plus de stations vides détectées), au prix d'un peu plus de fausses
alertes (accuracy −1.5 point). Le modèle est plus simple et colle moins à l'entraînement.
**Je la garde en service** : pour VéloCité, rater une station vide après un concert coûte plus
cher qu'un camion envoyé pour rien. Les écarts restent petits sur 269 relevés de test : on
surveille, et on peut revenir à la v1.0.0 en une commande.

Passer d'une version à l'autre (les deux images sont construites) :

```
$ VELOCITE_VERSION=1.1.0 docker compose up -d --build --wait
$ docker compose ps
NAME           IMAGE            STATUS
velocite-api   velocite:1.1.0   Up 6 seconds (healthy)
$ curl http://localhost:8000/health
{"status":"ok","version":"1.1.0"}
$ curl -X POST http://localhost:8000/predict ... (sortie de concert)
{"risque":0.749,"vide_dans_1h":true,"version":"1.1.0"}

$ VELOCITE_VERSION=1.0.0 docker compose up -d --no-build --wait     # retour arrière
$ docker compose ps
NAME           IMAGE            STATUS
velocite-api   velocite:1.0.0   Up 5 seconds (healthy)
$ curl http://localhost:8000/health
{"status":"ok","version":"1.0.0"}
$ curl -X POST http://localhost:8000/predict ... (sortie de concert)
{"risque":0.74,"vide_dans_1h":true,"version":"1.0.0"}
```

Sans compose : `docker build -t velocite:1.1.0 .` puis `docker run -d -p 8000:8000 velocite:1.1.0`.
Les images publiées sur GHCR se récupèrent avec `docker pull ghcr.io/chloe-bu/velocite:1.1.0`.

## Seuils de qualité (`params.yaml`, section `qualite`)

| Seuil | Valeur | Justification |
|---|---|---|
| `roc_auc_min` | **0.80** | Un modèle au hasard a 0.50. Le modèle obtient ~0.86 : 0.80 laisse une marge pour une petite variation de réglage, mais refuse un modèle qui ne sait plus classer les heures à risque. |
| `f1_min` | **0.55** | La classe « vide » ne représente que 20 % des relevés : l'accuracy serait trompeuse (80 % en prédisant toujours « pas vide »). Prédire toujours « vide » donne F1 ≈ 0.33. Le modèle obtient ~0.59 ; sous 0.55, on rate trop de stations vides ou on envoie trop de camions pour rien. |

`run.sh` s'arrête (code de sortie 1) si un seuil n'est pas atteint, donc la CI devient rouge
et l'image Docker ne se construit pas. Exemple en montant volontairement `roc_auc_min` à 0.95 :

```
{'accuracy': 0.7807, 'f1': 0.5874, 'roc_auc': 0.8588}
Porte de qualité : modèle REFUSÉ (roc_auc 0.8588 < 0.95)
CODE_SORTIE=1
```

## Intégration continue

Le workflow `.github/workflows/ci.yml` tourne à chaque push et à chaque pull request :
**Lint** (ruff) → **Chaîne + tests** (`./run.sh`, 2e `./run.sh` comparé au premier, `pytest`,
`git status` propre) → **Image Docker** (`docker compose up --wait`, `/health`, 422 sur
`"neige"`, utilisateur non-root). Le badge en haut de cette page affiche l'état de `main`.

## Docker et API

```
$ docker compose ps
NAME           IMAGE            COMMAND                  SERVICE   CREATED         STATUS                   PORTS
velocite-api   velocite:1.0.0   "uvicorn app.main:ap…"   api       6 seconds ago   Up 6 seconds (healthy)   0.0.0.0:8000->8000/tcp

$ curl http://localhost:8000/health
{"status":"ok","version":"1.0.0"}
```

Sortie de concert (sorties de la v1.0.0), un mardi soir de pluie, 3 vélos restants :

```
$ curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"pluie","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
{"risque":0.74,"vide_dans_1h":true,"version":"1.0.0"}
```

Le même relevé avec `"meteo": "neige"` est **refusé (422)** au lieu de faire planter l'API (500) :

```
$ curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" \
  -d '{"heure":22,"jour_semaine":"mardi","vacances_scolaires":0,"jour_ferie":0,"meteo":"neige","temperature":9.5,"velos_dispo":3,"evenement_arena":"concert"}'
{"detail":[{"type":"literal_error","loc":["body","meteo"],"msg":"Input should be 'soleil', 'nuageux' or 'pluie'","input":"neige",...}]}
HTTP 422
```

`"heure": 25` → **HTTP 422** également.

## Défauts trouvés

| # | Défaut | Cause | Correction |
|---|---|---|---|
| 1 | Métriques différentes à chaque exécution (ROC AUC 0.8784 puis 0.8996) | `train_test_split` sans `random_state` : le découpage train/test change à chaque fois | Graine `prepare.seed` lue dans `params.yaml` et passée à `random_state` |
| 2 | Même avec le même découpage, le modèle change | `RandomForestClassifier` sans `random_state` (tirage aléatoire des échantillons et des variables) | Graine `train.seed` lue dans `params.yaml` |
| 3 | Les graines de `params.yaml` n'étaient lues par personne | Le code ignorait `prepare.seed` et `train.seed` | Tous les paramètres sont maintenant lus par le code |
| 4 | Installation différente dans six mois ou sur une autre machine | `requirements.txt` sans versions (`pandas`, `scikit-learn`…) : pip installe la dernière version du jour | Versions épinglées avec `==` (y compris scipy, joblib, pydantic, starlette) ; Python 3.12 imposé en CI et dans l'image |
| 5 | Rien ne garantit qu'on entraîne sur les bonnes données | Aucun contrôle des données brutes | Empreinte md5 dans `params.yaml`, vérifiée par `src/check_data.py` (hashlib, marche partout) et par un test |
| 6 | `"meteo": "neige"` fait planter l'API : **500 Internal Server Error** | `KeyError` dans l'encodage (`METEO["neige"]`) : aucune validation des entrées | Modèle Pydantic strict : `Literal[...]` pour les catégories → **422** |
| 7 | `"heure": 25`, vélos négatifs, champ inconnu… acceptés et prédits | Champs typés `int`/`str` sans bornes | `Field(ge=0, le=23)`, `velos_dispo` 0 à 35, `vacances`/`ferie` ∈ {0,1}, `extra="forbid"` → **422** |
| 8 | On pouvait livrer un modèle moins bon sans s'en rendre compte | Aucun seuil, aucun test, aucune CI | Porte de qualité (seuils ROC AUC et F1 dans `params.yaml`) appliquée par `run.sh`, tests pytest, CI à chaque push / PR |
| 9 | `/health` ne dit pas quelle version répond | Pas de numéro de version | Fichier `VERSION`, renvoyé par `/health` et `/predict` |
| 10 | Encodage des catégories écrit deux fois (`prepare.py` et `predict.py`) | Copier-coller : risque de divergence entre entraînement et API | Un seul encodage dans `predict.py`, importé par `prepare.py` |
| 11 | Fichiers ouverts sans être fermés (`open(...)` sans `with`) | Style du prototype | `with open(...)` partout |
| 12 | Pas de chaîne unique pour tout relancer | Quatre commandes à taper dans le bon ordre | `run.sh` (`set -euo pipefail`) |
| 13 | Pas de Git, pas de `.gitignore` : risque de versionner `.venv/`, le modèle, les données dérivées | Prototype « sur son PC » | Dépôt Git, `.gitignore` (`.venv/`, `models/`, `data/processed/`, `metrics.json`) et `.gitattributes` (fins de ligne LF, CSV jamais convertis pour garder le même md5 sous Windows) |

Limite connue (non corrigée, pour garder des métriques comparables à celles du kit) : le
découpage est aléatoire alors que les données sont des séries temporelles. Un découpage
chronologique (entraîner sur octobre, tester sur novembre) serait plus honnête.

## Bonus

| Bonus | À quoi ça sert |
|---|---|
| **ruff + pre-commit** (`.pre-commit-config.yaml`, job « Lint » de la CI) | ruff vérifie le style et les erreurs du code (imports inutilisés, variables non définies…) avant chaque `git commit` et à chaque push. Les erreurs sont arrêtées avant d'arriver sur GitHub. |
| **Dependabot** (`.github/dependabot.yml`) | Chaque semaine, GitHub vérifie si une version plus récente de nos dépendances (`requirements.txt`) ou de nos actions existe. Il ouvre une pull request que la CI teste avant qu'on décide de fusionner. |
| **Image non-root** (`USER velocite` dans le `Dockerfile`) | Si l'API était piratée, l'attaquant n'aurait pas les droits root dans le conteneur. Preuve : `docker exec velocite-api whoami` → `velocite` (vérifié aussi par la CI). |
| **Publication sur GHCR** (`.github/workflows/release.yml`) | À chaque étiquette `v*`, l'image est construite et publiée sur `ghcr.io/chloe-bu/velocite:<version>` (onglet « Packages » du dépôt) : tout le monde récupère la même image avec `docker pull`, sans rien reconstruire. Jeton automatique `GITHUB_TOKEN`, aucun secret. |
