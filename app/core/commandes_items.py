from app.core.collection import Collection
from app.core.commande import Commande
from app.core.item import Item
from app.core.pret import Pret


class AjouterItemCommande(Commande):
    """Ajoute un item à la collection. Annuler le supprime."""
    _item: Item

    def __init__(self, collection: Collection, item: Item) -> None:
        super().__init__(collection)
        self._item = item

    def executer(self) -> None:
        """Ajoute l'item à la collection."""
        self._collection.ajouter(self._item)

    def annuler(self) -> None:
        """Supprime l'item qui a été ajouté"""
        self._collection.supprimer(self._item.identifiant)


class SupprimerItemCommande(Commande):
    """Supprime un item de la collection. Annuler le remet dans la collection."""
    _identifiant: str
    _item_supprime: Item | None

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant
        self._item_supprime = None

    def executer(self) -> None:
        """Supprime l'item et le garde pour pouvoir le remettre."""
        self._item_supprime = self._collection.supprimer(self._identifiant)

    def annuler(self) -> None:
        """Remet dans la collection l'item supprimé"""
        if self._item_supprime is not None:
            self._collection.ajouter(self._item_supprime)


class ModifierItemCommande(Commande):
    """Remplace un item par sa nouvelle version. Annuler remet l'ancienne version."""
    _nouvel_item: Item
    _ancien_item: Item | None

    def __init__(self, collection: Collection, nouvel_item: Item) -> None:
        super().__init__(collection)
        self._nouvel_item = nouvel_item
        self._ancien_item = None

    def executer(self) -> None:
        """Remplace l'item et garde l'ancienne version pour pouvoir la remettre"""
        self._ancien_item = self._collection.remplacer(self._nouvel_item)

    def annuler(self) -> None:
        """Remet l'ancienne version de l'item."""
        if self._ancien_item is not None:
            self._collection.remplacer(self._ancien_item)


class PreterItemCommande(Commande):
    """Prête un item. Annuler enregistre son retour."""
    _identifiant: str
    _pret: Pret

    def __init__(self, collection: Collection, identifiant: str, pret: Pret) -> None:
        super().__init__(collection)
        self._identifiant = identifiant
        self._pret = pret

    def executer(self) -> None:
        """Prête l'item"""
        item = self._collection.obtenir(self._identifiant)
        item.preter(self._pret)

    def annuler(self) -> None:
        """annule le pret"""
        item = self._collection.obtenir(self._identifiant)
        item.retourner()


class RetournerItemCommande(Commande):
    """Enregistre le retour d'un item prêté. Annuler remet le même prêt."""
    _identifiant: str
    _pret_termine: Pret | None

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant
        self._pret_termine = None

    def executer(self) -> None:
        """Enregistre le retour de l'item"""
        # On garde le prêt terminé pour pouvoir le remettre
        item = self._collection.obtenir(self._identifiant)
        self._pret_termine = item.retourner()

    def annuler(self) -> None:
        """Remet le prêt qui venait de se terminer."""
        if self._pret_termine is not None:
            item = self._collection.obtenir(self._identifiant)
            item.preter(self._pret_termine)


class RetirerItemCommande(Commande):
    """Retire un item de la circulation. Annuler le remet en circulation."""
    _identifiant: str

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant

    def executer(self) -> None:
        """Retire l'item de la circulation"""
        item = self._collection.obtenir(self._identifiant)
        item.retirer()

    def annuler(self) -> None:
        """Remet l'item en circulation."""
        item = self._collection.obtenir(self._identifiant)
        item.remettre_en_circulation()


class RemettreEnCirculationCommande(Commande):
    """Remet en circulation un item retiré. Annuler le retire de nouveau"""
    _identifiant: str

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant

    def executer(self) -> None:
        """Remet l'item en circulation."""
        item = self._collection.obtenir(self._identifiant)
        item.remettre_en_circulation()

    def annuler(self) -> None:
        """Retire l'item de nouveau"""
        item = self._collection.obtenir(self._identifiant)
        item.retirer()

class ImporterItemsCommande(Commande):
    """"Ajoute d'un coup tous les items lus dans un fichier CSV. Annuler les supprime tous"""
    _items: list[Item]

    def __init__(self, collection: Collection, items: list[Item]) -> None:
        super().__init__(collection)
        self._items = items

    def executer(self) -> None:
        """Ajoute tous les items à la collection"""
        for item in self._items:
            self._collection.ajouter(item)

    def annuler(self) -> None:
        """Supprime tous les items qui ont été importés"""
        for item in self._items:
            self._collection.supprimer(item.identifiant)