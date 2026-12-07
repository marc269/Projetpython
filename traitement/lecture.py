import pandas as pd
import numpy as np
COLONNES_NUMERIQUES = ["quantite", "prix_unitaire"]

def lire_csv(chemin):
            return pd.read_csv(chemin, dtype={"code_postal": str, "reference": str}, skip_blank_lines=False)
def colonnes_a_convertir(df):
    resultat = []
    for col in COLONNES_NUMERIQUES:
        if not pd.api.types.is_numeric_dtype(df[col]):
            resultat.append(col)
    return resultat

def normaliser_texte(df):
    df = df.copy()
    for col in df.columns:
        if not pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].str.strip()
    df["ville"] = df["ville"].str.title()
    return df

def attribuer_motifs(df):
    df = df.copy()
    df["motif"] = None
    ref_vide = df["reference"].isna() | (df["reference"] == "")
    df.loc[ref_vide, "motif"] = "champ_vide"
    doublon = df["reference"].duplicated(keep="first") & ~ref_vide
    df.loc[doublon & df["motif"].isna(), "motif"] = "doublon"
    autres = ["client", "ville", "code_postal", "produit", "quantite", "prix_unitaire", "date"]
    autre_vide = df[autres].isna().any(axis=1) | (df[autres] == "").any(axis=1)
    df.loc[autre_vide & df["motif"].isna(), "motif"] = "champ_vide"
    cp_faux = ~df["code_postal"].str.fullmatch(r"\d{5}", na=False)
    df.loc[cp_faux & df["motif"].isna(), "motif"] = "code_postal"
    quantite = pd.to_numeric(df["quantite"], errors="coerce")
    prix = pd.to_numeric(df["prix_unitaire"], errors="coerce")
    illisible = quantite.isna() | prix.isna()
    df.loc[illisible & df["motif"].isna(), "motif"] = "valeur_illisible"
    aberrante = ~np.isfinite(quantite) | ~np.isfinite(prix) | (quantite <= 0) | (prix <= 0)
    df.loc[aberrante & df["motif"].isna(), "motif"] = "valeur_aberrante"
    return df

def explorer(df):
    return {
        "forme": df.shape,
        "colonnes": list(df.columns),
        "types": df.dtypes,
        "valeurs_manquantes": df.isna().sum(),
        "colonnes_a_convertir": colonnes_a_convertir(df),
    }

def lire_et_nettoyer(chemin_csv):
    df = lire_csv(chemin_csv)
    exploration = explorer(df)
    lignes_lues = len(df)
    df = normaliser_texte(df)
    df = attribuer_motifs(df)
    rejets = df["motif"].value_counts().to_dict()
    commandes = df[df["motif"].isna()].drop(columns="motif").copy()
    commandes["quantite"] = pd.to_numeric(commandes["quantite"])
    commandes["prix_unitaire"] = pd.to_numeric(commandes["prix_unitaire"])
    commandes["total"] = commandes["quantite"] * commandes["prix_unitaire"]
    return commandes, exploration, lignes_lues, rejets

if __name__ == "__main__":
    commandes, exploration, lignes_lues, rejets = lire_et_nettoyer("1_commandes.csv")
    print("Forme :", exploration["forme"])
    print("Colonnes à convertir :", exploration["colonnes_a_convertir"])
    print("Lignes lues :", lignes_lues)
    print("Lignes retenues :", len(commandes))
    print("Rejets par motif :", rejets)
    print("Bilan cohérent :", lignes_lues == len(commandes) + sum(rejets.values()))
    print(commandes.head())
