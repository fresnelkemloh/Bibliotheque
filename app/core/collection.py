from app.core.exceptions import ItemIntrouvableError
from app.core.item import Item


class Collection:
    """garde et gere les items"""
    _items: dict[str, Item]

    def __init__(self) -> None:
        self._items = {}

    def supprimer(self,identifiant: str) -> Item:
        if identifiant not in self._items:
            raise ItemIntrouvableError(f"Aucun item avec l'id {identifiant}")
        return self._items.pop(identifiant)