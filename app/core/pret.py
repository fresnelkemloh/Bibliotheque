from dataclasses import dataclass

from app.core.exceptions import DonneeInvalideError


@dataclass(frozen=True)
class Pret:
    """Pour la gestion d'un pret"""
    emprunteur:str
    date_pret:str
    date_retour_prevue:str

    def __post_init__(self) -> None:
        if not isinstance(self.emprunteur, str) or not self.emprunteur.strip():
            raise DonneeInvalideError("L'emprunteur ne peut pas être vide.")
        Pret._valider_date(self.date_pret, "La date du prêt")
        Pret._valider_date(self.date_retour_prevue, "La date de retour prévue")
        if self.date_retour_prevue <= self.date_pret:
            raise DonneeInvalideError("La date de retour prévue doit être après la date du prêt.")

    def est_en_retard(self, aujourdhui: str) -> bool:
        """Indique si le prêt est en retard à une date donnée."""
        Pret._valider_date(aujourdhui, "La date du jour")
        return aujourdhui > self.date_retour_prevue

    def from_dict(self) -> dict[str, str]:
        """Convertit le prêt en dictionnaire, pour la sauvegarde JSON"""
        return {
            "emprunteur": self.emprunteur,
            "date_pret": self.date_pret,
            "date_retour_prevue": self.date_retour_prevue,
        }

    @staticmethod
    def _valider_date(texte: str, nom_champ: str) -> None:
        """Vérifie qu'un texte est une date au format AAAA-MM-JJ"""
        message = f"{nom_champ} doit être au format AAAA-MM-JJ."
        if not isinstance(texte, str) or len(texte) != 10:
            raise DonneeInvalideError(message)
        if texte[4] != "-" or texte[7] != "-":
            raise DonneeInvalideError(message)

        annee = texte[0:4]
        mois = texte[5:7]
        jour = texte[8:10]
        if not (annee.isdigit() and mois.isdigit() and jour.isdigit()):
            raise DonneeInvalideError(message)
        if not 1 <= int(mois) <= 12 or not 1 <= int(jour) <= 31:
            raise DonneeInvalideError(message)