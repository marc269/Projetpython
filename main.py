"""Point d'entrée du projet : enchaîne lecture, enrichissement, analyse et export."""
from pathlib import Path

from traitement.lecture import lire_et_nettoyer
from traitement.enrichissement import enrichir_commandes
from traitement.analyse import analyser_commandes
from traitement.export import exporter_rapports

NOM_FICHIER = "donnees.csv"
CHEMIN_CSV = Path(__file__).resolve().parent / NOM_FICHIER


def calculer_taux_rejet(lignes_lues, rejets):
    """Pourcentage de lignes rejetées, 0 si aucune ligne n'a été lue."""
    if lignes_lues == 0:
        return 0.0
    return sum(rejets.values()) / lignes_lues * 100


def preparer_rapport(lignes_lues, commandes, rejets, appels_api, resultats):
    """Construit le dictionnaire attendu dans rapport.json (six clés)."""
    return {
        "source": NOM_FICHIER,
        "lignes_lues": int(lignes_lues),
        "lignes_retenues": int(len(commandes)),
        "rejets": {motif: int(nombre) for motif, nombre in rejets.items()},
        "appels_api": int(appels_api),
        "resultats": resultats,
    }


def format_nombre(valeur, decimales=2):
    """Écrit un nombre à la française : 1 234,50."""
    texte = f"{valeur:,.{decimales}f}"
    return texte.replace(",", " ").replace(".", ",")


def afficher_exploration(exploration):
    print("=== Exploration du fichier ===")
    lignes, colonnes = exploration["forme"]
    print(f"Forme : {lignes} lignes x {colonnes} colonnes")
    print("Colonnes :", ", ".join(exploration["colonnes"]))
    print("Types :")
    for colonne, type_colonne in dict(exploration["types"]).items():
        print(f"  {colonne:<15} {type_colonne}")
    print("Valeurs manquantes :")
    for colonne, nombre in dict(exploration["valeurs_manquantes"]).items():
        print(f"  {colonne:<15} {nombre}")
    a_convertir = list(exploration["colonnes_a_convertir"])
    print("Colonnes à convertir en nombre :", ", ".join(a_convertir) if a_convertir else "aucune")
    print()


def afficher_bilan(rapport):
    print("=== Bilan du nettoyage ===")
    print(f"Lignes lues     : {rapport['lignes_lues']}")
    print(f"Lignes retenues : {rapport['lignes_retenues']}")
    print("Rejets par motif :")
    if rapport["rejets"]:
        for motif, nombre in sorted(rapport["rejets"].items()):
            print(f"  {motif:<17} {nombre}")
    else:
        print("  aucun")
    taux = calculer_taux_rejet(rapport["lignes_lues"], rapport["rejets"])
    print(f"Taux de rejet   : {format_nombre(taux, 1)} %")
    print(f"Appels API      : {rapport['appels_api']}")
    print()

    statistiques = rapport["resultats"].get("statistiques", {})
    if statistiques.get("panier_moyen") is not None:
        print("=== Statistiques des commandes ===")
        print(f"Panier moyen    : {format_nombre(statistiques['panier_moyen'])} €")
        print(f"Écart-type      : {format_nombre(statistiques['ecart_type'])} €")
        print(f"Au-dessus de la moyenne : {statistiques['nb_au_dessus_de_la_moyenne']} commandes")
        print()

    print("=== Top 5 des villes par chiffre d'affaires ===")
    top_villes = rapport["resultats"].get("top_villes", [])
    if not top_villes:
        print("  aucune commande valide")
    for rang, ville in enumerate(top_villes, start=1):
        population = ville.get("population")
        texte_population = format_nombre(population, 0) if population is not None else "inconnue"
        print(f"  {rang}. {ville['ville']:<15} {format_nombre(ville['chiffre_affaires']):>10} €"
              f"   population : {texte_population}")


def main():
    commandes, exploration, lignes_lues, rejets = lire_et_nettoyer(CHEMIN_CSV)
    commandes, appels_api = enrichir_commandes(commandes)
    resultats = analyser_commandes(commandes)

    rapport = preparer_rapport(lignes_lues, commandes, rejets, appels_api, resultats)
    exporter_rapports(commandes, rapport)

    afficher_exploration(exploration)
    afficher_bilan(rapport)
    print()
    print("Fichiers écrits : rapport.csv et rapport.json")


if __name__ == "__main__":
    main()
