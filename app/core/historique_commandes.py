from app.core.commande import Commande
from app.core.exceptions import ActionInvalideError


class HistoriqueCommandes:
    """ Gere et Conserve les commandes effectuer"""

    _a_annuler: list[Commande]
    _a_refaire: list[Commande]

    def __init__(self) -> None:
        self._a_annuler = []
        self._a_refaire = []

    def executer(self, commande: Commande) -> None:
        """Exécute la commande et la garde dans l'historique."""
        commande.executer()
        self._a_annuler.append(commande)
        self._a_refaire.clear()

    def refaire(self) -> None:
        """Refait la dernière commande annulée."""
        if not self._a_refaire:
            raise ActionInvalideError("Il n'y a aucune action à rétablir.")
        commande = self._a_refaire[-1]
        commande.executer()
        self._a_refaire.pop()
        self._a_annuler.append(commande)

    def annuler(self) -> None:
        """Défait la dernière commande faite."""
        if not self._a_annuler:
            raise ActionInvalideError("Il n'y a aucune action à annuler.")
        commande = self._a_annuler[-1]
        commande.annuler()
        self._a_annuler.pop()
        self._a_refaire.append(commande)

    def vider(self) -> None:
        """Efface tout l'historique"""
        self._a_annuler = []
        self._a_refaire = []

    @property
    def peut_annuler(self) -> bool:
        """Retourne True s'il y a au moins une commande à annuler"""
        return len(self._a_annuler) > 0

    @property
    def peut_refaire(self) -> bool:
        """Retourne True s'il y a au moins une commande à rétablir"""
        return len(self._a_refaire) > 0