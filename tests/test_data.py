"""Tests sur les données brutes : empreinte, schéma, domaines de valeurs."""
import pandas as pd
import pytest
import yaml

from check_data import md5

with open("params.yaml", encoding="utf-8") as f:
    PARAMS = yaml.safe_load(f)

COLONNES = ["date_heure", "heure", "jour_semaine", "vacances_scolaires", "jour_ferie", "meteo",
            "temperature", "velos_dispo", "evenement_arena", "evenement_nom", "vide_dans_1h"]


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(PARAMS["data"]["chemin"])


def test_empreinte_md5(df):
    assert md5(PARAMS["data"]["chemin"]) == PARAMS["data"]["md5"]


def test_schema(df):
    assert list(df.columns) == COLONNES
    assert len(df) == 1344                       # 56 jours x 24 heures


def test_pas_de_valeur_manquante(df):
    # evenement_nom est vide en dehors des soirs d'événement : c'est normal
    assert df.drop(columns=["evenement_nom"]).notna().all().all()


def test_un_releve_par_heure(df):
    assert df["date_heure"].is_unique


def test_domaines_de_valeurs(df):
    assert df["heure"].between(0, 23).all()
    assert df["velos_dispo"].between(0, 35).all()
    assert set(df["meteo"]) <= {"soleil", "nuageux", "pluie"}
    assert set(df["jour_semaine"]) == {"lundi", "mardi", "mercredi", "jeudi", "vendredi",
                                       "samedi", "dimanche"}
    assert set(df["evenement_arena"]) <= {"aucun", "concert", "spectacle"}
    assert set(df["vacances_scolaires"]) <= {0, 1}
    assert set(df["jour_ferie"]) <= {0, 1}
    assert set(df["vide_dans_1h"]) == {0, 1}


def test_cible_pas_trop_desequilibree(df):
    assert 0.05 < df["vide_dans_1h"].mean() < 0.5
