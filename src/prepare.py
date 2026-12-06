"""Prépare les données : encodage, découpage entraînement / test."""
import os

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

from predict import EVENEMENT, JOURS, METEO  # un seul encodage, partagé avec l'API

with open("params.yaml", encoding="utf-8") as f:
    params = yaml.safe_load(f)
prep = params["prepare"]

df = pd.read_csv(params["data"]["chemin"])
df = df.drop(columns=["date_heure", "evenement_nom"])

df["meteo"] = df["meteo"].map(METEO)
df["jour_semaine"] = df["jour_semaine"].map(JOURS)
df["evenement_arena"] = df["evenement_arena"].map(EVENEMENT)

train, test = train_test_split(df, test_size=prep["test_size"], stratify=df["vide_dans_1h"],
                               random_state=prep["seed"])

os.makedirs("data/processed", exist_ok=True)
train.to_csv("data/processed/train.csv", index=False)
test.to_csv("data/processed/test.csv", index=False)
print("train :", train.shape, "test :", test.shape)
