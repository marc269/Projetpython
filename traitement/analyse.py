import numpy as np
import pandas as pd

def analyser_commandes(commandes):
    if commandes.empty:
        return {
            "par_departement": [],
            "statistiques": {
                "panier_moyen": None,
                "ecart_type": None,
                "nb_au_dessus_de_la_moyenne": 0,
            },
            "top_villes": [],
        }

    commandes = commandes.copy()
    commandes["departement"] = commandes["departement"].fillna("Inconnu")

    par_departement = commandes.groupby("departement").agg(
        chiffre_affaires=("total", "sum"),
        nb_commandes=("reference", "nunique"),
    )
    par_departement = par_departement.sort_values("chiffre_affaires", ascending=False)
    liste_departements = par_departement.reset_index().to_dict(orient="records")

    panier_moyen = np.mean(commandes["total"])
    ecart_type = np.std(commandes["total"], ddof=0)
    au_dessus = commandes["total"] > panier_moyen
    nb_au_dessus_de_la_moyenne = np.sum(au_dessus)

    statistiques = {
        "panier_moyen": float(panier_moyen),
        "ecart_type": float(ecart_type),
        "nb_au_dessus_de_la_moyenne": int(nb_au_dessus_de_la_moyenne),
    }

    ventes_par_ville = commandes.groupby("ville").agg(
        chiffre_affaires=("total", "sum"),
        population=("population", "first"),
    )
    ventes_par_ville = ventes_par_ville.sort_values("chiffre_affaires", ascending=False)
    top_villes = ventes_par_ville.head(5)
    liste_villes = top_villes.reset_index().to_dict(orient="records")
    
    for ville in liste_villes:
        if pd.isna(ville["population"]):
            ville["population"] = None

    return {
        "par_departement": liste_departements,
        "statistiques": statistiques,
        "top_villes": liste_villes,
    }