from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QComboBox, QLineEdit, QSpinBox, QStackedLayout, QLabel, QFormLayout, QPushButton, \
    QHBoxLayout, QVBoxLayout

from app.core.createurs import CREATEURS
from app.core.exceptions import BibliothequeError
from app.core.item import Item
from app.ui.textes import TEXTE_TYPE, TYPE_PAR_TEXTE


class FormulaireItem(QWidget):
    """Fenêtre de saisie d'un livre, d'un film ou d'un jeu vidéo"""
    item_cree = Signal(object)

    _item_a_modifier: Item | None
    _combo_type: QComboBox
    _champs_texte: dict[str, QLineEdit]
    _champs_entier: dict[str, QSpinBox]
    _pile: QStackedLayout
    _index_pages: dict[str, int]
    _message: QLabel

    def __init__(self, item: Item | None = None) -> None:
        super().__init__()
        self._item_a_modifier = item
        self._combo_type = QComboBox()

        if item is None:
            self.setWindowTitle("Ajouter un item")
            choix_types = []
            for type_item, texte in TEXTE_TYPE.items():
                choix_types.append(texte)
            self._combo_type.addItems(choix_types)
        else:
            self.setWindowTitle("Modifier un item")
            self._combo_type.addItems([TEXTE_TYPE[item.type_item()]])
            self._combo_type.setEnabled(False)

        self._champs_texte = {
            "titre": QLineEdit(),
            "genre": QLineEdit(),
            "auteur": QLineEdit(),
            "isbn": QLineEdit(),
            "realisateur": QLineEdit(),
            "studio": QLineEdit(),
            "plateforme": QLineEdit()
        }
        self._champs_entier = {"annee": QSpinBox(),"nb_pages": QSpinBox(),"duree_minutes": QSpinBox()}
        self._champs_entier["annee"].setRange(1, 9999)
        self._champs_entier["annee"].setValue(2000)
        self._champs_entier["nb_pages"].setRange(1, 5000)
        self._champs_entier["duree_minutes"].setRange(1, 500)
        self._champs_texte["plateforme"].setPlaceholderText("PC, Playstation")

        formulaire = QFormLayout()
        formulaire.addRow("Type :", self._combo_type)
        formulaire.addRow("Titre :", self._champs_texte["titre"])
        formulaire.addRow("Année :", self._champs_entier["annee"])
        formulaire.addRow("Genre :", self._champs_texte["genre"])

        self._pile = QStackedLayout()
        self._index_pages = {}
        self._ajouter_page("livre", [
            ("Auteur :", self._champs_texte["auteur"]),
            ("Pages :", self._champs_entier["nb_pages"]),
            ("ISBN :", self._champs_texte["isbn"])
        ])
        self._ajouter_page("film", [
            ("Réalisateur :", self._champs_texte["realisateur"]),
            ("Durée (min) :", self._champs_entier["duree_minutes"])
        ])
        self._ajouter_page("jeu", [
            ("Studio :", self._champs_texte["studio"]),
            ("Plateforme :", self._champs_texte["plateforme"])
        ])

        self._message = QLabel("")
        self._message.setStyleSheet("color: red;")
        bouton_annuler = QPushButton("Annuler")
        bouton_annuler.clicked.connect(self.close)
        bouton_enregistrer = QPushButton("Enregistrer")
        bouton_enregistrer.clicked.connect(self._enregistrer)
        boutons = QHBoxLayout()
        boutons.addStretch()
        boutons.addWidget(bouton_annuler)
        boutons.addWidget(bouton_enregistrer)

        layout = QVBoxLayout()
        layout.addLayout(formulaire)
        layout.addLayout(self._pile)
        layout.addWidget(self._message)
        layout.addLayout(boutons)
        self.setLayout(layout)

        self._combo_type.currentTextChanged.connect(self._changer_type)
        self._changer_type(self._combo_type.currentText())
        if item is not None:
            self._remplir(item)

    def _ajouter_page(self, type_item: str, lignes: list[tuple[str, QWidget]]) -> None:
        """Ajoute à la pile la page des champs propres à un type d'item"""
        formulaire = QFormLayout()
        for texte, champ in lignes:
            formulaire.addRow(texte, champ)
        page = QWidget()
        page.setLayout(formulaire)
        self._index_pages[type_item] = len(self._index_pages)
        self._pile.addWidget(page)

    def _changer_type(self, texte: str) -> None:
        """Affiche la page de champs du type choisi dans la liste déroulante"""
        type_item = TYPE_PAR_TEXTE[texte]
        self._pile.setCurrentIndex(self._index_pages[type_item])

    def _remplir(self, item: Item) -> None:
        """Remplit les champs du formulaire avec les valeurs d'un item"""
        for cle, valeur in item.from_dict().items():
            if cle in self._champs_texte:
                self._champs_texte[cle].setText(str(valeur))
            elif cle in self._champs_entier:
                self._champs_entier[cle].setValue(int(valeur))

    def _enregistrer(self) -> None:
        """Crée l'item à partir des champs, l'envoie avec item_cree, puis ferme le formulaire."""
        champs: dict[str, str | int] = {}
        for cle, champ in self._champs_texte.items():
            champs[cle] = champ.text()
        for cle, compteur in self._champs_entier.items():
            champs[cle] = compteur.value()
        if self._item_a_modifier is not None:
            champs["identifiant"] = self._item_a_modifier.identifiant

        type_item = TYPE_PAR_TEXTE[self._combo_type.currentText()]
        try:
            item = CREATEURS[type_item].creer(champs)
        except BibliothequeError as erreur:
            self._message.setText(str(erreur))
            return
        self.item_cree.emit(item)
        self.close()
