# bibliotheque

## Objectif du logiciel

L'objectif du logiciel est de pouvoir fonctionner comme un logiciel de gestion de l'inventaire des bobliotheque (livre , film, jeux ,etc...)

## Fonctionalite principale du logiciel

Dans le logiciel nous pouvons voir l'inventaire de la collection, de connaitre les emprunts e temps reel et quand le pret doit etre retourne, on peut aussi voir le status de chaque item.
en outre :
- CRUD complet sur chaque type d'item avec validation
- Gestion du pret (duree de pret , date de retour , mise a jour du status, gerer aussi les endommage)
- Fonctionnalite de recherche avec filtre et tri
- Une mise a place de l'historique
- Sauvegarde et statistique
- Annuler / Rétablir une action
- importer les items depuis un fichier csv avec barre de progression

## Instruction de lancement
- ouvrir le projet avec votre ide de votre choix.
- uv est deja presente dans le projet, lancer l'application avec uv run python main.py dans l'invite de commande de votre ide
- l'application s'ouvre
- On y vois le tableau affichant les items ,une barre de recherche et filtre ,une barre d'etat...

## Architecture

Bibliotheque/
  main.py
  config.toml
  pyproject.toml
    app/
       core/
           item.py 
           livre.py, film.py, jeu_video.py
           pret.py
           statut_item.py
           collection.py
           creer_items.py, creer_livre.py, creer_film.py, creer_jeu_video.py, createurs.py
           commande.py, commandes_items.py, historique_commandes.py
           g_json.py
           lecteur_csv.py
           configuration.py
           exceptions.py
       ui/
          fenetre_principale.py
          tableau_items.py
          formulaire_item.py, formulaire_pret.py
          fenetre_statistisques.py
          import_csv.py
          textes.py
    tests/