from typing import Callable

from PySide6.QtCore import QDate
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMainWindow, QLineEdit, QComboBox, QPushButton, QHBoxLayout, QLabel, QVBoxLayout, QWidget, \
    QMenu, QToolBar, QMessageBox, QFileDialog, QProgressBar

from app.core.collection import Collection
from app.core.commande import Commande
from app.core.commandes_items import SupprimerItemCommande, RetournerItemCommande, RetirerItemCommande, \
    RemettreEnCirculationCommande, AjouterItemCommande, ModifierItemCommande, PreterItemCommande, ImporterItemsCommande
from app.core.configuration import Configuration
from app.core.exceptions import BibliothequeError, PersistanceError
from app.core.g_json import Gjson
from app.core.historique_commandes import HistoriqueCommandes
from app.core.item import Item
from app.core.pret import Pret
from app.core.statut_item import StatutItem
from app.ui.fenetre_statistisques import FenetreStatistiques
from app.ui.formulaire_item import FormulaireItem
from app.ui.formulaire_pret import FormulairePret
from app.ui.import_csv import ImportCsv
from app.ui.tableau_items import TableauItems
from app.ui.textes import TEXTE_TYPE, TEXTE_STATUT, TYPE_PAR_TEXTE, STATUT_PAR_TEXTE
# Que d'ecrire directement c'est mieux une constante que de l'ecrire a chaque fois directement
AUCUN_FILTRE = "Aucun filtre"

class FenetrePrincipale(QMainWindow):
    """Fenêtre principale"""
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
    _import_en_cours: ImportCsv | None
    _barre_progression: QProgressBar
    _bouton_importer: QPushButton
    _statistiques: FenetreStatistiques | None

    def __init__(self, collection: Collection, historique: HistoriqueCommandes, gjson: Gjson, configuration: Configuration) -> None:
        super().__init__()
        self._collection = collection
        self._historique = historique
        self._gjson = gjson
        self._configuration = configuration
        self._formulaire = None
        self._identifiant_a_preter = ""
        self._modifie = False
        self._import_en_cours = None
        self._statistiques = None

        self.resize(1000, 500)
        self._creer_menus()
        self._creer_barre_outils()
        self._creer_zone_centrale()
        self.statusBar()
        self._rafraichir()

    def _creer_menus(self) -> None:
        """Crée la barre de menus"""
        menubar = self.menuBar()

        fichier = menubar.addMenu("Fichier")
        self._ajouter_action(fichier, "Ouvrir...", self._ouvrir, "Ctrl+O")
        self._ajouter_action(fichier, "Enregistrer", self._enregistrer, "Ctrl+S")
        self._ajouter_action(fichier, "Enregistrer sous...", self._enregistrer_sous, "Ctrl+Shift+S")
        fichier.addSeparator()
        self._ajouter_action(fichier, "Importer un CSV...", self._importer_csv)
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

        affichage = menubar.addMenu("Affichage")
        self._ajouter_action(affichage,"Statistiques", self._afficher_statistiques)

        aide = menubar.addMenu("Aide")
        self._ajouter_action(aide, "À propos", self._a_propos)

    def _ajouter_action(self, menu: QMenu, texte: str, methode: Callable[[], None], raccourci: str = "") -> None:
        """Ajoute une action à un menu"""
        action = QAction(texte, self)
        action.triggered.connect(methode)
        if raccourci != "":
            action.setShortcut(raccourci)
        menu.addAction(action)

    def _creer_barre_outils(self) -> None:
        """Crée la barre d'outils et ses boutons, et relie chaque bouton à son action"""
        self._bouton_ajouter = QPushButton("Ajouter")
        self._bouton_modifier = QPushButton("Modifier")
        self._bouton_supprimer = QPushButton("Supprimer")
        self._bouton_preter = QPushButton("Prêter")
        self._bouton_retourner = QPushButton("Retourner")
        self._bouton_annuler = QPushButton("Annuler")
        self._bouton_refaire = QPushButton("Rétablir")
        self._bouton_importer = QPushButton("Importer CSV")

        self._bouton_ajouter.clicked.connect(self._ajouter)
        self._bouton_modifier.clicked.connect(self._modifier)
        self._bouton_supprimer.clicked.connect(self._supprimer)
        self._bouton_preter.clicked.connect(self._preter)
        self._bouton_retourner.clicked.connect(self._retourner)
        self._bouton_annuler.clicked.connect(self._annuler)
        self._bouton_refaire.clicked.connect(self._refaire)
        self._bouton_importer.clicked.connect(self._importer_csv)

        barre = QToolBar("Actions")
        self.addToolBar(barre)
        barre.addWidget(self._bouton_ajouter)
        barre.addWidget(self._bouton_modifier)
        barre.addWidget(self._bouton_supprimer)
        barre.addWidget(self._bouton_preter)
        barre.addWidget(self._bouton_retourner)
        barre.addWidget(self._bouton_annuler)
        barre.addWidget(self._bouton_refaire)
        barre.addWidget(self._bouton_importer)

    def _creer_zone_centrale(self) -> None:
        """Crée la zone centrale"""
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

        self._barre_progression = QProgressBar()
        self._barre_progression.setVisible(False)

        layout = QVBoxLayout()
        layout.addLayout(filtres)
        layout.addWidget(self._tableau)
        layout.addWidget(self._barre_progression)
        zone_centrale = QWidget()
        zone_centrale.setLayout(layout)
        self.setCentralWidget(zone_centrale)

    def _rafraichir(self) -> None:
        """Met à jour tout l'affichage"""
        self._collection.actualiser_retards(self._aujourdhui())
        items = self._collection.rechercher(self._champ_recherche.text(), self._filtre_type(), self._filtre_statut())
        self._tableau.afficher(items)
        self._mettre_a_jour_barre_etat(len(items))
        self._mettre_a_jour_titre()
        self._mettre_a_jour_boutons()

    def _aujourdhui(self) -> str:
        """Retourne la date du jour au format AAAA-MM-JJ"""
        return QDate.currentDate().toString("yyyy-MM-dd")

    def _filtre_type(self) -> str:
        """Retourne le type choisi dans le filtre"""
        texte = self._combo_type.currentText()
        if texte == AUCUN_FILTRE:
            return ""
        return TYPE_PAR_TEXTE[texte]

    def _filtre_statut(self) -> StatutItem | None:
        """Retourne le statut choisi dans le filtre, ou None pour aucun filtre"""
        texte = self._combo_statut.currentText()
        if texte == AUCUN_FILTRE:
            return None
        return STATUT_PAR_TEXTE[texte]

    def _reinitialiser_filtres(self) -> None:
        """Vide la recherche et remet les deux listes déroulantes sur aucun filtre"""
        self._champ_recherche.clear()
        self._combo_type.setCurrentText(AUCUN_FILTRE)
        self._combo_statut.setCurrentText(AUCUN_FILTRE)

    def _mettre_a_jour_barre_etat(self, nb_affiches: int) -> None:
        """Affiche dans la barre d'état le résumé de la collection"""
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
        """Affiche dans le titre de la fenêtre le chemin du fichier avec * s'il ya des modification"""
        titre = f"Bibliothèque {self._gjson.chemin}"
        if self._modifie:
            titre += "*"   #non sauvegade
        self.setWindowTitle(titre)

    def _mettre_a_jour_boutons(self) -> None:
        """Active seulement les boutons des actions possibles pour l'item sélectionné"""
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
        self._bouton_importer.setEnabled(self._import_en_cours is None)

    def _item_selectionne(self) -> Item | None:
        """Retourne l'item sélectionné dans le tableau, ou None si rien n'est sélectionné"""
        identifiant = self._tableau.identifiant_selectionne()
        if identifiant is None:
            return None
        return self._collection.obtenir(identifiant)

    def _item_selectionne_ou_message(self) -> Item | None:
        """Retourne l'item sélectionné"""
        item = self._item_selectionne()
        if item is None:
            QMessageBox.information(self, "Aucune sélection", "Sélectionnez d'abord un item dans le tableau.")
        return item

    def _executer(self, commande: Commande) -> bool:
        """Fait exécuter une commande par l'historique, puis met à jour l'affichage."""
        try:
            self._historique.executer(commande)
        except BibliothequeError as erreur:
            QMessageBox.critical(self, "Action impossible", str(erreur))
            return False
        self._modifie = True
        self._rafraichir()
        return True

    def _annuler(self) -> None:
        """Annule la dernière action"""
        try:
            self._historique.annuler()
        except BibliothequeError as erreur:
            QMessageBox.critical(self, "Annuler", str(erreur))
            return
        self._modifie = True
        self._rafraichir()

    def _refaire(self) -> None:
        """Rétablit la dernière action annulée"""
        try:
            self._historique.refaire()
        except BibliothequeError as erreur:
            QMessageBox.critical(self, "Rétablir", str(erreur))
            return
        self._modifie = True
        self._rafraichir()

    def _supprimer(self) -> None:
        """Supprime l'item sélectionné, après confirmation de l'utilisateur."""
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
        """Ouvre le formulaire de prêt pour l'item sélectionné"""
        item = self._item_selectionne_ou_message()
        if item is None:
            return
        self._identifiant_a_preter = item.identifiant
        formulaire = FormulairePret(item, self._configuration.duree_pret_jours)
        formulaire.pret_cree.connect(self._pret_cree)
        self._ouvrir_formulaire(formulaire)

    def _pret_cree(self, pret: Pret) -> None:
        """Reçoit le prêt du formulaire et exécute la commande de prêt"""
        self._executer(PreterItemCommande(self._collection, self._identifiant_a_preter, pret))

    def _retourner(self) -> None:
        """Enregistre le retour de l'item sélectionné, après confirmation de l'utilisateur"""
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
        """Retire de la circulation l'item sélectionné"""
        item = self._item_selectionne_ou_message()
        if item is not None:
            self._executer(RetirerItemCommande(self._collection, item.identifiant))

    def _remettre_en_circulation(self) -> None:
        """Remet en circulation l'item sélectionné"""
        item = self._item_selectionne_ou_message()
        if item is not None:
            self._executer(RemettreEnCirculationCommande(self._collection, item.identifiant))

    def _ajouter(self) -> None:
        """Ouvre le formulaire vide pour ajouter un nouvel item"""
        formulaire = FormulaireItem()
        formulaire.item_cree.connect(self._item_ajoute)
        self._ouvrir_formulaire(formulaire)

    def _item_ajoute(self, item: Item) -> None:
        """Reçoit le nouvel item du formulaire et exécute la commande d'ajout"""
        self._executer(AjouterItemCommande(self._collection, item))

    def _modifier(self) -> None:
        """Ouvre le formulaire déjà rempli pour modifier l'item sélectionné"""
        item = self._item_selectionne_ou_message()
        if item is None:
            return
        formulaire = FormulaireItem(item)
        formulaire.item_cree.connect(self._item_modifie)
        self._ouvrir_formulaire(formulaire)

    def _item_modifie(self, item: Item) -> None:
        """Reçoit la nouvelle version de l'item et exécute la commande de modification"""
        self._executer(ModifierItemCommande(self._collection, item))

    def _ouvrir_formulaire(self, formulaire: QWidget) -> None:
        """Affiche un formulaire en fermant d'abord celui qui était déjà ouvert"""
        if self._formulaire is not None:
            self._formulaire.close()
        self._formulaire = formulaire
        formulaire.show()

    def _afficher_statistiques(self) -> None:
        """Ouvre la fenêtre des statistiques de la collection"""
        self._statistiques = FenetreStatistiques(self._collection)
        self._statistiques.show()

    def _a_propos(self) -> None:
        """Affiche le texte d'a propos"""
        QMessageBox.information(self,
            "À propos",
            "Bibliothèque\n"
            "Gestion d'une collection de livres, films et jeux vidéo.\n")

    def _ouvrir(self) -> None:
        """Ouvre une autre collection à partir d'un fichier JSON choisi par l'utilisateur"""
        if not self._peut_continuer():
            return
        chemin, _ = QFileDialog.getOpenFileName(self, "Ouvrir une collection", "", "Fichiers JSON (*.json)")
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
        """Enregistre la collection dans le fichier actuel"""
        self._sauvegarder_dans(self._gjson)

    def _enregistrer_sous(self) -> None:
        """Enregistre la collection dans un nouveau fichier JSON choisi par l'utilisateur"""
        chemin, _ = QFileDialog.getSaveFileName(self, "Enregistrer la collection", "", "Fichiers JSON (*.json)")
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
        """Demande quoi faire des modifications non sauvegardées avant d'ouvrir un fichier ou de quitter"""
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
        """gestion quand on ferme une fenetre"""
        if self._import_en_cours is not None:
            QMessageBox.information(self, "Import en cours", "Attendez jusqu'a fin de l'importation.")
            event.ignore()
        elif self._peut_continuer():
            event.accept()
        else:
            event.ignore()

    def _importer_csv(self) -> None:
        """Lance l'import d'un fichier CSV choisi par l'utilisateur"""
        if self._import_en_cours is not None:
            return
        chemin, _ = QFileDialog.getOpenFileName(self, "Importer un fichier CSV", "", "Fichiers CSV (*.csv)")
        if chemin == "":
            return
        self._import_en_cours = ImportCsv(chemin)
        self._import_en_cours.progression.connect(self._mettre_a_jour_progression)
        self._import_en_cours.items_lus.connect(self._items_importes)
        self._import_en_cours.erreur.connect(self._erreur_import)
        self._import_en_cours.finished.connect(self._import_termine)
        self._barre_progression.setValue(0)
        self._barre_progression.setVisible(True)
        self._mettre_a_jour_boutons()
        self._import_en_cours.start()

    def _mettre_a_jour_progression(self, pourcentage: int) -> None:
        """Avance la barre de progression de l'import"""
        self._barre_progression.setValue(pourcentage)

    def _items_importes(self, items: list[Item]) -> None:
        """Ajoute à la collection les items lus"""
        if self._executer(ImporterItemsCommande(self._collection, items)):
            QMessageBox.information(self, "Import terminé", f"{len(items)} items importés.")

    def _erreur_import(self, message: str) -> None:
        """Affiche l'erreur de l'import"""
        QMessageBox.critical(self, "Import annulé", f"{message}\n\nAucun item n'a été ajouté.")

    def _import_termine(self) -> None:
        """Termine l'import"""
        self._barre_progression.setVisible(False)
        self._import_en_cours = None
        self._mettre_a_jour_boutons()