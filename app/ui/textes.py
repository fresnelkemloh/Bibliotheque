from app.core.statut_item import StatutItem
"""Textes affichés à l'utilisateur pour les types et les statuts des items"""
TEXTE_TYPE: dict[str, str] = {
    "livre": "Livre",
    "film": "Film",
    "jeu": "Jeu vidéo",
}

TEXTE_STATUT: dict[StatutItem, str] = {
    StatutItem.DISPONIBLE: "Disponible",
    StatutItem.PRETE: "Prêté",
    StatutItem.EN_RETARD: "En retard",
    StatutItem.RETIRE: "Retiré",
}

TYPE_PAR_TEXTE: dict[str, str] = {texte: type_item for type_item, texte in TEXTE_TYPE.items()}
STATUT_PAR_TEXTE: dict[str, StatutItem] = {texte: statut for statut, texte in TEXTE_STATUT.items()}