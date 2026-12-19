from app.core.exceptions import ItemIntrouvableError, ItemDejaPresentError
from app.core.item import Item
from app.core.statut_item import StatutItem


class Collection:
    """garde et gere les items"""
    _items: dict[str, Item]

    def __init__(self) -> None:
        """Crée une collection"""
        self._items = {}

    def obtenir(self, identifiant: str) -> Item:
        """Retourne l'item en fonction d'un identifaint"""
        if identifiant not in self._items:
            raise ItemIntrouvableError(f"Aucun item avec l'identifiant {identifiant}.")
        return self._items[identifiant]

    def supprimer(self,identifiant: str) -> Item:
        """Retire un item de la collection"""
        item = self.obtenir(identifiant)
        self._items = {cle: valeur for cle, valeur in self._items.items() if cle != identifiant}
        return item

    def ajouter(self, item: Item) -> None:
        """Ajoute un item à la collection"""
        if item.identifiant in self._items:
            raise ItemDejaPresentError(
                f"Un item avec l'identifiant « {item.identifiant} » existe déjà."
            )
        self._items[item.identifiant] = item

    def lister(self) -> list[Item]:
        """Retourne la liste de tous les item"""
        items: list[Item] = []
        for identifiant, item in self._items.items():
            items.append(item)
        return items

    def rechercher(self, texte: str = "", type_item: str = "", statut: StatutItem | None = None) -> list[Item]:
        """Retourne les items en fonction des criteres de recherche"""
        recherche = texte.strip().lower()
        recherche = texte.strip().lower()
        return [item for item in self.lister() if self._correspond(item, recherche, type_item, statut)]

    def remplacer(self, item: Item) -> Item:
        """Remplace un item par sa nouvelle version"""
        ancien = self.obtenir(item.identifiant)
        item.reprendre_etat(ancien)
        self._items[item.identifiant] = item
        return ancien

    def _texte_de_recherche(self, item: Item) -> str:
        """Retourne le texte dans lequel la recherche se fait."""
        emprunteur = ""
        if item.pret is not None:
            emprunteur = item.pret.emprunteur
        return f"{item.titre} {item.createur()} {emprunteur}".lower()

    def _correspond(self, item: Item, recherche: str, type_item: str, statut: StatutItem | None) -> bool:
        """Indique si un item respecte les critères de recherche"""
        if recherche not in self._texte_de_recherche(item):
            return False
        if type_item != "" and item.type_item() != type_item:
            return False
        if statut is not None and item.statut is not statut:
            return False
        return True

    def actualiser_retards(self, journee: str) -> None:
        """Fait passer en retard tous les items prêtés dont la date de retour est dépassée"""
        for item in self.lister():
            item.actualiser_retard(journee)

    def compter_par_statut(self) -> dict[StatutItem, int]:
        """Compte les items de chaque statut"""
        compteurs = {statut: 0 for statut in StatutItem}
        for item in self.lister():
            compteurs[item.statut] += 1
        return compteurs

    def compter_par_type(self) -> dict[str, int]:
        """Compte les items de chaque type"""
        compteurs: dict[str, int] = {}
        for item in self.lister():
            type_item = item.type_item()
            compteurs[type_item] = compteurs.get(type_item, 0) + 1
        return compteurs

    def items_en_retard(self) -> list[Item]:
        """Retourne les items en retard"""
        en_retard = [item for item in self.lister() if item.statut is StatutItem.EN_RETARD]
        return sorted(en_retard, key=Collection._date_retour)

    @staticmethod
    def _date_retour(item: Item) -> str:
        """Retourne la date de retour prévue d'un item ou "" s'il n'est pas creer"""
        if item.pret is None:
            return ""
        return item.pret.date_retour_prevue
