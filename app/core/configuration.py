import tomllib
from dataclasses import dataclass

from app.core.exceptions import PersistanceError


@dataclass(frozen=True)
class Configuration:
    """Configuration de l'application"""
    fichier_donnees: str = "ma_collection.json"
    duree_pret_jours: int = 15

    def __post_init__(self) -> None:
        if not isinstance(self.fichier_donnees, str) or not self.fichier_donnees.strip():
            raise PersistanceError("config.toml :fichier_donnees doit être un nom de fichier.")
        if not isinstance(self.duree_pret_jours, int) or self.duree_pret_jours <= 0:
            raise PersistanceError(f"config.toml :duree_pret_jours doit être un entier plus grand que 0.")


def charger_configuration(chemin: str) -> Configuration:
    """Lit la configuration dans un fichier toml"""
    try:
        with open(chemin, "rb") as fichier:
            donnees = tomllib.load(fichier)
    except FileNotFoundError:
        return Configuration()
    except tomllib.TOMLDecodeError:
        raise PersistanceError(f"Le fichier {chemin}  contient une erreur de syntaxe TOML.")

    section = donnees.get("bibliotheque", {})
    if not isinstance(section, dict):
        raise PersistanceError("config.toml : [bibliotheque] doit être une section.")

    defaut = Configuration()
    return Configuration(
        fichier_donnees=section.get("fichier_donnees", defaut.fichier_donnees),
        duree_pret_jours=section.get("duree_pret_jours", defaut.duree_pret_jours)
    )
