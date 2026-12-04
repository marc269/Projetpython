import pandas as pd


def lire_csv(chemin):
        return pd.read_csv(chemin, dtype={"code_postal": str, "reference": str})

def explorer(df):
    return {
        "forme": df.shape,
        "colonnes": list(df.columns),
        "types": df.dtypes,
        "manquants": df.isna().sum(),
    }


if __name__ == "__main__":
    df = lire_csv("1_commandes.csv")
    infos = explorer(df)
    print("Forme :", infos["forme"])
    print("Colonnes :", infos["colonnes"])
    print("\nTypes :")
    print(infos["types"])
    print("\nValeurs manquantes :")
    print(infos["manquants"])
    print(df.head())