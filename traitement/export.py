import json

colonnes_csv = ["reference", "client", "ville", "code_postal", "produit",
    "quantite", "prix_unitaire", "date",
    "total", "departement", "population",
]

def exporter_rapports(commandes, rapport):
    # export CSV avec UTF-8
    commandes[colonnes_csv].to_csv("rapport.csv", index=False, encoding="utf-8")
