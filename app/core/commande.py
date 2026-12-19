from abc import ABC, abstractmethod

from app.core.collection import Collection


class Commande(ABC):
    """Action sur la collection qu'on peut exécuter puis annuler"""
    _collection: Collection
    def __init__(self, collection: Collection) -> None:
        """Crée une commande qui agit sur une collection."""
        self._collection = collection

    @abstractmethod
    def executer(self) -> None:
        """Fait l'action sur la collection."""
        pass

    @abstractmethod
    def annuler(self) -> None:
        """Annule l'action"""
        pass