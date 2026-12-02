import json
import math
import numpy as np

COLONNES_CSV = ["reference", "client", "ville", "code_postal", "produit",
    "quantite", "prix_unitaire", "date",
    "total", "departement", "population",
]

CLES_RAPPORT = [
    "source", "lignes_lues", "lignes_retenues",
    "rejets", "appels_api", "resultats",
]

def exporter_rapports(commandes, rapport):
    # CSV : colonnes dans l'ordre, sans index
    commandes[COLONNES_CSV].to_csv("rapport.csv", index=False, encoding="utf-8")

    # JSON : seulement les six clés, converties pour json
    donnees = {}
    for cle in CLES_RAPPORT:
        donnees[cle] = vers_json(rapport[cle])

    with open("rapport.json", "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False, indent=2)
        fichier.write("\n")


def vers_json(valeur):
    # Remplace les nombres NumPy et les NaN par des valeurs que json sait écrire.
    # La fonction s'appelle elle-même pour descendre dans les dictionnaires et les listes.
    if isinstance(valeur, dict):
        resultat = {}
        for cle, v in valeur.items():
            resultat[cle] = vers_json(v)
        return resultat
    if isinstance(valeur, list):
        return [vers_json(v) for v in valeur]
    if isinstance(valeur, np.integer):
        return int(valeur)
    if isinstance(valeur, float) and math.isnan(valeur):
        return None
    return valeur