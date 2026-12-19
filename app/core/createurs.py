from app.core.creer_film import CreerFilm
from app.core.creer_items import CreerItems
from app.core.creer_jeu_video import CreerJeuVideo
from app.core.creer_livre import CreerLivre
"""dictionnaire de fabrication d'item"""
CREATEURS: dict[str, CreerItems] = {
    "livre": CreerLivre(),
    "film": CreerFilm(),
    "jeu": CreerJeuVideo(),
}