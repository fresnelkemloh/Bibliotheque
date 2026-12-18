# Diagramme de classes — Bibliothèque


## app/core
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
    +pret : Pret | None
    +retourner() : Pret
     +retirer() : None
    +remettre_en_circulation() : None
    +actualiser_retard(journee : str) : None
    +reprendre_etat(autre : Item) : None
    +from_dict() : dict[str, str | int]
    +{abstract} details() : str
    +{abstract} createur() : str
    +{abstract} type_item() : str
}

class Livre {
    +auteur : str
    +isbn : str
    +nb_pages : int
    +details() : str
    +createur() : str
    +type_item() : str
    +from_dict() : dict[str, str | int]
}

class Film {
    +realisateur : str
    +duree_minutes : int
    +details() : str
    +createur() : str
    +type_item() : str
    +from_dict() : dict[str, str | int]
}

class JeuVideo {
    +studio : str
    +plateforme : str
    +details() : str
    +createur() : str
    +type_item() : str
    +from_dict() : dict[str, str | int]
}

class Pret {
    +emprunteur : str
    +date_pret : str
    +date_retour_prevue : str
    +est_en_retard(aujourdhui : str) : bool
    +from_dict() : dict[str, str]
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
    +rechercher(texte : str, type_item : str, statut : StatutItem | None) : list[Item]
    +obtenir(identifiant : str) : Item
    +remplacer(item : Item) : Item
    +lister() : list[Item]
    +actualiser_retards(journee : str) : None
    +compter_par_statut() : dict[StatutItem, int]
    +compter_par_type() : dict[str, int]
    +items_en_retard() : list[Item]
}

abstract class CreerItems {
    +{abstract} creer(champs : dict[str, str | int]) : Item
}

class CreerLivre {
    +creer(champs : dict[str, str | int]) : Item
}

class CreerFilm {
    +creer(champs : dict[str, str | int]) : Item
}

class CreerJeuVideo {
    +creer(champs : dict[str, str | int]) : Item
}

class GJson {
    +chemin : str
    +charger() : list[Item]
    +sauvegarder(items : list[Item]) : None
}

class LecteurCsv {
    +lire(chemin : str, progression : Callable[[int], None] | None) : list[Item]
}

Item <|-- Livre
Item <|-- Film
Item <|-- JeuVideo

CreerItems <|-- CreerLivre
CreerItems <|-- CreerFilm
CreerItems <|-- CreerJeuVideo

Collection "1" *-- "0..*" Item : contient
Item "1" -- "0..1" Pret : prêt en cours
Item --> StatutItem
FabriqueItems ..> Item : crée
HistoriqueCommandes "1" o-- "0..*" Commande : mémorise
Commande --> Collection : modifie
DepotJson ..> Item : enregistre

@enduml
```

## Patron commande

```plantuml
@startuml
skinparam classAttributeIconSize 0

abstract class Commande {
    #collection : Collection
    +{abstract} executer() : None
    +{abstract} annuler() : None
}

class AjouterItemCommande
class SupprimerItemCommande
class ModifierItemCommande
class PreterItemCommande
class RetournerItemCommande
class RetirerItemCommande
class RemettreEnCirculationCommande
class ImporterItemsCommande

class HistoriqueCommandes {
    -a_annuler : list[Commande]
    -a_refaire : list[Commande]
    +peut_annuler : bool
    +peut_refaire : bool
    +executer(commande : Commande) : None
    +annuler() : None
    +refaire() : None
    +vider() : None
}

class Collection

Commande <|-- AjouterItemCommande
Commande <|-- SupprimerItemCommande
Commande <|-- ModifierItemCommande
Commande <|-- PreterItemCommande
Commande <|-- RetournerItemCommande
Commande <|-- RetirerItemCommande
Commande <|-- RemettreEnCirculationCommande
Commande <|-- ImporterItemsCommande

HistoriqueCommandes "1" o-- "0..*" Commande : mémorise
Commande --> Collection : modifie

@enduml
```

## App/ui

```plantuml
@startuml
skinparam classAttributeIconSize 0

class FenetrePrincipale {
    -modifie : bool
    -rafraichir() : None
    -executer(commande : Commande) : bool
}

class TableauItems {
    +afficher(items : list[Item]) : None
    +identifiant_selectionne() : str | None
}

class FormulaireItem {
    +item_cree : Signal
}

class FormulairePret {
    +pret_cree : Signal
}

class ImportCsv {
    +progression : Signal
    +items_lus : Signal
    +erreur : Signal
    +run() : None
}

class FenetreStatistiques

class Collection
class HistoriqueCommandes
class Commande
class Gjson
class Configuration {
    +fichier_donnees : str
    +duree_pret_jours : int
}
class LecteurCsv
class CreerItems

FenetrePrincipale "1" *-- "1" TableauItems : affiche
FenetrePrincipale ..> FormulaireItem : ouvre
FenetrePrincipale ..> FormulairePret : ouvre
FenetrePrincipale ..> FenetreStatistiques : ouvre
FenetrePrincipale ..> ImportCsv : lance

FenetrePrincipale --> Collection
FenetrePrincipale --> HistoriqueCommandes
FenetrePrincipale --> Gjson
FenetrePrincipale --> Configuration
FenetrePrincipale ..> Commande : crée
FormulaireItem ..> CreerItems : utilise (CREATEURS)
ImportCsv ..> LecteurCsv : utilise
FenetreStatistiques ..> Collection : lit

@enduml
```

## Exeptiion

```plantuml
@startuml
skinparam classAttributeIconSize 0

class Exception
class BibliothequeError
class ActionInvalideError
class DonneeInvalideError
class ItemIntrouvableError
class ItemDejaPresentError
class PersistanceError

Exception <|-- BibliothequeError
BibliothequeError <|-- ActionInvalideError
BibliothequeError <|-- DonneeInvalideError
BibliothequeError <|-- ItemIntrouvableError
BibliothequeError <|-- ItemDejaPresentError
BibliothequeError <|-- PersistanceError

@enduml
```
