"""AgriCoop CI - Gestion des livraisons de cacao et du paiement bord champ.

Projet d'initiation au développement - L1 Génie Logiciel - USAT Bouaké
ECUE OUT21012 - Année académique 2026-2027.
"""

import csv
import os

# --- Paramètres de campagne : à modifier ICI uniquement ---
PRIX_BORD_CHAMP = 1200          # FCFA/kg, campagne 2026-2027
HUMIDITE_MAX = 8.0              # % ; au-delà, le lot est refusé
POIDS_SAC = 64                  # kg par sac de cacao (bonus)
FICHIER = "livraisons.csv"
CHAMPS = ["code_producteur", "nom", "village", "poids_kg", "humidite"]


# ===================== Fonctions de calcul =====================

def est_accepte(humidite):
    """Retourne True si le taux d'humidité respecte le seuil autorisé."""
    return humidite <= HUMIDITE_MAX


def calculer_paiement(poids_kg, humidite, prix=PRIX_BORD_CHAMP):
    """Retourne le montant à payer (FCFA) ; 0 si le lot est refusé."""
    if poids_kg <= 0:
        raise ValueError("Le poids doit être positif.")
    if not est_accepte(humidite):
        return 0
    return round(poids_kg * prix)


def formater_fcfa(montant):
    """Ajoute un espace comme séparateur de milliers : 150600 -> '150 600'."""
    return f"{montant:,}".replace(",", " ")


def masquer_nom(nom):
    """Pseudonymise un nom par ses initiales : 'Kouassi Ama' -> 'K. A.'."""
    initiales = []
    for partie in nom.split():
        initiales.append(partie[0].upper() + ".")
    return " ".join(initiales)


def convertir_en_sacs(poids_kg):
    """Retourne le nombre de sacs complets de 64 kg et le reste en kg."""
    sacs = int(poids_kg // POIDS_SAC)
    reste = poids_kg % POIDS_SAC
    return sacs, reste


def statistiques(livraisons):
    """Calcule les indicateurs de campagne et les kg acceptés par village."""
    stats = {
        "nb_livraisons": len(livraisons),
        "nb_refuses": 0,
        "total_kg": 0.0,
        "total_fcfa": 0,
        "par_village": {},
    }
    for liv in livraisons:
        if not est_accepte(liv["humidite"]):
            stats["nb_refuses"] += 1
            continue
        village = liv["village"]
        stats["total_kg"] += liv["poids_kg"]
        stats["total_fcfa"] += calculer_paiement(liv["poids_kg"],
                                                 liv["humidite"])
        ancien = stats["par_village"].get(village, 0)
        stats["par_village"][village] = ancien + liv["poids_kg"]
    return stats


def releve_producteur(livraisons, code):
    """Retourne le total livré et payé pour un code producteur donné."""
    releve = {"nb_livraisons": 0, "total_kg": 0.0, "total_fcfa": 0,
              "nom": "", "village": ""}
    for liv in livraisons:
        if liv["code_producteur"] == code:
            releve["nb_livraisons"] += 1
            releve["nom"] = liv["nom"]
            releve["village"] = liv["village"]
            if est_accepte(liv["humidite"]):
                releve["total_kg"] += liv["poids_kg"]
                releve["total_fcfa"] += calculer_paiement(liv["poids_kg"],
                                                          liv["humidite"])
    return releve


# ===================== Saisie robuste =====================

def lire_texte(message):
    """Demande un texte non vide et retire les espaces superflus."""
    while True:
        texte = input(message).strip()
        if texte:
            return texte
        print("  Ce champ est obligatoire.")


def lire_nombre(message, strictement_positif=False):
    """Demande un nombre réel jusqu'à obtenir une saisie valide."""
    while True:
        try:
            valeur = float(input(message).strip().replace(",", "."))
        except ValueError:
            print("  Saisie invalide : entrez un nombre (ex. 125.5).")
            continue
        if valeur < 0 or (strictement_positif and valeur == 0):
            print("  Valeur invalide : le nombre doit être positif.")
            continue
        return valeur


# ===================== Fichier CSV =====================

def charger_livraisons(fichier=FICHIER):
    """Lit le fichier CSV et retourne une liste de dictionnaires."""
    if not os.path.exists(fichier):
        return []
    livraisons = []
    with open(fichier, newline="", encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            try:
                ligne["poids_kg"] = float(ligne["poids_kg"])
                ligne["humidite"] = float(ligne["humidite"])
            except (ValueError, TypeError):
                print("  Ligne ignorée (données invalides) :", ligne)
                continue
            livraisons.append(ligne)
    return livraisons


def sauvegarder_livraisons(livraisons, fichier=FICHIER):
    """Écrit la liste des livraisons dans le fichier CSV."""
    with open(fichier, "w", newline="", encoding="utf-8") as f:
        ecrivain = csv.DictWriter(f, fieldnames=CHAMPS)
        ecrivain.writeheader()
        ecrivain.writerows(livraisons)


# ===================== Affichage (menu) =====================

def ajouter_livraison(livraisons):
    """Saisit une livraison, l'ajoute à la liste et affiche le montant."""
    print("\n--- Nouvelle livraison ---")
    code = lire_texte("Code producteur (ex. P001) : ").upper()
    nom = lire_texte("Nom et prénoms : ").title()
    village = lire_texte("Village : ").title()
    poids = lire_nombre("Poids livré (kg) : ", strictement_positif=True)
    humidite = lire_nombre("Taux d'humidité (%) : ")
    livraisons.append({"code_producteur": code, "nom": nom,
                       "village": village, "poids_kg": poids,
                       "humidite": humidite})
    if est_accepte(humidite):
        montant = calculer_paiement(poids, humidite)
        print(f"  Lot ACCEPTÉ : {formater_fcfa(montant)} FCFA à payer.")
    else:
        print(f"  Lot REFUSÉ (humidité {humidite} % > {HUMIDITE_MAX} %). "
              "Montant : 0 FCFA.")


def lister(livraisons):
    """Affiche toutes les livraisons avec les noms masqués."""
    if not livraisons:
        print("\nAucune livraison enregistrée.")
        return
    print("\n=== Liste des livraisons ===")
    print(f"{'Code':<6}{'Producteur':<12}{'Village':<12}"
          f"{'Poids':>10}{'Humid.':>9}  Montant")
    for liv in livraisons:
        if est_accepte(liv["humidite"]):
            montant = calculer_paiement(liv["poids_kg"], liv["humidite"])
            texte = formater_fcfa(montant) + " FCFA"
        else:
            texte = "REFUSÉ"
        print(f"{liv['code_producteur']:<6}{masquer_nom(liv['nom']):<12}"
              f"{liv['village']:<12}{liv['poids_kg']:>7.1f} kg"
              f"{liv['humidite']:>7.1f} %  {texte}")
    print("(Noms masqués : protection des données, loi n° 2013-450)")


def afficher_statistiques(livraisons):
    """Affiche les indicateurs de la campagne."""
    s = statistiques(livraisons)
    print("\n=== Statistiques campagne 2026-2027 ===")
    print(f"Nombre de livraisons : {s['nb_livraisons']}")
    print(f"Lots refusés         : {s['nb_refuses']}")
    print(f"Cacao accepté        : {s['total_kg']:.1f} kg")
    print(f"Montant total        : {formater_fcfa(s['total_fcfa'])} FCFA")
    print("Répartition par village :")
    for village, kg in s["par_village"].items():
        print(f"  - {village:<12} {kg:>8.1f} kg")


def afficher_releve(livraisons):
    """Affiche le relevé d'un producteur et sa conversion en sacs (bonus)."""
    code = lire_texte("Code producteur : ").upper()
    r = releve_producteur(livraisons, code)
    if r["nb_livraisons"] == 0:
        print(f"  Aucun producteur avec le code {code}.")
        return
    sacs, reste = convertir_en_sacs(r["total_kg"])
    print("=" * 36)
    print(f" RELEVÉ PRODUCTEUR - {code}")
    print("=" * 36)
    print(f"Producteur  : {masquer_nom(r['nom'])} ({r['village']})")
    print(f"Livraisons  : {r['nb_livraisons']}")
    print(f"Total livré : {r['total_kg']:.1f} kg (accepté)")
    print(f"Soit        : {sacs} sac(s) de {POIDS_SAC} kg + {reste:.1f} kg")
    print(f"Total payé  : {formater_fcfa(r['total_fcfa'])} FCFA")
    print("=" * 36)


def menu():
    """Boucle principale du programme."""
    livraisons = charger_livraisons()
    print(f"{len(livraisons)} livraison(s) chargée(s) depuis {FICHIER}.")
    while True:
        print("\n=== AgriCoop CI ===")
        print("1. Enregistrer une livraison")
        print("2. Lister les livraisons")
        print("3. Statistiques de la campagne")
        print("4. Enregistrer et quitter")
        print("5. Relevé d'un producteur (bonus)")
        choix = input("Votre choix : ").strip()
        if choix == "1":
            ajouter_livraison(livraisons)
        elif choix == "2":
            lister(livraisons)
        elif choix == "3":
            afficher_statistiques(livraisons)
        elif choix == "4":
            sauvegarder_livraisons(livraisons)
            print("Données enregistrées. Au revoir !")
            break
        elif choix == "5":
            afficher_releve(livraisons)
        else:
            print("Choix inconnu.")


if __name__ == "__main__":
    menu()
