from app.core.item import Item

class Livre(Item):
    """Livre de la collection"""
    _auteur: str
    _isbn: str
    _nb_pages: int

    def __init__(self,titre: str,annee: int,auteur: str,nb_pages: int,isbn: str = "",genre: str = "",identifiant: str | None = None) -> None:
        super().__init__(titre, annee, genre, identifiant)
        self.auteur = auteur
        self.nb_pages = nb_pages
        self.isbn = isbn

    @property
    def auteur(self) -> str:
        return self._auteur

    @auteur.setter
    def auteur(self, valeur: str) -> None:
        self._auteur = Item._texte_obligatoire(valeur, "L'auteur")

    @property
    def nb_pages(self) -> int:
        return self._nb_pages

    @nb_pages.setter
    def nb_pages(self, valeur: int) -> None:
        self._nb_pages = Item._entier_positif(valeur, "Le nombre de pages")

    @property
    def isbn(self) -> str:
        return self._isbn

    @isbn.setter
    def isbn(self, valeur: str) -> None:
        self._isbn = Item._texte_optionnel(valeur, "L'ISBN")

    def details(self) -> str:
        return f"{self.auteur}, {self.nb_pages} pages"

    def createur(self) -> str:
        return self.auteur

    def type_item(self) -> str:
        return "livre"

    def from_dict(self) -> dict[str, str | int]:
        champs = super().from_dict()
        champs["auteur"] = self.auteur
        champs["nb_pages"] = self.nb_pages
        champs["isbn"] = self.isbn
        return champs