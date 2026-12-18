import pytest

from app.core.exceptions import DonneeInvalideError
from app.core.pret import Pret


@pytest.fixture
def pret() -> Pret:
    return Pret("paul", "2026-12-01", "2026-12-15")

def test_creer_pret_valide(pret: Pret) -> None:
    """Test qu'un prêt valide garde ses valeurs."""
    assert pret.emprunteur == "paul"
    assert pret.date_pret == "2026-12-01"
    assert pret.date_retour_prevue == "2026-12-15"

@pytest.mark.parametrize("emprunteur, date_pret, date_retour_prevue, message_attendu", [
    ("", "2026-12-01", "2026-12-15", "L'emprunteur ne peut pas être vide."),
    ("paul", "01-12-2026", "2026-12-15", "La date du prêt doit être au format AAAA-MM-JJ."),
    ("paul", "2026-12-15", "2026-12-01", "La date de retour prévue doit être après la date du prêt.")
])
def test_creer_pret_exceptions(emprunteur: str, date_pret: str, date_retour_prevue: str, message_attendu: str) -> None:
    """Teste qu'un prêt invalide donne DonneeInvalideError avec le bon message."""

    with pytest.raises(DonneeInvalideError, match=message_attendu):
        Pret(emprunteur, date_pret, date_retour_prevue)

@pytest.mark.parametrize("aujourdhui, attendu",[
    ("2026-12-10", False),  # Avant la date de retour prévue
    ("2026-12-20", True)  # Après la date de retour prévue
])
def test_est_en_retard(pret: Pret, aujourdhui: str, attendu: bool) -> None:
    """Test que le prêt est en retard seulement après la date de retour prévue."""
    assert pret.est_en_retard(aujourdhui) == attendu