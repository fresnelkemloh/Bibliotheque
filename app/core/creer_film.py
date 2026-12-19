from app.core.creer_items import CreerItems
from app.core.film import Film
from app.core.item import Item


class CreerFilm(CreerItems):
    """Crée des films"""

    def creer(self, champs: dict[str, str | int]) -> Item:
        """Crée un film à partir de ses champs"""
        return Film(
            titre=self._texte(champs, "titre"),
            annee=self._entier(champs, "annee"),
            realisateur=self._texte(champs, "realisateur"),
            duree_minutes=self._entier(champs, "duree_minutes"),
            genre=self._texte(champs, "genre"),
            identifiant=self._identifiant(champs),
        )