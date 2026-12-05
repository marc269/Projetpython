import json
import os

import numpy as np
import pandas as pd

from traitement.export import CLES_RAPPORT, COLONNES_CSV, exporter_rapports


def commande(reference, ville, code_postal, quantite, prix, departement, population):
    """Une commande fictive avec les 11 colonnes attendues."""
    return {
        "reference": reference, "client": "Thomas Leroy", "ville": ville,
        "code_postal": code_postal, "produit": "Enceintes",
        "quantite": quantite, "prix_unitaire": prix, "date": "2026-02-05",
        "total": quantite * prix,
        "departement": departement, "population": population,
    }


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

def aucun_rapport_ecrit():
    return not os.path.exists("rapport.csv") and not os.path.exists("rapport.json")

def test_une_commande():
    """Test de la fiche 04 : une commande, on génère les deux fichiers puis on les relit."""
    supprimer_rapports()
    commandes = pd.DataFrame([commande("CMD-1", "Nice", "06000", 2, 10.0, "06", 350000)])
    exporter_rapports(commandes, rapport_exemple())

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


def test_api_sans_reponse_et_valeurs_manquantes():
    """Une commande sans réponse de l'API reste dans le CSV avec des cases vides.
    Les nombres NumPy, NaN et pd.NA venant de l'analyse donnent un JSON valide."""
    supprimer_rapports()
    commandes = pd.DataFrame([
        commande("CMD-1", "Nice", "06000", 2, 10.0, "06", 350000),
        commande("CMD-2", "Besançon", "25000", 3, 19.9, None, np.nan),
    ])
    rapport = rapport_exemple()
    rapport["lignes_retenues"] = 2
    rapport["resultats"] = {
        "par_departement": [
            {"departement": "06", "chiffre_affaires": np.float64(20.0), "nb_commandes": np.int64(1)},
        ],
        "statistiques": {
            "panier_moyen": np.float64(39.85),
            "ecart_type": np.nan,
            "nb_au_dessus_de_la_moyenne": np.int64(1),
        },
        "top_villes": [
            {"ville": "Besançon", "chiffre_affaires": 59.7, "population": pd.NA},
        ],
    }
    exporter_rapports(commandes, rapport)

    with open("rapport.csv", encoding="utf-8") as f:
        lignes = f.read().splitlines()
    assert len(lignes) == 3, "les deux commandes sont gardées"
    assert lignes[1].endswith(",06,350000"), "population en entier malgré la case vide"
    assert lignes[2].endswith(",59.7,,"), "total arrondi, departement et population vides"

    with open("rapport.json", encoding="utf-8") as f:
        texte = f.read()
    assert "NaN" not in texte, "pas de NaN : ce ne serait pas du JSON valide"
    assert "Besançon" in texte, "accents lisibles"
    donnees = json.loads(texte)
    assert donnees["resultats"]["statistiques"]["ecart_type"] is None
    assert donnees["resultats"]["statistiques"]["nb_au_dessus_de_la_moyenne"] == 1
    assert donnees["resultats"]["top_villes"][0]["population"] is None

    supprimer_rapports()

def test_code_postal_numerique():
    """Si le code postal arrive en nombre (6000), l'export s'arrête sans rien écrire."""
    supprimer_rapports()
    commandes = pd.DataFrame([commande("CMD-1", "Nice", 6000, 2, 10.0, "06", 350000)])
    exporter_rapports(commandes, rapport_exemple())
    assert aucun_rapport_ecrit()
    supprimer_rapports()

def test_rapport_incomplet():
    """S'il manque une clé au rapport, l'export s'arrête sans rien écrire."""
    supprimer_rapports()
    commandes = pd.DataFrame([commande("CMD-1", "Nice", "06000", 2, 10.0, "06", 350000)])
    rapport = rapport_exemple()
    del rapport["appels_api"]
    exporter_rapports(commandes, rapport)
    assert aucun_rapport_ecrit()
    supprimer_rapports()

def test_valeur_impossible_en_json():
    #Si le rapport contient une valeur que json ne sait pas écrire, l'export s'arrête sans rien écrire
    supprimer_rapports()
    commandes = pd.DataFrame([commande("CMD-1", "Nice", "06000", 2, 10.0, "06", 350000)])
    rapport = rapport_exemple()
    rapport["resultats"] = {"villes": {"Nice", "Lyon"}}
    exporter_rapports(commandes, rapport)
    assert aucun_rapport_ecrit()
    supprimer_rapports()

if __name__ == "__main__":
    test_une_commande()
    test_api_sans_reponse_et_valeurs_manquantes()
    test_code_postal_numerique()
    test_rapport_incomplet()
    test_valeur_impossible_en_json()
    print("Tous les tests de l'export passent.")