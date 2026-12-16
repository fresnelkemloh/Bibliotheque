from app.core.collection import Collection
from app.core.commande import Commande
from app.core.item import Item
from app.core.pret import Pret


class AjouterItemCommande(Commande):
    _item: Item

    def __init__(self, collection: Collection, item: Item) -> None:
        super().__init__(collection)
        self._item = item

    def executer(self) -> None:
        self._collection.ajouter(self._item)

    def annuler(self) -> None:
        self._collection.supprimer(self._item.identifiant)


class SupprimerItemCommande(Commande):
    _identifiant: str
    _item_supprime: Item | None

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant
        self._item_supprime = None

    def executer(self) -> None:
        self._item_supprime = self._collection.supprimer(self._identifiant)

    def annuler(self) -> None:
        if self._item_supprime is not None:
            self._collection.ajouter(self._item_supprime)


class ModifierItemCommande(Commande):
    _nouvel_item: Item
    _ancien_item: Item | None

    def __init__(self, collection: Collection, nouvel_item: Item) -> None:
        super().__init__(collection)
        self._nouvel_item = nouvel_item
        self._ancien_item = None

    def executer(self) -> None:
        self._ancien_item = self._collection.remplacer(self._nouvel_item)

    def annuler(self) -> None:
        if self._ancien_item is not None:
            self._collection.remplacer(self._ancien_item)


class PreterItemCommande(Commande):
    _identifiant: str
    _pret: Pret

    def __init__(self, collection: Collection, identifiant: str, pret: Pret) -> None:
        super().__init__(collection)
        self._identifiant = identifiant
        self._pret = pret

    def executer(self) -> None:
        item = self._collection.obtenir(self._identifiant)
        item.preter(self._pret)

    def annuler(self) -> None:
        item = self._collection.obtenir(self._identifiant)
        item.retourner()


class RetournerItemCommande(Commande):
    _identifiant: str
    _pret_termine: Pret | None

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant
        self._pret_termine = None

    def executer(self) -> None:
        # On garde le prêt terminé pour pouvoir le remettre
        item = self._collection.obtenir(self._identifiant)
        self._pret_termine = item.retourner()

    def annuler(self) -> None:
        if self._pret_termine is not None:
            item = self._collection.obtenir(self._identifiant)
            item.preter(self._pret_termine)


class RetirerItemCommande(Commande):
    _identifiant: str

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant

    def executer(self) -> None:
        item = self._collection.obtenir(self._identifiant)
        item.retirer()

    def annuler(self) -> None:
        item = self._collection.obtenir(self._identifiant)
        item.remettre_en_circulation()


class RemettreEnCirculationCommande(Commande):
    _identifiant: str

    def __init__(self, collection: Collection, identifiant: str) -> None:
        super().__init__(collection)
        self._identifiant = identifiant

    def executer(self) -> None:
        item = self._collection.obtenir(self._identifiant)
        item.remettre_en_circulation()

    def annuler(self) -> None:
        item = self._collection.obtenir(self._identifiant)
        item.retirer()

    class ImporterItemsCommande(Commande):
        _items: list[Item]

        def __init__(self, collection: Collection, items: list[Item]) -> None:
            super().__init__(collection)
            self._items = items

        def executer(self) -> None:
            for item in self._items:
                self._collection.ajouter(item)

        def annuler(self) -> None:
            for item in self._items:
                self._collection.supprimer(item.identifiant)