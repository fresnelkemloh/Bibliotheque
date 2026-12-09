from app.core.item import Item

class JeuVideo(Item):
    """Jeu de videos de la collection"""

    _studio: str
    _plateforme: str

    def __init__(self,titre: str,annee: int,studio: str,plateforme: str = "",genre: str = "",identifiant: str | None = None) -> None:
        super().__init__(titre, annee, genre, identifiant)
        self.studio = studio
        self.plateforme = plateforme

    @property
    def studio(self) -> str:
        return self._studio

    @studio.setter
    def studio(self, valeur: str) -> None:
        self._studio = Item._texte_obligatoire(valeur, "Le studio")

    @property
    def plateforme(self) -> str:
        return self._plateforme

    @plateforme.setter
    def plateforme(self, valeur: str) -> None:
        self._plateforme = Item._texte_optionnel(valeur, "La plateforme")

    def details(self) -> str:
        if self.plateforme:
            return f"{self.studio}, {self.plateforme}"
        return self.studio