from PySide6.QtCore import Signal, QDate
from PySide6.QtWidgets import QWidget, QLineEdit, QDateEdit, QLabel, QFormLayout, QPushButton, QHBoxLayout, QVBoxLayout

from app.core.exceptions import BibliothequeError
from app.core.item import Item
from app.core.pret import Pret
from app.ui.textes import TEXTE_TYPE, TEXTE_STATUT

class FormulairePret(QWidget):
    """Fenêtre de saisie d'un prêt"""
    pret_cree = Signal(object)

    _champ_emprunteur: QLineEdit
    _date_pret: QDateEdit
    _date_retour: QDateEdit
    _message: QLabel

    def __init__(self, item: Item, duree_pret_jours: int) -> None:
        super().__init__()
        self.setWindowTitle("Prêter un item")

        description = QLabel(
            f"{TEXTE_TYPE[item.type_item()]} {item.titre} ({item.annee})\n"
            f"Statut actuel : {TEXTE_STATUT[item.statut]}"
        )
        self._champ_emprunteur = QLineEdit()
        self._date_pret = QDateEdit()
        self._date_pret.setCalendarPopup(True)
        self._date_pret.setDate(QDate.currentDate())
        self._date_retour = QDateEdit()
        self._date_retour.setCalendarPopup(True)
        self._date_retour.setDate(QDate.currentDate())
        duree = QLabel(f"Durée d'un prêt : {duree_pret_jours} jours")

        formulaire = QFormLayout()
        formulaire.addRow("Item :", description)
        formulaire.addRow("Emprunteur:", self._champ_emprunteur)
        formulaire.addRow("Date du prêt :", self._date_pret)
        formulaire.addRow("Retour prévu le :", self._date_retour)
        formulaire.addRow("", duree)

        self._message = QLabel("")
        self._message.setStyleSheet("color: red;")
        bouton_annuler = QPushButton("Annuler")
        bouton_annuler.clicked.connect(self.close)
        bouton_preter = QPushButton("Prêter")
        bouton_preter.clicked.connect(self._preter)
        boutons = QHBoxLayout()
        boutons.addStretch()
        boutons.addWidget(bouton_annuler)
        boutons.addWidget(bouton_preter)


        layout = QVBoxLayout()
        layout.addLayout(formulaire)
        layout.addWidget(self._message)
        layout.addLayout(boutons)
        self.setLayout(layout)

    def _preter(self) -> None:
        """Crée le prêt, l'envoie avec pret_cree, puis ferme le formulaire"""
        try:
            pret = Pret(
                self._champ_emprunteur.text(),
                self._date_pret.date().toString("yyyy-MM-dd"),
                self._date_retour.date().toString("yyyy-MM-dd"),
            )
        except BibliothequeError as erreur:
            self._message.setText(str(erreur))
            return
        self.pret_cree.emit(pret)
        self.close()