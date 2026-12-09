from app.core.exceptions import ItemIntrouvableError, ItemDejaPresentError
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

    def ajouter(self, item: Item) -> None:
        if item.identifiant in self._items:
            raise ItemDejaPresentError(
                f"Un item avec l'identifiant « {item.identifiant} » existe déjà."
            )
        self._items[item.identifiant] = item

    def rechercher(self, texte: str) -> list[Item]:
        recherche = texte.strip().lower()
        resultats: list[Item] = []
        for item in self._items.values():
            if recherche in self._texte_de_recherche(item):
                resultats.append(item)
        return resultats

    def _texte_de_recherche(self, item: Item) -> str:
        emprunteur = ""
        if item.pret is not None:
            emprunteur = item.pret.emprunteur
        return f"{item.titre} {item.details()} {emprunteur}".lower()