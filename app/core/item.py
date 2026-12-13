from abc import ABC, abstractmethod

from app.core.exceptions import ActionInvalideError, DonneeInvalideError
from app.core.pret import Pret
from app.core.statut_item import StatutItem


class Item(ABC):
    """Classe abstraite pour un object de la collection"""
    dernier_numero: int = 0
    _identifiant: str
    _titre: str
    _annee: int
    _genre: str
    _statut: StatutItem
    _pret: Pret | None

    def __init__(self, titre: str,annee: int,genre: str = "",identifiant: str | None = None) -> None:
        self._identifiant = Item._choisir_identifiant(identifiant)
        self.titre = titre
        self.annee = annee
        self.genre = genre
        self._statut = StatutItem.DISPONIBLE
        self._pret = None

    @property
    def identifiant(self) -> str:
        return self._identifiant

    @property
    def titre(self) -> str:
        return self._titre

    @titre.setter
    def titre(self, valeur: str) -> None:
        self._titre = Item._texte_obligatoire(valeur, "Le titre")

    @property
    def annee(self) -> int:
        return self._annee

    @annee.setter
    def annee(self, valeur: int) -> None:
        self._annee = Item._entier_positif(valeur, "L'année")

    @property
    def genre(self) -> str:
        return self._genre

    @genre.setter
    def genre(self, valeur: str) -> None:
        self._genre = Item._texte_optionnel(valeur, "Le genre")

    @property
    def statut(self) -> StatutItem:
        return self._statut

    @property
    def pret(self) -> Pret | None:
        return self._pret

    def preter(self, pret: Pret) -> None:
        if self._statut is not StatutItem.DISPONIBLE:
            raise ActionInvalideError(
                f"{self.titre} ne peut pas être prêté "
                f"statut actuel de l'item : {self._statut.name}." )
        self._pret = pret
        self._statut = StatutItem.PRETE

    def retourner(self) -> Pret:
        if self._pret is None:
            raise ActionInvalideError(
                f"{self.titre} ne peut pas être retourné "
                f"statut actuel de l'item: {self._statut.name}.")
        pret_termine = self._pret
        self._pret = None
        self._statut = StatutItem.DISPONIBLE
        return pret_termine

    def retirer(self) -> None:
        if self._statut is not StatutItem.DISPONIBLE:
            raise ActionInvalideError(
                f"{self.titre} ne peut pas être retiré "
                f"statut actuel de l'item: {self._statut.name}.")
        self._statut = StatutItem.RETIRE

    def remettre_en_circulation(self) -> None:
        if self._statut is not StatutItem.RETIRE:
            raise ActionInvalideError(
                f"{self.titre} n'est pas retiré de la circulation "
                f"statut actuel de l'item : {self._statut.name}.")
        self._statut = StatutItem.DISPONIBLE

    def actualiser_retard(self, journee: str) -> None:
        if self._statut is StatutItem.PRETE and self._pret is not None:
            if self._pret.est_en_retard(journee):
                self._statut = StatutItem.EN_RETARD

    def reprendre_etat(self, autre: "Item") -> None:
        self._statut = autre.statut
        self._pret = autre.pret

    @abstractmethod
    def createur(self) -> str:
        pass

    @abstractmethod
    def type_item(self) -> str:
        pass

    def from_dict(self) -> dict[str, str | int]:
        return {
            "identifiant": self.identifiant,
            "titre": self.titre,
            "annee": self.annee,
            "genre": self.genre,
        }

    @abstractmethod
    def details(self) -> str:
        pass

    @staticmethod
    def _choisir_identifiant(identifiant: str | None) -> str:
        if identifiant is None:
            Item.dernier_numero += 1  # modification via la classe
            return str(Item.dernier_numero)
        identifiant = Item._texte_obligatoire(identifiant, "L'identifiant")
        if identifiant.isdigit() and int(identifiant) > Item.dernier_numero:
            Item.dernier_numero = int(identifiant)
        return identifiant

    @staticmethod
    def _entier_positif(valeur: int, nom_champ: str) -> int:
        if not isinstance(valeur, int) or valeur <= 0:
            raise DonneeInvalideError(f"{nom_champ} doit être un nombre entier plus grand que 0.")
        return valeur

    @staticmethod
    def _texte_optionnel(valeur: str, nom_champ: str) -> str:
        if not isinstance(valeur, str):
            raise DonneeInvalideError(f"{nom_champ} doit être du texte.")
        return valeur.strip()

    @staticmethod
    def _texte_obligatoire(valeur: str, nom_champ: str) -> str:
        if not isinstance(valeur, str) or not valeur.strip():
            raise DonneeInvalideError(f"{nom_champ} ne peut pas être vide.")
        return valeur.strip()