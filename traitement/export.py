import json
import math
import numpy as np
import pandas as pd

COLONNES_CSV = ["reference", "client", "ville", "code_postal", "produit",
    "quantite", "prix_unitaire", "date",
    "total", "departement", "population",
]

CLES_RAPPORT = [
    "source", "lignes_lues", "lignes_retenues",
    "rejets", "appels_api", "resultats",
]

def exporter_rapports(commandes, rapport):
    tableau = preparer_csv(commandes)
    donnees = preparer_json(rapport)
    if tableau is None or donnees is None:
        print("Export annulé : aucun fichier écrit.")
        return

    # On prépare le texte du JSON avant d'écrire quoi que ce soit
    try:
        texte_json = json.dumps(donnees, ensure_ascii=False, indent=2) + "\n"
    except (TypeError, ValueError) as erreur:
        print(f"Erreur export : rapport impossible à écrire en JSON ({erreur})")
        print("Export annulé : aucun fichier écrit.")
        return

    tableau.to_csv("rapport.csv", index=False, encoding="utf-8")
    with open("rapport.json", "w", encoding="utf-8") as fichier:
        fichier.write(texte_json)

#Vérifie et nettoie les commandes et renvoie une copie prête pour le CSV, si erreur renvoie None.
def preparer_csv(commandes):
    manquantes = [col for col in COLONNES_CSV if col not in commandes.columns]
    if len(manquantes) > 0:
        print(f"Erreur export : colonnes absentes des commandes : {manquantes}")
        return None

    tableau = commandes[COLONNES_CSV].copy()

    if tableau["code_postal"].dtype in ("int64", "float64"):
        print("Erreur export : code_postal doit rester du texte (ex. '06000'), vérifier lecture.py")
        return None

    tableau["total"] = tableau["total"].round(2)

    tableau["population"] = pd.to_numeric(tableau["population"], errors="coerce").astype("Int64")

    return tableau

# Vérifie le rapport et garde les clés pour le JSON, si erreur renvoie None.
def preparer_json(rapport):
    manquantes = [cle for cle in CLES_RAPPORT if cle not in rapport]
    if len(manquantes) > 0:
        print(f"Erreur export : clés absentes du rapport : {manquantes}")
        return None

    donnees = {}
    for cle in CLES_RAPPORT:
        donnees[cle] = vers_json(rapport[cle])
    return donnees

# Convertit les nombres NumPy et les NaN pour json.
def vers_json(valeur):
    if isinstance(valeur, dict):
        resultat = {}
        for cle, v in valeur.items():
            resultat[cle] = vers_json(v)
        return resultat
    if isinstance(valeur, list):
        return [vers_json(v) for v in valeur]
    if valeur is pd.NA:
        return None
    if isinstance(valeur, np.integer):
        return int(valeur)
    if isinstance(valeur, float) and math.isnan(valeur):
        return None
    return valeur