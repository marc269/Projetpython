import json

colonnes_csv = ["reference", "client", "ville", "code_postal", "produit",
    "quantite", "prix_unitaire", "date",
    "total", "departement", "population",
]

def exporter_rapports(commandes, rapport):
    # export CSV avec UTF-8
    commandes[colonnes_csv].to_csv("rapport.csv", index=False, encoding="utf-8")

    # export en JSON avec UTF-8 et  indentation lisible
    with open("rapport.json", "w", encoding="utf-8") as fichier:
        json.dump(rapport, fichier, indent=4)
