import json
from typing import Any

from app.core.createurs import CREATEURS
from app.core.exceptions import PersistanceError, BibliothequeError
from app.core.item import Item
from app.core.pret import Pret
from app.core.statut_item import StatutItem


class Gjson:
    """Sauvegarde et garde la collection dans un fichier json"""

    _chemin: str

    def __init__(self, chemin: str) -> None:
        self._chemin = chemin

    @property
    def chemin(self) -> str:
        """Retourne le chemin du fichier JSON"""
        return self._chemin

    def sauvegarder(self, items: list[Item]) -> None:
        """Écrit tous les items dans le fichier JSON"""
        donnees: list[dict[str, Any]] = []
        for item in items:
            entree: dict[str, Any] = {
                "type": item.type_item(),
                "statut": item.statut.name,
                "champs": item.from_dict(),
                "pret": None,
            }
            if item.pret is not None:
                entree["pret"] = item.pret.from_dict()
            donnees.append(entree)

        try:
            with open(self._chemin, "w", encoding="utf-8") as fichier:
                json.dump(donnees, fichier, indent=4, ensure_ascii=False)
        except (FileNotFoundError, PermissionError):
            raise PersistanceError(f"Impossible d'écrire dans le fichier {self._chemin} .")

    def charger(self) -> list[Item]:
        """Lit le fichier JSON et recrée les items"""
        try:
            with open(self._chemin, "r", encoding="utf-8") as fichier:
                donnees = json.load(fichier)
        except FileNotFoundError:
            return []
        except PermissionError:
            raise PersistanceError(f"Accès refusé au fichier {self._chemin}.")
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise PersistanceError(f"Le fichier {self._chemin} est corrompu.")

        if not isinstance(donnees, list):
            raise PersistanceError(f"Le fichier {self._chemin} n'a pas le bon format.")

        items: list[Item] = []
        for numero, entree in enumerate(donnees, start=1):
            items.append(self._entree_vers_item(entree, numero))
        return items

    def _entree_vers_item(self, entree: Any, numero: int) -> Item:
        """Recrée un item à partir d'une entrée du fichier JSON"""
        if not isinstance(entree, dict):
            raise PersistanceError(f"Entrée n {numero} : format invalide.")

        type_item = entree.get("type")
        champs = entree.get("champs")
        pret = entree.get("pret")
        if not isinstance(type_item, str) or type_item not in CREATEURS:
            raise PersistanceError(f"Entrée n {numero} : type d'item inconnu.")
        if not isinstance(champs, dict):
            raise PersistanceError(f"Entrée n {numero} : champs manquants.")
        if pret is not None and not isinstance(pret, dict):
            raise PersistanceError(f"Entrée n {numero} : prêt invalide.")

        try:
            item = CREATEURS[type_item].creer(champs)
            if pret is not None:
                item.preter(Pret(
                    pret.get("emprunteur", ""),
                    pret.get("date_pret", ""),
                    pret.get("date_retour_prevue", ""),
                ))
            if entree.get("statut") == StatutItem.RETIRE.name:
                item.retirer()
        except BibliothequeError as erreur:
            raise PersistanceError(f"Entrée n {numero} : {erreur}")
        return item
