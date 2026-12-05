"""Test de main.py avec des modules simulés : pas besoin du code des autres parties.

Lancement : python test_main.py
"""
import contextlib
import io
import sys
import types

import pandas as pd

APPELS = []


def faux_lire_et_nettoyer(chemin_csv):
    APPELS.append("lecture")
    commandes = pd.DataFrame([{
        "reference": "CMD-1", "client": "Alice Martin", "ville": "Nice",
        "code_postal": "06000", "produit": "Webcam HD", "quantite": 2,
        "prix_unitaire": 10.0, "date": "2026-01-01", "total": 20.0,
    }])
    exploration = {
        "forme": (3, 8),
        "colonnes": list(commandes.columns[:8]),
        "types": {"quantite": "object", "prix_unitaire": "float64"},
        "valeurs_manquantes": {"reference": 0, "quantite": 0},
        "colonnes_a_convertir": ["quantite"],
    }
    return commandes, exploration, 3, {"doublon": 1, "valeur_aberrante": 1}


def faux_enrichir_commandes(commandes):
    APPELS.append("enrichissement")
    commandes = commandes.copy()
    commandes["departement"] = "06"
    commandes["population"] = 342669
    return commandes, 1


def faux_analyser_commandes(commandes):
    APPELS.append("analyse")
    return {
        "par_departement": [{"departement": "06", "chiffre_affaires": 20.0, "nb_commandes": 1}],
        "statistiques": {"panier_moyen": 20.0, "ecart_type": 0.0, "nb_au_dessus_de_la_moyenne": 0},
        "top_villes": [{"ville": "Nice", "chiffre_affaires": 20.0, "population": 342669}],
    }


RAPPORT_RECU = {}


def faux_exporter_rapports(commandes, rapport):
    APPELS.append("export")
    RAPPORT_RECU.update(rapport)


def installer_faux_modules():
    """Remplace les modules de traitement/ par les fonctions simulées ci-dessus."""
    faux = {
        "traitement.lecture": ("lire_et_nettoyer", faux_lire_et_nettoyer),
        "traitement.enrichissement": ("enrichir_commandes", faux_enrichir_commandes),
        "traitement.analyse": ("analyser_commandes", faux_analyser_commandes),
        "traitement.export": ("exporter_rapports", faux_exporter_rapports),
    }
    sys.modules["traitement"] = types.ModuleType("traitement")
    for nom_module, (nom_fonction, fonction) in faux.items():
        module = types.ModuleType(nom_module)
        setattr(module, nom_fonction, fonction)
        sys.modules[nom_module] = module


def tester():
    installer_faux_modules()
    import main

    # Taux de rejet, y compris le cas sans ligne
    assert abs(main.calculer_taux_rejet(3, {"doublon": 1, "valeur_aberrante": 1}) - 66.67) < 0.01
    assert main.calculer_taux_rejet(0, {}) == 0.0

    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie):
        main.main()
    texte = sortie.getvalue()

    assert APPELS == ["lecture", "enrichissement", "analyse", "export"], APPELS
    assert list(RAPPORT_RECU) == ["source", "lignes_lues", "lignes_retenues",
                                  "rejets", "appels_api", "resultats"]
    assert RAPPORT_RECU["source"] == "donnees.csv"
    assert RAPPORT_RECU["lignes_lues"] == 3
    assert RAPPORT_RECU["lignes_retenues"] == 1
    assert RAPPORT_RECU["rejets"] == {"doublon": 1, "valeur_aberrante": 1}
    assert RAPPORT_RECU["appels_api"] == 1
    assert "Taux de rejet   : 66,7 %" in texte, texte
    assert "1. Nice" in texte, texte

    print(texte)
    print("Test réussi : 3 lignes lues, 1 retenue, 2 rejets, taux de rejet 66,7 %")


if __name__ == "__main__":
    tester()
