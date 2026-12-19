import csv
from typing import Callable

from app.core.createurs import CREATEURS
from app.core.exceptions import PersistanceError, BibliothequeError
from app.core.item import Item
"""Lecture d'un fichier CSV d'items à importer dans la collection."""
COLONNES_ENTIERES = ("annee", "nb_pages", "duree_minutes")


class LecteurCsv:
    """Lit un fichier CSV et crée les items."""

    def lire(self, chemin: str, progression: Callable[[int], None] | None = None) -> list[Item]:
        """"Lit le fichier CSV et retourne les items créés."""
        try:
            with open(chemin, "r", encoding="utf-8", newline="") as fichier:
                lignes = list(csv.DictReader(fichier))
        except FileNotFoundError:
            raise PersistanceError(f"Le fichier {chemin} est introuvable.")
        except PermissionError:
            raise PersistanceError(f"Accès refusé au fichier {chemin}.")
        except (UnicodeDecodeError, csv.Error):
            raise PersistanceError(f"Le fichier {chemin} n'est pas un CSV valide.")

        items: list[Item] = []
        for numero, ligne in enumerate(lignes, start=2):
            items.append(self._ligne_vers_item(ligne, numero))
            if progression is not None:
                progression(len(items) * 100 // len(lignes))
        return items

    def _ligne_vers_item(self, ligne: dict[str, str], numero: int) -> Item:
        """Crée un item à partir d'une ligne du CSV"""
        type_item = ligne.get("type", "").strip().lower()
        if type_item not in CREATEURS:
            raise PersistanceError(f"Ligne {numero} : type d'item inconnu {type_item}.")

        champs: dict[str, str | int] = {}
        for cle, valeur in ligne.items():
            if cle == "type" or not isinstance(cle, str):
                continue
            if not isinstance(valeur, str):
                continue
            valeur = valeur.strip()
            if valeur == "":
                continue
            if cle in COLONNES_ENTIERES:
                try:
                    champs[cle] = int(valeur)
                except ValueError:
                    raise PersistanceError(
                        f"Ligne {numero} :{cle} doit être un nombre entier."
                    )
            else:
                champs[cle] = valeur

        try:
            return CREATEURS[type_item].creer(champs)
        except BibliothequeError as erreur:
            raise PersistanceError(f"Ligne {numero} : {erreur}")
