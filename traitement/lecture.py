import pandas as pd


def lire_csv(chemin):
    return pd.read_csv(chemin)


if __name__ == "__main__":
    df = lire_csv("1_commandes.csv")
    print("Nombre de lignes et de colonnes :", df.shape)
    print(df.head())