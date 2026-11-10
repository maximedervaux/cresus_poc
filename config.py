"""Paramètres centraux du POC « Crésus » (périmètre défini au §2.1 du MOE)."""
import os
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
SOURCES_DIR = BASE_DIR / "data" / "sources"
SQL_DIR = BASE_DIR / "sql"

# Connexion MySQL locale (conteneur Docker) : URL lue dans le fichier .env, non versionné (cf. .env.example)
load_dotenv(BASE_DIR / ".env")
DB_URL = os.getenv("CRESUS_DB_URL")
if not DB_URL:
    raise RuntimeError("CRESUS_DB_URL absente : copier .env.example en .env et renseigner l'URL MySQL")

# Fenêtre temporelle
DATE_DEBUT = date(2024, 11, 1)        # début de l'historique
DATE_FIN_HISTO = date(2026, 10, 31)   # dernier jour réalisé
HORIZON_JOURS = 30                    # horizon de prévision (MOE §2.1)
DATE_FIN_CALENDRIER = date(2026, 12, 31)

DEVISE_REPORTING = "USD"              # devise de consolidation (MOE §2.2.2)
PARITE_EUR_XAF = 655.957              # parité fixe franc CFA / euro

DEVISES = {
    "EUR": "EURO",
    "CAD": "DOLLAR CANADIEN",
    "XAF": "FRANC CFA BEAC",
    "USD": "DOLLAR AMERICAIN",
}

# seuil_alerte : position minimale (devise locale) sous laquelle la devise est « à faible stock »
FILIALES = [
    {"id_filiale": 1, "nom_filiale": "ZF_BANQUE_FRANCE", "pays": "FRA", "iso2": "FR",
     "zone_geo": "EUROPE", "devise_principale": "EUR", "seuil_alerte": 200e6},
    {"id_filiale": 2, "nom_filiale": "ZF_BANQUE_CANADA", "pays": "CAN", "iso2": "CA",
     "zone_geo": "AMERIQUE_NORD", "devise_principale": "CAD", "seuil_alerte": 100e6},
    {"id_filiale": 3, "nom_filiale": "ZF_BANQUE_COTE_IVOIRE", "pays": "CIV", "iso2": "CI",
     "zone_geo": "AFRIQUE_OUEST", "devise_principale": "XAF", "seuil_alerte": 90e9},
]
