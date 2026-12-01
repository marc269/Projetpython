import numpy as np


def analyser_commandes(commandes):
    commandes = commandes.copy()
    commandes["departement"] = commandes["departement"].fillna("Inconnu")

    par_departement = commandes.groupby("departement").agg(
        chiffre_affaires=("total", "sum"),
        nb_commandes=("reference", "nunique"),
    )
    par_departement = par_departement.sort_values("chiffre_affaires", ascending=False)

    panier_moyen = np.mean(commandes["total"])
    ecart_type = np.std(commandes["total"])
    au_dessus = commandes["total"] > panier_moyen
    nb_au_dessus_de_la_moyenne = np.sum(au_dessus)


    statistiques = {
        "panier_moyen": panier_moyen,
        "ecart_type": ecart_type,
        "nb_au_dessus_de_la_moyenne": nb_au_dessus_de_la_moyenne,
    }

    ventes_par_ville = commandes.groupby("ville").agg(
        chiffre_affaires=("total", "sum"),
        population=("population", "first"),
    )
    ventes_par_ville = ventes_par_ville.sort_values("chiffre_affaires", ascending=False)
    top_villes = ventes_par_ville.head(5)

    statistiques = {
        "panier_moyen": float(panier_moyen),
        "ecart_type": float(ecart_type),
        "nb_au_dessus_de_la_moyenne": int(nb_au_dessus_de_la_moyenne),
    }
    liste_departements = par_departement.reset_index().to_dict(orient="records")


    return {
        "par_departement": liste_departements,
        "statistiques": statistiques,
        "top_villes": top_villes,
    }