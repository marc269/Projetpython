import pandas as pd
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
        df[col] = df[col].str.strip()
    df["ville"] = df["ville"].str.title()
    return df


def explorer(df):
    return {
        "forme": df.shape,
        "colonnes": list(df.columns),
        "types": df.dtypes,
        "valeurs_manquantes": df.isna().sum(),
        "colonnes_a_convertir": colonnes_a_convertir(df),
    }


if __name__ == "__main__":
    df = lire_csv("1_commandes.csv")
    infos = explorer(df)
    print("Forme :", infos["forme"])
    print("Colonnes :", infos["colonnes"])
    print("\nTypes :")
    print(infos["types"])
    print("\nValeurs manquantes :")
    print(infos["valeurs_manquantes"])
    print("\nColonnes à convertir :", infos["colonnes_a_convertir"])
    df_normalise = normaliser_texte(df)
    print("\nVilles différentes AVANT :", df["ville"].nunique())
    print("Villes différentes APRÈS :", df_normalise["ville"].nunique())
    print(df.head())