from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView

from app.core.item import Item
from app.core.statut_item import StatutItem
from app.ui.textes import TEXTE_TYPE, TEXTE_STATUT


class TableauItems(QTableWidget):
    """Tableau des items"""
    ENTETES: list[str] = ["Type", "Titre", "Créateur", "Année", "Statut", "Emprunteur", "Retour prévu"]

    def __init__(self) -> None:
        super().__init__()
        self.setColumnCount(len(TableauItems.ENTETES))
        self.setHorizontalHeaderLabels(TableauItems.ENTETES)
        self.setSortingEnabled(True)
        entete = self.horizontalHeader()
        entete.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

    def afficher(self, items: list[Item]) -> None:
        """Remplace le contenu du tableau par la liste d'items donnée"""
        self.setSortingEnabled(False)
        self.setRowCount(0)
        self.setRowCount(len(items))
        for ligne, item in enumerate(items):
            for colonne, valeur in enumerate(self._valeurs(item)):
                case = QTableWidgetItem(valeur)
                case.setData(Qt.ItemDataRole.UserRole, item.identifiant)
                if item.statut is StatutItem.EN_RETARD:
                    case.setForeground(QColor("red"))
                self.setItem(ligne, colonne, case)
        self.setSortingEnabled(True)

    def identifiant_selectionne(self) -> str | None:
        """Retourne l'identifiant de l'item sélectionné, ou None si rien n'est sélectionné"""
        # None au cas ou il ya pas les plves sélectionnée
        cases = self.selectedItems()
        if len(cases) == 0:
            return None
        return cases[0].data(Qt.ItemDataRole.UserRole)

    def _valeurs(self, item: Item) -> list[str]:
        """Retourne les textes à afficher pour un item, un par colonne"""
        emprunteur = ""
        retour_prevu = ""
        if item.pret is not None:
            emprunteur = item.pret.emprunteur
            retour_prevu = item.pret.date_retour_prevue
        return [
            TEXTE_TYPE[item.type_item()],
            item.titre,
            item.createur(),
            str(item.annee),
            TEXTE_STATUT[item.statut],
            emprunteur,
            retour_prevu
        ]