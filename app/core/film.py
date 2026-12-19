from app.core.item import Item

class Film(Item):
    """Film de la collection"""
    _realisateur: str
    _duree_minutes: int

    def __init__(self,titre: str,annee: int,realisateur: str,duree_minutes: int,genre: str = "",identifiant: str | None = None) -> None:
        super().__init__(titre, annee, genre, identifiant)
        self.realisateur = realisateur
        self.duree_minutes = duree_minutes

    @property
    def realisateur(self) -> str:
        """Retourne le réalisateur du film"""
        return self._realisateur
    @realisateur.setter
    def realisateur(self, valeur: str) -> None:
        """Modifie le réalisateur après validation"""
        self._realisateur = Item._texte_obligatoire(valeur, "Le réalisateur")

    @property
    def duree_minutes(self) -> int:
        """Retourne la durée du film, en minutes"""
        return self._duree_minutes
    @duree_minutes.setter
    def duree_minutes(self, valeur: int) -> None:
        """Modifie la durée après validation."""
        self._duree_minutes = Item._entier_positif(valeur, "La durée")

    def details(self) -> str:
        """Retourne le réalisateur et la durée"""
        return f"{self.realisateur}, {self.duree_minutes} min"

    def createur(self) -> str:
        """Retourne le réalisateur du film"""
        return self.realisateur

    def type_item(self) -> str:
        """Retourne le type de l'item"""
        return "film"

    def from_dict(self) -> dict[str, str | int]:
        """Convertit le film en dictionnaire"""
        champs = super().from_dict()
        champs["realisateur"] = self.realisateur
        champs["duree_minutes"] = self.duree_minutes
        return champs