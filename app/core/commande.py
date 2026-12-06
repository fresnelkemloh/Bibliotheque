from abc import ABC, abstractmethod

from app.core.collection import Collection


class Commande(ABC):
    """"""
    _collection: Collection
    def __init__(self, collection: Collection) -> None:
        self._collection = collection

    @abstractmethod
    def executer(self) -> None:
        pass

    @abstractmethod
    def annuler(self) -> None:
        pass