class BibliothequeError(Exception):
    """Classe pour les erreurs"""

class ActionInvalideError(BibliothequeError):
    """Action non valide"""

class DonneeInvalideError(BibliothequeError):
    """Donne non valide"""

class ItemIntrouvableError(BibliothequeError):
    """Item introuvable"""

class ItemDejaPresentError(BibliothequeError):
    """Item deja presente"""

class PersistanceError(BibliothequeError):
    """Erreur de lecture ou d'écriture du fichier JSON"""
