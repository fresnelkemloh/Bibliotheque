import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from app.core.collection import Collection
from app.core.configuration import charger_configuration
from app.core.exceptions import BibliothequeError
from app.core.g_json import Gjson
from app.core.historique_commandes import HistoriqueCommandes
from app.ui.fenetre_principale import FenetrePrincipale


def main() -> None:
    app = QApplication(sys.argv)
    collection = Collection()
    try:
        configuration = charger_configuration("config.toml")
        gjson = Gjson(configuration.fichier_donnees)
        for item in gjson.charger():
            collection.ajouter(item)
    except BibliothequeError as erreur:
        QMessageBox.critical(None, "Erreur au démarrage", str(erreur))
        return

    fenetre = FenetrePrincipale(collection, HistoriqueCommandes(), gjson, configuration)
    fenetre.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()