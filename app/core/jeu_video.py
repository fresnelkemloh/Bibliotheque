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
        """Retourne le studio du jeu"""
        return self._studio

    @studio.setter
    def studio(self, valeur: str) -> None:
        """Modifie le studio après validation"""
        self._studio = Item._texte_obligatoire(valeur, "Le studio")

    @property
    def plateforme(self) -> str:
        """Retourne la plateforme du jeu"""
        return self._plateforme

    @plateforme.setter
    def plateforme(self, valeur: str) -> None:
        """Modifie la plateforme après validation"""
        self._plateforme = Item._texte_optionnel(valeur, "La plateforme")

    def details(self) -> str:
        """"Retourne le studio, suivi de la plateforme si elle est connue."""
        if self.plateforme:
            return f"{self.studio}, {self.plateforme}"
        return self.studio

    def createur(self) -> str:
        """Retourne le studio du jeu"""
        return self.studio

    def type_item(self) -> str:
        """Retourne le type de l'item"""
        return "jeu"

    def from_dict(self) -> dict[str, str | int]:
        """Convertit le jeu en dictionnair"""
        champs = super().from_dict()
        champs["studio"] = self.studio
        champs["plateforme"] = self.plateforme
        return champs