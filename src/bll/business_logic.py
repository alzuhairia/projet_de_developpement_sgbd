from src.dal import db_access # Gardons l'import pour la fonction de test ci-dessous

def calculer_prix_location(prix_journalier_article: float, duree_jours: int, est_client_vip: bool, a_eu_retard: bool) -> float:
    """
    Calcule le prix total de la location selon l'algorithme défini par le client.
    Le BLL gère ici uniquement la logique de tarification.
    """
    remise_totale = 0.0
    surcharge_totale = 0.0

    # 1. Remise durée (Référence)
    if duree_jours > 7:
        remise_totale += 0.10

    # 2. Remise Client VIP (cumulable) (Référence)
    if est_client_vip:
        remise_totale += 0.15

    # 3. Surcharge pour Risque (Retard) (Référence)
    if a_eu_retard:
        surcharge_totale += 0.05

    # Calcul du taux final
    taux_final = 1.0 - remise_totale + surcharge_totale
    
    # Assurer que le taux est non négatif
    taux_final = max(0.0, taux_final)
    
    prix_total_location = prix_journalier_article * duree_jours * taux_final
    
    return round(prix_total_location, 2)


# ... (votre fonction calculer_prix_location) ...

if __name__ == '__main__':
    # Test 1: Durée longue, client standard, aucun retard
    # (1 - 0.10) * 10 jours * 10.00 = 90.00
    prix_test_1 = calculer_prix_location(prix_journalier_article=10.00, duree_jours=10, est_client_vip=False, a_eu_retard=False)
    print(f"Test 1 (Longue, Standard) : {prix_test_1} EUR (Attendu : 90.00)")
    
    # Test 2: VIP, court terme, avec retard (toutes les règles)
    # (1 - 0.15 + 0.05) * 5 jours * 10.00 = 0.90 * 50 = 45.00
    prix_test_2 = calculer_prix_location(prix_journalier_article=10.00, duree_jours=5, est_client_vip=True, a_eu_retard=True)
    # ⚠️ CORRECTION du commentaire Attendu : 45.00 (au lieu de 40.00)
    print(f"Test 2 (VIP, Court, Retard) : {prix_test_2} EUR (Attendu : 45.00)")