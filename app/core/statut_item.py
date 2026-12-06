from enum import Enum, auto


class StatutItem(Enum):
    """Statut de l'item"""
    DISPONIBLE = auto()
    PRETE = auto()
    EN_RETARD = auto()
    RETIRE = auto()