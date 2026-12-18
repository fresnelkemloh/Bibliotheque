from pathlib import Path

import pytest

from app.core.film import Film
from app.core.g_json import Gjson
from app.core.jeu_video import JeuVideo
from app.core.livre import Livre
from app.core.pret import Pret
from app.core.statut_item import StatutItem


@pytest.fixture
def gjson() -> Gjson:
    # chemin du fichier ou sera sauvegarde le test
    dossier = Path(__file__).parent
    return Gjson(str(dossier / "sauvegarde_test.json"))

def test_sauvegarder_puis_charger(gjson: Gjson) -> None:
    """Test qu'une collection sauvegardée revient identique"""
    pret = Pret("Ana", "2026-12-01", "2026-12-15")
    livre = Livre("Chien", 1965, "Pain", 412, identifiant="1")
    livre.preter(pret)
    film = Film("Ban", 1979, "Sardine", 117, identifiant="2")
    jeu = JeuVideo("Hawk", 2020, "Cigarette", "PC", identifiant="3")
    jeu.retirer()

    gjson.sauvegarder([livre, film, jeu])
    items = gjson.charger()

    assert [item.from_dict() for item in items] == [livre.from_dict(), film.from_dict(), jeu.from_dict()]
    assert [item.statut for item in items] == [StatutItem.PRETE, StatutItem.DISPONIBLE, StatutItem.RETIRE]
    assert items[0].pret == pret
