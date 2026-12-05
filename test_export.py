import json
import os

import pandas as pd

from traitement.export import CLES_RAPPORT, COLONNES_CSV, exporter_rapports


def commande_nice():
    """Une commande fictive avec les 11 colonnes attendues (exemple commun du guide)."""
    return pd.DataFrame([{
        "reference": "CMD-1", "client": "Thomas Leroy", "ville": "Nice",
        "code_postal": "06000", "produit": "Enceintes", "quantite": 2,
        "prix_unitaire": 10.0, "date": "2026-02-05", "total": 20.0,
        "departement": "06", "population": 350000,
    }])


def rapport_exemple():
    """Le rapport de l'exemple de la fiche 04."""
    return {
        "source": "donnees.csv",
        "lignes_lues": 3,
        "lignes_retenues": 1,
        "rejets": {"doublon": 1, "valeur_aberrante": 1},
        "appels_api": 1,
        "resultats": {"par_departement": [], "statistiques": {}, "top_villes": []},
    }


def supprimer_rapports():
    for nom in ("rapport.csv", "rapport.json"):
        if os.path.exists(nom):
            os.remove(nom)


def test_une_commande():
    """Test de la fiche 04 : une commande, on génère les deux fichiers puis on les relit."""
    supprimer_rapports()
    exporter_rapports(commande_nice(), rapport_exemple())

    with open("rapport.csv", encoding="utf-8") as f:
        lignes = f.read().splitlines()
    assert len(lignes) == 2, "1 ligne d'en-tête + 1 ligne de données"
    assert lignes[0].split(",") == COLONNES_CSV, "pas d'index, colonnes dans l'ordre"
    assert ",06000," in lignes[1], "le code postal est écrit 06000"
    assert ",06,350000" in lignes[1], "département en texte, population en entier"

    with open("rapport.json", encoding="utf-8") as f:
        donnees = json.load(f)
    assert list(donnees) == CLES_RAPPORT, "les six clés, dans l'ordre"
    assert donnees["lignes_lues"] == 3
    assert donnees["lignes_retenues"] == 1
    assert donnees["appels_api"] == 1
    assert donnees["rejets"] == {"doublon": 1, "valeur_aberrante": 1}

    supprimer_rapports()


if __name__ == "__main__":
    test_une_commande()
    print("Tous les tests de l'export passent.")