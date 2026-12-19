from app.core.creer_items import CreerItems
from app.core.item import Item
from app.core.jeu_video import JeuVideo


class CreerJeuVideo(CreerItems):
    """Crée des jeux vidéo"""

    def creer(self, champs: dict[str, str | int]) -> Item:
        """Crée un jeu vidéo à partir de ses champs"""
        return JeuVideo(
            titre=self._texte(champs, "titre"),
            annee=self._entier(champs, "annee"),
            studio=self._texte(champs, "studio"),
            plateforme=self._texte(champs, "plateforme"),
            genre=self._texte(champs, "genre"),
            identifiant=self._identifiant(champs),
        )