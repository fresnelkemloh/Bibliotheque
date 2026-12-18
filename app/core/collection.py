from app.core.exceptions import ItemIntrouvableError, ItemDejaPresentError
from app.core.item import Item
from app.core.statut_item import StatutItem


class Collection:
    """garde et gere les items"""
    _items: dict[str, Item]

    def __init__(self) -> None:
        self._items = {}

    def obtenir(self, identifiant: str) -> Item:
        if identifiant not in self._items:
            raise ItemIntrouvableError(f"Aucun item avec l'identifiant {identifiant}.")
        return self._items[identifiant]

    def supprimer(self,identifiant: str) -> Item:
        item = self.obtenir(identifiant)
        self._items = {cle: valeur for cle, valeur in self._items.items() if cle != identifiant}
        return item

    def ajouter(self, item: Item) -> None:
        if item.identifiant in self._items:
            raise ItemDejaPresentError(
                f"Un item avec l'identifiant « {item.identifiant} » existe déjà."
            )
        self._items[item.identifiant] = item

    def lister(self) -> list[Item]:
        items: list[Item] = []
        for identifiant, item in self._items.items():
            items.append(item)
        return items

    def rechercher(self, texte: str = "", type_item: str = "", statut: StatutItem | None = None) -> list[Item]:
        recherche = texte.strip().lower()
        recherche = texte.strip().lower()
        return [item for item in self.lister() if self._correspond(item, recherche, type_item, statut)]

    def remplacer(self, item: Item) -> Item:
        ancien = self.obtenir(item.identifiant)
        item.reprendre_etat(ancien)
        self._items[item.identifiant] = item
        return ancien

    def _texte_de_recherche(self, item: Item) -> str:
        emprunteur = ""
        if item.pret is not None:
            emprunteur = item.pret.emprunteur
        return f"{item.titre} {item.createur()} {emprunteur}".lower()

    def _correspond(self, item: Item, recherche: str, type_item: str, statut: StatutItem | None) -> bool:
        if recherche not in self._texte_de_recherche(item):
            return False
        if type_item != "" and item.type_item() != type_item:
            return False
        if statut is not None and item.statut is not statut:
            return False
        return True

    def actualiser_retards(self, journee: str) -> None:
        for item in self.lister():
            item.actualiser_retard(journee)

    def compter_par_statut(self) -> dict[StatutItem, int]:
        compteurs = {statut: 0 for statut in StatutItem}
        for item in self.lister():
            compteurs[item.statut] += 1
        return compteurs

    def compter_par_type(self) -> dict[str, int]:
        compteurs: dict[str, int] = {}
        for item in self.lister():
            type_item = item.type_item()
            compteurs[type_item] = compteurs.get(type_item, 0) + 1
        return compteurs

    def items_en_retard(self) -> list[Item]:
        en_retard = [item for item in self.lister() if item.statut is StatutItem.EN_RETARD]
        return sorted(en_retard, key=Collection._date_retour)

    @staticmethod
    def _date_retour(item: Item) -> str:
        if item.pret is None:
            return ""
        return item.pret.date_retour_prevue
