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
        """Retourne l'identifiant unique de l'item"""
        return self._identifiant

    @property
    def titre(self) -> str:
        """Retourne le titre de l'item"""
        return self._titre

    @titre.setter
    def titre(self, valeur: str) -> None:
        """Modifie le titre après validation"""
        self._titre = Item._texte_obligatoire(valeur, "Le titre")

    @property
    def annee(self) -> int:
        """Retourne l'année de sortie de l'item"""
        return self._annee

    @annee.setter
    def annee(self, valeur: int) -> None:
        """Modifie l'année après validation."""
        self._annee = Item._entier_positif(valeur, "L'année")

    @property
    def genre(self) -> str:
        """Retourne le genre de l'item"""
        return self._genre

    @genre.setter
    def genre(self, valeur: str) -> None:
        """Modifie le genre après validation"""
        self._genre = Item._texte_optionnel(valeur, "Le genre")

    @property
    def statut(self) -> StatutItem:
        """Retourne le statut de l'item"""
        return self._statut

    @property
    def pret(self) -> Pret | None:
        """Retourne le prêt en cours"""
        return self._pret

    def preter(self, pret: Pret) -> None:
        """"Prête l'item : il passe de DISPONIBLE à PRETE"""
        if self._statut is not StatutItem.DISPONIBLE:
            raise ActionInvalideError(
                f"{self.titre} ne peut pas être prêté "
                f"statut actuel de l'item : {self._statut.name}." )
        self._pret = pret
        self._statut = StatutItem.PRETE

    def retourner(self) -> Pret:
        """Enregistre le retour de l'item"""
        if self._pret is None:
            raise ActionInvalideError(
                f"{self.titre} ne peut pas être retourné "
                f"statut actuel de l'item: {self._statut.name}.")
        pret_termine = self._pret
        self._pret = None
        self._statut = StatutItem.DISPONIBLE
        return pret_termine

    def retirer(self) -> None:
        """Retire l'item de la circulation"""
        if self._statut is not StatutItem.DISPONIBLE:
            raise ActionInvalideError(
                f"{self.titre} ne peut pas être retiré "
                f"statut actuel de l'item: {self._statut.name}.")
        self._statut = StatutItem.RETIRE

    def remettre_en_circulation(self) -> None:
        """Remet en circulation un item retiré"""
        if self._statut is not StatutItem.RETIRE:
            raise ActionInvalideError(
                f"{self.titre} n'est pas retiré de la circulation "
                f"statut actuel de l'item : {self._statut.name}.")
        self._statut = StatutItem.DISPONIBLE

    def actualiser_retard(self, journee: str) -> None:
        """Fait passer l'item de PRETE à EN_RETARD si sa date de retour est dépassée"""
        if self._statut is StatutItem.PRETE and self._pret is not None:
            if self._pret.est_en_retard(journee):
                self._statut = StatutItem.EN_RETARD

    def reprendre_etat(self, autre: "Item") -> None:
        """Copie le statut et le prêt d'un autre item"""
        self._statut = autre.statut
        self._pret = autre.pret

    @abstractmethod
    def createur(self) -> str:
        """Retourne le créateur de l'item"""
        pass

    @abstractmethod
    def type_item(self) -> str:
        """Retourne le type de l'item"""
        pass

    def from_dict(self) -> dict[str, str | int]:
        """Convertit les champs communs de l'item en dictionnaire, pour la sauvegarde"""
        return {
            "identifiant": self.identifiant,
            "titre": self.titre,
            "annee": self.annee,
            "genre": self.genre,
        }

    @abstractmethod
    def details(self) -> str:
        """Retourne une courte description des champs propres au type d'item."""
        pass

    @staticmethod
    def _choisir_identifiant(identifiant: str | None) -> str:
        """Choisit l'identifiant d'un nouvel item"""
        if identifiant is None:
            Item.dernier_numero += 1  # modification via la classe
            return str(Item.dernier_numero)
        identifiant = Item._texte_obligatoire(identifiant, "L'identifiant")
        if identifiant.isdigit() and int(identifiant) > Item.dernier_numero:
            Item.dernier_numero = int(identifiant)
        return identifiant

    @staticmethod
    def _entier_positif(valeur: int, nom_champ: str) -> int:
        """Vérifie qu'une valeur est un entier plus grand que 0"""
        if not isinstance(valeur, int) or valeur <= 0:
            raise DonneeInvalideError(f"{nom_champ} doit être un nombre entier plus grand que 0.")
        return valeur

    @staticmethod
    def _texte_optionnel(valeur: str, nom_champ: str) -> str:
        """Vérifie qu'une valeur est du texte"""
        if not isinstance(valeur, str):
            raise DonneeInvalideError(f"{nom_champ} doit être du texte.")
        return valeur.strip()

    @staticmethod
    def _texte_obligatoire(valeur: str, nom_champ: str) -> str:
        """Vérifie qu'une valeur est du texte non vide"""
        if not isinstance(valeur, str) or not valeur.strip():
            raise DonneeInvalideError(f"{nom_champ} ne peut pas être vide.")
        return valeur.strip()