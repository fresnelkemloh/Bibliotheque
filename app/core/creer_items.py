from abc import ABC, abstractmethod

from app.core.exceptions import DonneeInvalideError
from app.core.item import Item


class CreerItems(ABC):
    """Pour creer les items"""

    @abstractmethod
    def creer(self, champs: dict[str, str | int]) -> Item:
        """Crée un item à partir de ses champs."""
        pass

    def _texte(self, champs: dict[str, str | int], cle: str) -> str:
        """Retourne la valeur texte d'un champ"""
        valeur = champs.get(cle, "")
        if not isinstance(valeur, str):
            raise DonneeInvalideError(f"Le champ {cle} doit être du texte.")
        return valeur

    def _entier(self, champs: dict[str, str | int], cle: str) -> int:
        """Retourne la valeur entière d'un champ"""
        valeur = champs.get(cle)
        if not isinstance(valeur, int):
            raise DonneeInvalideError(f"Le champ {cle} doit être un nombre entier.")
        return valeur

    def _identifiant(self, champs: dict[str, str | int]) -> str | None:
        """Retourne l'identifiant du champ identifiant"""
        valeur = champs.get("identifiant")
        if valeur is None:
            return None
        if not isinstance(valeur, str):
            raise DonneeInvalideError("Le champ identifiant doit être du texte.")
        return valeur