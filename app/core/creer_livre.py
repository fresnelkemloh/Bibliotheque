from app.core.creer_items import CreerItems
from app.core.item import Item
from app.core.livre import Livre


class CreerLivre(CreerItems):
    """Crée des livres"""

    def creer(self, champs: dict[str, str | int]) -> Item:
        """Crée un livre à partir de ses champs"""
        return Livre(
            titre=self._texte(champs, "titre"),
            annee=self._entier(champs, "annee"),
            auteur=self._texte(champs, "auteur"),
            nb_pages=self._entier(champs, "nb_pages"),
            isbn=self._texte(champs, "isbn"),
            genre=self._texte(champs, "genre"),
            identifiant=self._identifiant(champs),
        )