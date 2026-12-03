"""Fonctions d'enrichissement géographique des commandes."""
import json
import unicodedata
import pandas as pd
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

API_URL = "https://geo.api.gouv.fr/communes"
DELAI_ATTENTE = 5

def appeler_api(code_postal):
    """Retourne les communes du code postal, ou None si l'appel échoue."""
    parametres = urlencode({
        "codePostal": str(code_postal),
        "fields": "nom,codeDepartement,population",
    })
    url = f"{API_URL}?{parametres}"
    try:
        with urlopen(url, timeout=DELAI_ATTENTE) as reponse:
            if reponse.status != 200:
                return None
            contenu = reponse.read()
        if not contenu.strip():
            return None
        communes = json.loads(contenu)
    except (HTTPError, URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(communes, list) or not communes:
        return None
    return communes

def enrichir_commandes(commandes):
    """Ajoute departement et population, et renvoie le nombre de tentatives API."""
    enrichies = commandes.copy()
    cache = {}
    appels_api = 0
    for code_postal in enrichies["code_postal"].dropna():
        code_postal = str(code_postal).strip()
        if code_postal and code_postal not in cache:
            cache[code_postal] = appeler_api(code_postal)
            appels_api += 1

    def normaliser(nom):
        if pd.isna(nom):
            return ""
        texte = unicodedata.normalize("NFKD", str(nom)).casefold()
        texte = "".join(c if c.isalnum() else " " for c in texte
                        if not unicodedata.combining(c))
        return " ".join(texte.split())

    departements, populations = [], []
    for code_postal, ville in zip(enrichies["code_postal"], enrichies["ville"]):
        commune = None
        if not pd.isna(code_postal):
            communes = cache.get(str(code_postal).strip()) or []
            if len(communes) == 1:
                commune = communes[0]
            elif communes:
                nom_ville = normaliser(ville)
                matches = [c for c in communes if isinstance(c, dict) and nom_ville
                           and normaliser(c.get("nom")) == nom_ville]
                if len(matches) == 1:
                    commune = matches[0]
        if isinstance(commune, dict):
            departement = commune.get("codeDepartement")
            population = commune.get("population")
            departements.append(None if pd.isna(departement) else str(departement))
            populations.append(None if pd.isna(population) else population)
        else:
            departements.append(None)
            populations.append(None)
    enrichies["departement"] = departements
    enrichies["population"] = populations
    return enrichies, appels_api
