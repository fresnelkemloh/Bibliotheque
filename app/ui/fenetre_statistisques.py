from PySide6.QtWidgets import QWidget, QFormLayout, QLabel, QTableWidget, QHeaderView, QTableWidgetItem, QPushButton, \
    QVBoxLayout

from app.core.collection import Collection
from app.ui.textes import TEXTE_TYPE, TEXTE_STATUT


class FenetreStatistiques(QWidget):
    """Fenêtre qui affiche les statistiques de la collection."""
    def __init__(self, collection: Collection) -> None:
        super().__init__()
        self.setWindowTitle("Statistiques de la collection")

        par_type = QFormLayout()
        compteurs_type = collection.compter_par_type()
        for type_item, texte in TEXTE_TYPE.items():
            nombre = compteurs_type.get(type_item, 0)
            par_type.addRow(f"{texte} :", QLabel(str(nombre)))

        par_statut = QFormLayout()
        for statut, nombre in collection.compter_par_statut().items():
            par_statut.addRow(f"{TEXTE_STATUT[statut]} :", QLabel(str(nombre)))

        en_retard = collection.items_en_retard()
        tableau = QTableWidget()
        tableau.setColumnCount(3)
        tableau.setHorizontalHeaderLabels(["Titre", "Emprunteur", "Retour prévu"])
        entete = tableau.horizontalHeader()
        entete.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tableau.setRowCount(len(en_retard))
        for ligne, item in enumerate(en_retard):
            valeurs = [item.titre, "", ""]
            if item.pret is not None:
                valeurs = [item.titre, item.pret.emprunteur, item.pret.date_retour_prevue]
            for colonne, valeur in enumerate(valeurs):
                tableau.setItem(ligne, colonne, QTableWidgetItem(valeur))

        bouton_fermer = QPushButton("Fermer")
        bouton_fermer.clicked.connect(self.close)

        layout = QVBoxLayout()
        layout.addWidget(self._titre(f"Total : {len(collection.lister())} items"))
        layout.addWidget(self._titre("Par type"))
        layout.addLayout(par_type)
        layout.addWidget(self._titre("Par statut"))
        layout.addLayout(par_statut)
        layout.addWidget(self._titre("Prêts en retard du plus ancien au plus récent"))
        layout.addWidget(tableau)
        layout.addWidget(bouton_fermer)
        self.setLayout(layout)
        self.resize(500, 550)

    def _titre(self, texte: str) -> QLabel:
        """Crée une étiquette en gras"""
        etiquette = QLabel(texte)
        etiquette.setStyleSheet("font-weight: bold")
        return etiquette