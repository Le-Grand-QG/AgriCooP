# AgriCoop CI

Logiciel de gestion des livraisons de cacao et du paiement bord champ
d'une coopérative de la région du Gbêkê.
Projet d'initiation au développement - L1 Génie Logiciel - USAT Bouaké - 2026-2027.

## Fonctionnalités
- Enregistrement d'une livraison avec saisie robuste (virgule acceptée)
- Paiement au prix bord champ (1 200 FCFA/kg), refus des lots > 8,0 % d'humidité
- Sauvegarde et rechargement automatique dans `livraisons.csv`
- Statistiques de campagne et répartition par village
- Noms affichés en initiales (loi n° 2013-450)
- Bonus : relevé par producteur et conversion en sacs de 64 kg

## Prérequis
Python 3 uniquement (bibliothèque standard), aucune connexion Internet.

## Lancer le programme
    python agricoop.py

Pour la démonstration, copier d'abord les données fictives :

    copy donnees_exemple.csv livraisons.csv      (Windows)
    cp donnees_exemple.csv livraisons.csv        (Linux / macOS)

## Lancer les tests
    python test_agricoop.py

## Équipe (Scrum)
- Product Owner : ...
- Scrum Master : ...
- Développeurs : ...

## Déclaration d'usage de l'IA
Une première version du code a été proposée par un assistant d'IA (Claude).
L'équipe l'a relue, testée avec ses propres cas et peut expliquer chaque ligne.
À compléter : parties modifiées ou réécrites par l'équipe.

## Données personnelles
Le fichier `livraisons.csv` (données réelles) est exclu du dépôt par `.gitignore`.
Seules des données fictives (`donnees_exemple.csv`) sont publiées.
