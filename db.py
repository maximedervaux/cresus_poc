"""Accès à la base MySQL locale cresus_poc (nommée dans l'URL de connexion)."""
import re

from sqlalchemy import create_engine

from config import DB_URL


def get_engine():
    return create_engine(DB_URL, pool_pre_ping=True)


def executer_script_sql(chemin):
    """Exécute un fichier .sql (instructions séparées par « ; » en fin de ligne)."""
    texte = "\n".join(l for l in chemin.read_text(encoding="utf-8").splitlines()
                      if not l.strip().startswith("--"))
    instructions = [s.strip() for s in re.split(r";\s*$", texte, flags=re.M) if s.strip()]
    with get_engine().begin() as conn:
        for instruction in instructions:
            conn.exec_driver_sql(instruction.replace("%", "%%"))  # % littéral pour le driver
