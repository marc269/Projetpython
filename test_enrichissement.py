"""Tests de l'enrichissement géographique sans appel réel au réseau."""
import unittest
from unittest.mock import patch

import pandas as pd
import requests

from traitement.enrichissement import (
    API_URL,
    DELAI_ATTENTE,
    appeler_api,
    enrichir_commandes,
)


class FausseReponse:
    """Réponse HTTP minimale permettant de simuler l'API géographique."""

    def __init__(self, status_code, contenu=None, erreur_json=None):
        self.status_code = status_code
        self.contenu = contenu
        self.erreur_json = erreur_json
        self.json_calls = 0

    def json(self):
        self.json_calls += 1
        if self.erreur_json:
            raise self.erreur_json
        return self.contenu


class AppelerApiTests(unittest.TestCase):
    @patch("traitement.enrichissement.requests.get")
    def test_appeler_api_parse_une_reponse_200(self, get):
        communes = [{"nom": "Nice", "codeDepartement": "06", "population": 342669}]
        reponse = FausseReponse(200, communes)
        get.return_value = reponse

        resultat = appeler_api("06000")

        self.assertEqual(resultat, communes)
        get.assert_called_once_with(
            API_URL,
            params={
                "codePostal": "06000",
                "fields": "nom,codeDepartement,population",
            },
            timeout=DELAI_ATTENTE,
        )
        self.assertEqual(reponse.json_calls, 1)

    @patch("traitement.enrichissement.requests.get")
    def test_appeler_api_ne_lit_pas_le_json_si_le_statut_n_est_pas_200(self, get):
        reponse = FausseReponse(503, [{"nom": "Nice"}])
        get.return_value = reponse

        resultat = appeler_api("06000")

        self.assertIsNone(resultat)
        self.assertEqual(reponse.json_calls, 0)

    @patch("traitement.enrichissement.requests.get")
    def test_appeler_api_retourne_none_sur_une_erreur_reseau(self, get):
        get.side_effect = requests.Timeout("délai dépassé")

        self.assertIsNone(appeler_api("06000"))

    @patch("traitement.enrichissement.requests.get")
    def test_appeler_api_retourne_none_sur_un_json_invalide(self, get):
        reponse = FausseReponse(200, erreur_json=ValueError("JSON invalide"))
        get.return_value = reponse

        self.assertIsNone(appeler_api("06000"))

    @patch("traitement.enrichissement.requests.get")
    def test_appeler_api_refuse_une_reponse_qui_n_est_pas_une_liste(self, get):
        get.return_value = FausseReponse(200, {"erreur": "format inattendu"})

        self.assertIsNone(appeler_api("06000"))

    @patch("traitement.enrichissement.appeler_api")
    def test_enrichir_commandes_met_en_cache_et_normalise_les_villes(self, api):
        api.return_value = [
            {"nom": "Nice", "codeDepartement": "06", "population": 342669},
            {"nom": "La Trinité", "codeDepartement": "06", "population": 10000},
        ]
        commandes = pd.DataFrame(
            {
                "code_postal": ["06000", "06000", "06000", None],
                "ville": ["NICE", "La Trinite", "Ville inconnue", "Nice"],
            }
        )

        resultat, nombre_appels = enrichir_commandes(commandes)

        self.assertEqual(nombre_appels, 1)
        api.assert_called_once_with("06000")
        self.assertEqual(len(resultat), len(commandes))
        self.assertEqual(resultat["departement"].iloc[:2].tolist(), ["06", "06"])
        self.assertTrue(resultat["departement"].iloc[2:].isna().all())
        self.assertEqual(resultat["population"].iloc[:2].tolist(), [342669, 10000])
        self.assertTrue(resultat["population"].iloc[2:].isna().all())
        self.assertEqual(commandes.columns.tolist(), ["code_postal", "ville"])


if __name__ == "__main__":
    unittest.main()
