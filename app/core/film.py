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
        return self._realisateur
    @realisateur.setter
    def realisateur(self, valeur: str) -> None:
        self._realisateur = Item._texte_obligatoire(valeur, "Le réalisateur")

    @property
    def duree_minutes(self) -> int:
        return self._duree_minutes
    @duree_minutes.setter
    def duree_minutes(self, valeur: int) -> None:
        self._duree_minutes = Item._entier_positif(valeur, "La durée")

    def details(self) -> str:
        return f"{self.realisateur}, {self.duree_minutes} min"

    def createur(self) -> str:
        return self.realisateur

    def type_item(self) -> str:
        return "film"

    def vers_dict(self) -> dict[str, str | int]:
        champs = super().from_dict()
        champs["realisateur"] = self.realisateur
        champs["duree_minutes"] = self.duree_minutes
        return champs