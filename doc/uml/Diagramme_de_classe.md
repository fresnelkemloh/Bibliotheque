# Diagramme de classes — Bibliothèque

```plantuml
@startuml
skinparam classAttributeIconSize 0

abstract class Item {
    +identifiant : str
    +titre : str
    +annee : int
    +genre : str
    +statut : StatutItem
    +preter(pret : Pret) : None
    +retourner() : Pret
    +{abstract} details() : str
}

class Livre {
    +auteur : str
    +isbn : str
    +nb_pages : int
}

class Film {
    +realisateur : str
    +duree_minutes : int
}

class JeuVideo {
    +studio : str
    +plateforme : str
}

class Pret {
    +emprunteur : str
    +date_pret : str
    +date_retour_prevue : str
    +est_en_retard(aujourdhui : str) : bool
}

enum StatutItem {
    DISPONIBLE
    PRETE
    EN_RETARD
    RETIRE
}

class Collection {
    +ajouter(item : Item) : None
    +supprimer(identifiant : str) : Item
    +rechercher(texte : str) : list[Item]
}

class CreerItems {
    +creer(type_item : str, champs : dict) : Item
}

abstract class Commande {
    +{abstract} executer() : None
    +{abstract} annuler() : None
}

class HistoriqueCommandes {
    +executer(commande : Commande) : None
    +annuler() : None
    +refaire() : None
}

class GJson {
    +chemin : str
    +charger() : list[Item]
    +sauvegarder(items : list[Item]) : None
}

Item <|-- Livre
Item <|-- Film
Item <|-- JeuVideo

Collection "1" *-- "0..*" Item : contient
Item "1" -- "0..1" Pret : prêt en cours
Item --> StatutItem
FabriqueItems ..> Item : crée
HistoriqueCommandes "1" o-- "0..*" Commande : mémorise
Commande --> Collection : modifie
DepotJson ..> Item : enregistre

@enduml
```
