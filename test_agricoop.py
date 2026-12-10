"""Tests automatiques d'AgriCoop CI (lancer : python test_agricoop.py)."""

import os

from agricoop import (calculer_paiement, masquer_nom, statistiques,
                      convertir_en_sacs, formater_fcfa,
                      sauvegarder_livraisons, charger_livraisons)

DONNEES = [
    {"code_producteur": "P001", "nom": "Kouassi Ama",
     "village": "Sakassou", "poids_kg": 125.5, "humidite": 7.2},
    {"code_producteur": "P002", "nom": "Yao Koffi",
     "village": "Brobo", "poids_kg": 80.0, "humidite": 9.5},
    {"code_producteur": "P003", "nom": "Konan Adjoua",
     "village": "Sakassou", "poids_kg": 64.0, "humidite": 8.0},
    {"code_producteur": "P004", "nom": "Kouadio Serge",
     "village": "Diabo", "poids_kg": 200.0, "humidite": 6.5},
]


def test_paiement_normal():
    """Cas de référence du cahier des charges."""
    assert calculer_paiement(100, 7) == 120000


def test_limite_humidite():
    """8,0 % exactement est accepté."""
    assert calculer_paiement(50, 8.0) == 60000


def test_lot_refuse():
    """Au-delà de 8 %, le montant est 0."""
    assert calculer_paiement(100, 9) == 0
    assert calculer_paiement(100, 8.1) == 0


def test_poids_negatif():
    """Un poids négatif ou nul déclenche une ValueError."""
    try:
        calculer_paiement(-5, 7)
        assert False, "ValueError attendue"
    except ValueError:
        pass


def test_masquer_nom():
    assert masquer_nom("Kouassi Ama") == "K. A."
    assert masquer_nom("konan adjoua") == "K. A."


def test_statistiques():
    s = statistiques(DONNEES)
    assert s["nb_livraisons"] == 4
    assert s["nb_refuses"] == 1
    assert s["total_kg"] == 389.5
    assert s["total_fcfa"] == 467400
    assert s["par_village"] == {"Sakassou": 189.5, "Diabo": 200.0}


def test_sacs():
    assert convertir_en_sacs(125.5) == (1, 61.5)
    assert convertir_en_sacs(128) == (2, 0)


def test_format_fcfa():
    assert formater_fcfa(150600) == "150 600"


def test_csv_aller_retour():
    """Ce qui est sauvegardé doit être relu à l'identique."""
    fichier = "test_temp.csv"
    sauvegarder_livraisons(DONNEES, fichier)
    relu = charger_livraisons(fichier)
    os.remove(fichier)
    assert relu == DONNEES


if __name__ == "__main__":
    tests = [test_paiement_normal, test_limite_humidite, test_lot_refuse,
             test_poids_negatif, test_masquer_nom, test_statistiques,
             test_sacs, test_format_fcfa, test_csv_aller_retour]
    for test in tests:
        test()
        print("OK -", test.__name__)
    print(f"Tous les tests sont passés ! ({len(tests)}/{len(tests)})")
