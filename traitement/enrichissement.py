"""Fonctions d'enrichissement géographique des commandes."""
import json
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
