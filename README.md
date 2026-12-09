# Commandes e-commerce : nettoyage, enrichissement et analyse

Projet Python (sujet 1). Le programme lit un fichier brut de commandes (`donnees.csv`), écarte les lignes inutilisables en comptant chaque rejet par motif, puis ajoute à chaque commande le département et la population de sa commune grâce à l'API publique [geo.api.gouv.fr](https://geo.api.gouv.fr/communes). Il calcule ensuite le chiffre d'affaires par département et les statistiques des paniers, puis classe les villes.

## Installation

Il faut Python 3.10 ou plus récent et une connexion internet (pour l'API).

```bash
git clone https://github.com/marc269/Projetpython.git
cd Projetpython
python -m venv .venv
```

Activer l'environnement :

- Windows (PowerShell) : `.venv\Scripts\Activate.ps1`
- macOS / Linux : `source .venv/bin/activate`

Puis installer les dépendances :

```bash
pip install -r requirements.txt
```

## Lancement

```bash
python main.py
```

Aucune modification du CSV n'est nécessaire : tout le nettoyage est fait par le code.

## Ce que produit le programme

| Sortie | Contenu |
|---|---|
| `rapport.csv` | Une ligne par commande valide : les 8 colonnes d'origine, puis `total`, `departement` et `population`. Le code postal reste du texte (`06000`). |
| `rapport.json` | `source`, `lignes_lues`, `lignes_retenues`, `rejets` (détail par motif), `appels_api` et `resultats` (CA par département, statistiques, top 5 des villes). |
| Console | Forme, colonnes, types, valeurs manquantes et colonnes à convertir, puis lignes lues et retenues, rejets par motif, taux de rejet et top 5 des villes. |

## Organisation du code

```
main.py                     point d'entrée : enchaîne les étapes et affiche le bilan
donnees.csv                 fichier fourni (1_commandes.csv), jamais modifié à la main
traitement/
├── lecture.py              lire_et_nettoyer : lecture, exploration, nettoyage, total
├── enrichissement.py       appeler_api, enrichir_commandes : département et population
├── analyse.py              analyser_commandes : groupby, calculs NumPy, classement
└── export.py               exporter_rapports : écriture de rapport.csv et rapport.json
test_main.py                test de main.py avec des modules simulés
test_enrichissement.py      tests de l'API avec un réseau simulé
test_export.py              tests de l'écriture des rapports
tests/mini_commandes.csv    petit CSV de test pour la lecture
```

Les tests ne demandent pas de connexion :

```bash
python test_main.py
python test_enrichissement.py
python test_export.py
```

`test_main.py` vérifie l'assemblage : il remplace les quatre modules par des versions simulées (3 lignes lues, 1 retenue, 2 rejets) et contrôle que le bilan affiche un taux de rejet de 66,7 %.

## Choix de nettoyage

Chaque ligne reçoit **un seul motif** de rejet, testé dans cet ordre :

1. référence vide → `champ_vide`
2. référence déjà vue → `doublon`
3. autre champ obligatoire vide → `champ_vide`
4. code postal qui n'est pas composé de 5 chiffres → `code_postal`
5. quantité ou prix non numérique → `valeur_illisible`
6. quantité ou prix nul, négatif ou infini → `valeur_aberrante`

L'ordre compte : un champ vide testé après la conversion serait compté comme « illisible », et le détail des rejets serait faux sans qu'aucune erreur ne s'affiche.

Le code postal n'est jamais converti en nombre : `int("06000")` donnerait `6000` et l'API ne trouverait aucune commune des Alpes-Maritimes.

### Pourquoi dédoublonner par référence

La référence (`CMD-xxxx`) est l'identifiant de la commande : deux lignes avec la même référence sont la même commande saisie deux fois. On garde la **première** occurrence et on rejette les suivantes comme `doublon`. Les espaces et la casse sont normalisés **avant** la comparaison : sinon, `CMD-2017` et ` cmd-2017 ` passeraient pour deux commandes.

On ne dédoublonne pas sur l'ensemble des colonnes. Une commande ressaisie avec une petite différence (une faute dans la ville, par exemple) serait alors comptée deux fois dans le chiffre d'affaires. À l'inverse, deux commandes différentes peuvent avoir le même client, le même produit et la même date : seule la référence permet de les distinguer.

### Appels à l'API

L'API n'est interrogée qu'**une fois par code postal distinct** (40 appels au lieu de 278) et les réponses sont rangées dans un dictionnaire. Un code postal peut couvrir plusieurs communes : on retient celle dont le nom correspond à la ville de la commande, après normalisation des accents et de la casse (`Besancon` correspond à `Besançon`). Si l'API ne répond pas ou si aucune commune ne correspond, la commande est gardée avec `departement` et `population` vides.

## Résultats obtenus

Sur les 302 lignes du fichier, 278 commandes sont retenues et 24 rejetées (taux de rejet de 7,9 %) :

| Motif | Lignes |
|---|---|
| `champ_vide` | 8 |
| `doublon` | 7 |
| `code_postal` | 4 |
| `valeur_aberrante` | 3 |
| `valeur_illisible` | 2 |

Le chiffre d'affaires total est de 37 236,90 €. Le panier moyen est de 133,95 € et l'écart-type de 147,59 € : les paniers sont très dispersés, car quelques commandes d'écrans à 249 € côtoient des câbles à 12,50 €. 87 commandes sont au-dessus de la moyenne.

### Top 5 des villes par chiffre d'affaires

| Rang | Ville | Chiffre d'affaires | Population | CA pour 1 000 habitants |
|---|---|---|---|---|
| 1 | Angers | 2 385,10 € | 159 022 | 15,00 € |
| 2 | Besancon | 1 865,80 € | 118 489 | 15,75 € |
| 3 | Nice | 1 772,20 € | 357 737 | 4,95 € |
| 4 | Nancy | 1 676,50 € | 103 671 | 16,17 € |
| 5 | Tours | 1 506,00 € | 139 259 | 10,81 € |

Les populations sont celles renvoyées par l'API au moment de l'exécution. Elles peuvent varier légèrement d'une année à l'autre.

### Le chiffre d'affaires est-il proportionnel à la population ?

**Non.** Si c'était le cas, le CA par habitant serait à peu près le même dans toutes les villes. Or il varie du simple au triple dans le top 5 :

- Nice compte environ 3,5 fois plus d'habitants que Nancy mais réalise un chiffre d'affaires comparable (1 772 € contre 1 677 €). Son CA par habitant est donc plus de trois fois plus faible.
- Angers, deux fois moins peuplée que Nice, arrive en tête.
- Paris, de loin la ville la plus peuplée du fichier, ne figure pas dans le top 5.

Sur les 40 villes, la corrélation entre chiffre d'affaires et population est d'environ 0,05, donc quasi nulle. Le chiffre d'affaires d'une ville dépend surtout du **nombre de commandes** passées et du **prix des produits** commandés (Angers a 14 commandes, Nice 8). Avec moins de 300 commandes réparties sur 40 villes, chaque ville n'en compte qu'une dizaine. Une seule commande d'écrans suffit donc à faire monter une ville dans le classement.

## En cas de problème

- **`ModuleNotFoundError: pandas`** : l'environnement virtuel n'est pas activé, ou `pip install -r requirements.txt` n'a pas été lancé.
- **API lente ou indisponible** : chaque appel attend au plus 5 secondes. En cas d'échec, le programme continue et laisse `departement` et `population` vides. Ces commandes sont regroupées sous « Inconnu » dans le CA par département. Relancer `python main.py` quand le réseau est revenu.
