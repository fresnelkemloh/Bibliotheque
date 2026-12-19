from PySide6.QtCore import QThread, Signal

from app.core.exceptions import PersistanceError
from app.core.lecteur_csv import LecteurCsv


class ImportCsv(QThread):
    progression = Signal(int)
    items_lus = Signal(list)
    erreur = Signal(str)

    _chemin: str

    def __init__(self, chemin: str) -> None:
        super().__init__()
        self._chemin = chemin

    def run(self) -> None:
        """Lit le fichier CSV"""
        try:
            items = LecteurCsv().lire(self._chemin, self._signaler_progression)
        except PersistanceError as erreur:
            self.erreur.emit(str(erreur))
            return
        self.items_lus.emit(items)

    def _signaler_progression(self, pourcentage: int) -> None:
        """Transmet la progression de la lecture avec le signal progression"""
        self.progression.emit(pourcentage)
