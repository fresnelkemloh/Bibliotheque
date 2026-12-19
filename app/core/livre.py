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
        """Retourne l'auteur du livre"""
        return self._auteur

    @auteur.setter
    def auteur(self, valeur: str) -> None:
        """Modifie l'auteur après validation"""
        self._auteur = Item._texte_obligatoire(valeur, "L'auteur")

    @property
    def nb_pages(self) -> int:
        """Retourne le nombre de pages du livre"""
        return self._nb_pages

    @nb_pages.setter
    def nb_pages(self, valeur: int) -> None:
        """Modifie le nombre de pages après validation"""
        self._nb_pages = Item._entier_positif(valeur, "Le nombre de pages")

    @property
    def isbn(self) -> str:
        """Retourne l'ISBN du livre"""
        return self._isbn

    @isbn.setter
    def isbn(self, valeur: str) -> None:
        """Modifie l'ISBN après validation"""
        self._isbn = Item._texte_optionnel(valeur, "L'ISBN")

    def details(self) -> str:
        """Retourne l'auteur et le nombre de pages"""
        return f"{self.auteur}, {self.nb_pages} pages"

    def createur(self) -> str:
        """Retourne l'auteur du livre"""
        return self.auteur

    def type_item(self) -> str:
        """Retourne le type de l'item"""
        return "livre"

    def from_dict(self) -> dict[str, str | int]:
        """Convertit le livre en dictionnaire"""
        champs = super().from_dict()
        champs["auteur"] = self.auteur
        champs["nb_pages"] = self.nb_pages
        champs["isbn"] = self.isbn
        return champs