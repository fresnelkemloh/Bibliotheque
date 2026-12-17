from typing import Callable

from PySide6.QtCore import QDate
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow, QLineEdit, QComboBox, QPushButton, QHBoxLayout, QLabel, QVBoxLayout, QWidget, \
    QMenu, QToolBar, QMessageBox, QFileDialog

from app.core.collection import Collection
from app.core.commande import Commande
from app.core.commandes_items import SupprimerItemCommande, RetournerItemCommande, RetirerItemCommande, \
    RemettreEnCirculationCommande, AjouterItemCommande, ModifierItemCommande, PreterItemCommande
from app.core.configuration import Configuration
from app.core.exceptions import BibliothequeError, PersistanceError
from app.core.g_json import Gjson
from app.core.historique_commandes import HistoriqueCommandes
from app.core.item import Item
from app.core.pret import Pret
from app.core.statut_item import StatutItem
from app.ui.formulaire_item import FormulaireItem
from app.ui.formulaire_pret import FormulairePret
from app.ui.tableau_items import TableauItems
from app.ui.textes import TEXTE_TYPE, TEXTE_STATUT, TYPE_PAR_TEXTE, STATUT_PAR_TEXTE
# Que d'ecrire directement c'est mieux une constante que de l'ecrire a chaque fois directement
AUCUN_FILTRE = "Aucun filtre"

class FenetrePrincipale(QMainWindow):
    _collection: Collection
    _historique: HistoriqueCommandes
    _gjson: Gjson
    _configuration: Configuration
    _champ_recherche: QLineEdit
    _combo_type: QComboBox
    _combo_statut: QComboBox
    _tableau: TableauItems
    _bouton_supprimer: QPushButton
    _bouton_retourner: QPushButton
    _bouton_annuler: QPushButton
    _bouton_refaire: QPushButton
    _formulaire: QWidget | None
    _bouton_ajouter: QPushButton
    _bouton_modifier: QPushButton
    _identifiant_a_preter: str
    _bouton_preter: QPushButton
    _modifie: bool

    def __init__(self, collection: Collection, historique: HistoriqueCommandes, gjson: Gjson, configuration: Configuration) -> None:
        super().__init__()
        self._collection = collection
        self._historique = historique
        self._gjson = gjson
        self._configuration = configuration
        self._formulaire = None
        self._identifiant_a_preter = ""
        self._modifie = False

        self.resize(1000, 500)
        self._creer_menus()
        self._creer_barre_outils()
        self._creer_zone_centrale()
        self.statusBar()
        self._rafraichir()

    def _creer_menus(self) -> None:
        menubar = self.menuBar()

        fichier = menubar.addMenu("Fichier")
        self._ajouter_action(fichier, "Ouvrir...", self._ouvrir, "Ctrl+O")
        self._ajouter_action(fichier, "Enregistrer", self._enregistrer, "Ctrl+S")
        self._ajouter_action(fichier, "Enregistrer sous...", self._enregistrer_sous, "Ctrl+Shift+S")
        fichier.addSeparator()
        action_quitter = QAction("Quitter", self)
        action_quitter.triggered.connect(self.close)
        action_quitter.setShortcut("Ctrl+Q")
        fichier.addAction(action_quitter)

        edition = menubar.addMenu("Édition")
        self._ajouter_action(edition, "Annuler", self._annuler, "Ctrl+Z")
        self._ajouter_action(edition, "Rétablir", self._refaire, "Ctrl+Y")
        edition.addSeparator()
        self._ajouter_action(edition, "Ajouter...", self._ajouter, "Ctrl+N")
        self._ajouter_action(edition, "Modifier...", self._modifier)
        self._ajouter_action(edition, "Supprimer", self._supprimer, "Del")
        edition.addSeparator()
        self._ajouter_action(edition, "Prêter...", self._preter, "Ctrl+P")
        self._ajouter_action(edition, "Retourner", self._retourner)
        edition.addSeparator()
        self._ajouter_action(edition, "Retirer de la circulation", self._retirer)
        self._ajouter_action(edition, "Remettre en circulation", self._remettre_en_circulation)

    def _ajouter_action(self, menu: QMenu, texte: str, methode: Callable[[], None], raccourci: str = "") -> None:
        action = QAction(texte, self)
        action.triggered.connect(methode)
        if raccourci != "":
            action.setShortcut(raccourci)
        menu.addAction(action)

    def _creer_barre_outils(self) -> None:
        self._bouton_ajouter = QPushButton("Ajouter")
        self._bouton_modifier = QPushButton("Modifier")
        self._bouton_supprimer = QPushButton("Supprimer")
        self._bouton_preter = QPushButton("Prêter")
        self._bouton_retourner = QPushButton("Retourner")
        self._bouton_annuler = QPushButton("Annuler")
        self._bouton_refaire = QPushButton("Rétablir")

        self._bouton_ajouter.clicked.connect(self._ajouter)
        self._bouton_modifier.clicked.connect(self._modifier)
        self._bouton_supprimer.clicked.connect(self._supprimer)
        self._bouton_preter.clicked.connect(self._preter)
        self._bouton_retourner.clicked.connect(self._retourner)
        self._bouton_annuler.clicked.connect(self._annuler)
        self._bouton_refaire.clicked.connect(self._refaire)

        barre = QToolBar("Actions")
        self.addToolBar(barre)
        barre.addWidget(self._bouton_ajouter)
        barre.addWidget(self._bouton_modifier)
        barre.addWidget(self._bouton_supprimer)
        barre.addWidget(self._bouton_preter)
        barre.addWidget(self._bouton_retourner)
        barre.addWidget(self._bouton_annuler)
        barre.addWidget(self._bouton_refaire)

    def _creer_zone_centrale(self) -> None:
        self._champ_recherche = QLineEdit()
        self._champ_recherche.setPlaceholderText("titre, créateur, emprunteur...")

        choix_types = [AUCUN_FILTRE]
        for type_item, texte in TEXTE_TYPE.items():
            choix_types.append(texte)
        self._combo_type = QComboBox()
        self._combo_type.addItems(choix_types)

        choix_statuts = [AUCUN_FILTRE]
        for statut, texte in TEXTE_STATUT.items():
            choix_statuts.append(texte)
        self._combo_statut = QComboBox()
        self._combo_statut.addItems(choix_statuts)

        bouton_reinitialiser = QPushButton("Réinitialiser")

        self._champ_recherche.textChanged.connect(self._rafraichir)
        self._combo_type.currentTextChanged.connect(self._rafraichir)
        self._combo_statut.currentTextChanged.connect(self._rafraichir)
        bouton_reinitialiser.clicked.connect(self._reinitialiser_filtres)

        filtres = QHBoxLayout()
        filtres.addWidget(QLabel("Rechercher :"))
        filtres.addWidget(self._champ_recherche)
        filtres.addWidget(QLabel("Type :"))
        filtres.addWidget(self._combo_type)
        filtres.addWidget(QLabel("Statut :"))
        filtres.addWidget(self._combo_statut)
        filtres.addWidget(bouton_reinitialiser)

        self._tableau = TableauItems()
        self._tableau.itemSelectionChanged.connect(self._mettre_a_jour_boutons)

        layout = QVBoxLayout()
        layout.addLayout(filtres)
        layout.addWidget(self._tableau)
        zone_centrale = QWidget()
        zone_centrale.setLayout(layout)
        self.setCentralWidget(zone_centrale)

    def _rafraichir(self) -> None:
        self._collection.actualiser_retards(self._aujourdhui())
        items = self._collection.rechercher(self._champ_recherche.text(), self._filtre_type(), self._filtre_statut())
        self._tableau.afficher(items)
        self._mettre_a_jour_barre_etat(len(items))
        self._mettre_a_jour_titre()
        self._mettre_a_jour_boutons()

    def _aujourdhui(self) -> str:
        return QDate.currentDate().toString("yyyy-MM-dd")

    def _filtre_type(self) -> str:
        texte = self._combo_type.currentText()
        if texte == AUCUN_FILTRE:
            return ""
        return TYPE_PAR_TEXTE[texte]

    def _filtre_statut(self) -> StatutItem | None:
        texte = self._combo_statut.currentText()
        if texte == AUCUN_FILTRE:
            return None
        return STATUT_PAR_TEXTE[texte]

    def _reinitialiser_filtres(self) -> None:
        self._champ_recherche.clear()
        self._combo_type.setCurrentText(AUCUN_FILTRE)
        self._combo_statut.setCurrentText(AUCUN_FILTRE)

    def _mettre_a_jour_barre_etat(self, nb_affiches: int) -> None:
        compteurs = self._collection.compter_par_statut()
        message = (
            f"{nb_affiches} items affichés / {len(self._collection.lister())}"
            f"{compteurs[StatutItem.PRETE]} prêtés"
            f"{compteurs[StatutItem.EN_RETARD]} en retard"
        )
        if self._modifie:
            message += "Modifications non sauvegardées"
        self.statusBar().showMessage(message)

    def _mettre_a_jour_titre(self) -> None:
        titre = f"Bibliothèque {self._gjson.chemin}"
        if self._modifie:
            titre += "*"   #non sauvegade
        self.setWindowTitle(titre)

    def _mettre_a_jour_boutons(self) -> None:
        item = self._item_selectionne()
        statut = None
        if item is not None:
            statut = item.statut
        self._bouton_modifier.setEnabled(item is not None)
        self._bouton_supprimer.setEnabled(item is not None)
        self._bouton_preter.setEnabled(statut is StatutItem.DISPONIBLE)
        self._bouton_retourner.setEnabled(statut is StatutItem.PRETE or statut is StatutItem.EN_RETARD)
        self._bouton_annuler.setEnabled(self._historique.peut_annuler)
        self._bouton_refaire.setEnabled(self._historique.peut_refaire)

    def _item_selectionne(self) -> Item | None:
        identifiant = self._tableau.identifiant_selectionne()
        if identifiant is None:
            return None
        return self._collection.obtenir(identifiant)

    def _item_selectionne_ou_message(self) -> Item | None:
        item = self._item_selectionne()
        if item is None:
            QMessageBox.information(self, "Aucune sélection", "Sélectionnez d'abord un item dans le tableau.")
        return item

    def _executer(self, commande: Commande) -> bool:
        try:
            self._historique.executer(commande)
        except BibliothequeError as erreur:
            QMessageBox.critical(self, "Action impossible", str(erreur))
            return False
        self._modifie = True
        self._rafraichir()
        return True

    def _annuler(self) -> None:
        try:
            self._historique.annuler()
        except BibliothequeError as erreur:
            QMessageBox.critical(self, "Annuler", str(erreur))
            return
        self._modifie = True
        self._rafraichir()

    def _refaire(self) -> None:
        try:
            self._historique.refaire()
        except BibliothequeError as erreur:
            QMessageBox.critical(self, "Rétablir", str(erreur))
            return
        self._modifie = True
        self._rafraichir()

    def _supprimer(self) -> None:
        item = self._item_selectionne_ou_message()
        if item is None:
            return
        reponse = QMessageBox.question(self,"Supprimer",f"Supprimer {item.titre} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reponse == QMessageBox.StandardButton.Yes:
            self._executer(SupprimerItemCommande(self._collection, item.identifiant))

    def _preter(self) -> None:
        item = self._item_selectionne_ou_message()
        if item is None:
            return
        self._identifiant_a_preter = item.identifiant
        formulaire = FormulairePret(item, self._configuration.duree_pret_jours)
        formulaire.pret_cree.connect(self._pret_cree)
        self._ouvrir_formulaire(formulaire)

    def _pret_cree(self, pret: Pret) -> None:
        self._executer(PreterItemCommande(self._collection, self._identifiant_a_preter, pret))

    def _retourner(self) -> None:
        item = self._item_selectionne_ou_message()
        if item is None:
            return
        if item.pret is None:
            QMessageBox.information(self, "Retourner", f" {item.titre} n'est pas prêté.")
            return
        texte = (
            f"Confirmer le retour de {item.titre} ?\n"
            f"Emprunté par {item.pret.emprunteur}, retour prévu le {item.pret.date_retour_prevue}."
        )
        if item.statut is StatutItem.EN_RETARD:
            texte += "\nCe prêt est en retard."
        reponse = QMessageBox.question(self,"Retourner",texte,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        if reponse == QMessageBox.StandardButton.Yes:
            self._executer(RetournerItemCommande(self._collection, item.identifiant))

    def _retirer(self) -> None:
        item = self._item_selectionne_ou_message()
        if item is not None:
            self._executer(RetirerItemCommande(self._collection, item.identifiant))

    def _remettre_en_circulation(self) -> None:
        item = self._item_selectionne_ou_message()
        if item is not None:
            self._executer(RemettreEnCirculationCommande(self._collection, item.identifiant))

    def _ajouter(self) -> None:
        formulaire = FormulaireItem()
        formulaire.item_cree.connect(self._item_ajoute)
        self._ouvrir_formulaire(formulaire)

    def _item_ajoute(self, item: Item) -> None:
        self._executer(AjouterItemCommande(self._collection, item))

    def _modifier(self) -> None:
        item = self._item_selectionne_ou_message()
        if item is None:
            return
        formulaire = FormulaireItem(item)
        formulaire.item_cree.connect(self._item_modifie)
        self._ouvrir_formulaire(formulaire)

    def _item_modifie(self, item: Item) -> None:
        self._executer(ModifierItemCommande(self._collection, item))

    def _ouvrir_formulaire(self, formulaire: QWidget) -> None:
        if self._formulaire is not None:
            self._formulaire.close()
        self._formulaire = formulaire
        formulaire.show()

    def _ouvrir(self) -> None:
        if not self._peut_continuer():
            return
        chemin, _ = QFileDialog.getOpenFileName(self, "Ouvrir une collection", "", "Fichiers JSON")
        if chemin == "":
            return
        gjson = Gjson(chemin)
        nouvelle_collection = Collection()
        try:
            for item in gjson.charger():
                nouvelle_collection.ajouter(item)
        except BibliothequeError as erreur:
            QMessageBox.critical(self, "Erreur d'ouverture", str(erreur))
            return
        if self._formulaire is not None:
            self._formulaire.close()
        self._collection = nouvelle_collection
        self._gjson = gjson
        self._historique.vider()
        self._modifie = False
        self._rafraichir()

    def _enregistrer(self) -> None:
        self._sauvegarder_dans(self._gjson)

    def _enregistrer_sous(self) -> None:
        chemin, _ = QFileDialog.getSaveFileName(self, "Enregistrer la collection", "", "Fichiers JSON")
        if chemin != "":
            self._sauvegarder_dans(Gjson(chemin))

    def _sauvegarder_dans(self, gjson: Gjson) -> None:
        try:
            gjson.sauvegarder(self._collection.lister())
        except PersistanceError as erreur:
            QMessageBox.critical(self, "Erreur d'enregistrement", str(erreur))
            return
        self._gjson = gjson
        self._modifie = False
        self._rafraichir()

    def _peut_continuer(self) -> bool:
        if not self._modifie:
            return True
        reponse = QMessageBox.question(self,
            "Modifications non sauvegardées",
            "Voulez-vous enregistrer les modifications ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No | QMessageBox.StandardButton.Cancel
        )
        if reponse == QMessageBox.StandardButton.Yes:
            self._enregistrer()
            return not self._modifie
        elif reponse == QMessageBox.StandardButton.No:
            return True
        else:
            return False

    def closeEvent(self, event) -> None:
        if self._peut_continuer():
            event.accept()
        else:
            event.ignore()