import os
from dotenv import load_dotenv
import psycopg

# 1. Charger les variables d'environnement
# Cette fonction cherche un fichier .env à la racine du projet
load_dotenv() 

# Récupère la chaîne de connexion
DB_URL = os.getenv("DATABASE_URL")

def get_db_connection():
    """
    Établit et retourne une connexion à la base de données.
    Lève une exception si la connexion est impossible.
    """
    if not DB_URL:
        # Erreur pour le développeur si le .env n'est pas chargé
        raise ValueError("DATABASE_URL non trouvée. Vérifiez le fichier .env.")

    try:
        # Tente d'établir la connexion
        conn = psycopg.connect(DB_URL)
        print("Connexion à la base de données réussie.")
        return conn
    except psycopg.OperationalError as e:
        # Gère l'exception technique (DB non démarrée, mot de passe incorrect, etc.)
        print(f"Erreur de connexion à la base de données: {e}")
        # Lève une exception plus générique pour les couches BLL et UI
        raise Exception("Connexion DB impossible.")


# 2. Exemple de fonction CRUD : Récupérer tous les clients
# NOTE: Cette fonction va échouer tant que la table 'client' n'existe pas.
def get_all_clients():
    """Récupère tous les clients depuis la base de données."""
    conn = None
    try:
        conn = get_db_connection()
        
        # Le curseur permet d'exécuter des commandes SQL
        with conn.cursor() as cur:
            # Requete simple (l'utilisation de requêtes paramétrées est OBLIGATOIRE pour l'insertion/mise à jour)
            cur.execute("SELECT client_id, nom, est_vip FROM client ORDER BY nom;")
            clients = cur.fetchall()
            return clients
            
    # Le 'finally' garantit que la connexion est fermée, même en cas d'erreur
    finally:
        if conn:
            conn.close()
            print("Connexion à la base de données fermée.")

# ... (votre code existant de get_db_connection et get_all_clients) ...

class ArticleIndisponibleError(Exception):
    """Erreur levée si un article n'est plus disponible au moment de la transaction."""
    pass

def valider_panier_transactionnel(contrat_data: dict, lignes_panier: list):
    """
    Validation transactionnelle atomique du panier de location. (ACID)
    
    contrat_data: {client_id, date_debut, date_fin_prevue, a_eu_retard, montant_total}
    lignes_panier: [{article_id, prix_unitaire, duree}, ...]
    
    NOTE: Les requêtes d'INSERT et d'UPDATE sont simplifiées ou commentées
    car le schéma complet de la DB n'est pas implémenté ici.
    """
    conn = get_db_connection()
    try:
        # --- 1. BEGIN TRANSACTION (Automatique avec psycopg.connect) ---
        
        with conn.cursor() as cur:
            # 1.1 Simuler l'insertion du Contrat (REQUIERT LA TABLE CONTRAT_LOCATION)
            # Dans un cas réel, cette insertion utiliserait toutes les données de contrat_data
            # Exemple : cur.execute("INSERT INTO CONTRAT_LOCATION (client_id, montant_total) VALUES (%s, %s) RETURNING contrat_id;", (contrat_data['client_id'], contrat_data['montant_total']))
            # Pour le test, simuler un contrat_id
            contrat_id = 1234 
            # Si la table CONTRAT_LOCATION existe, décommenter la ligne et adapter :
            # contrat_id = cur.fetchone()[0] 

            # 1.2 Parcourir et valider chaque article
            for ligne in lignes_panier:
                article_id = ligne['article_id']

                # --- 2. Gérer la Concurrence et la Règle d'Intégrité ---
                # Verrouillage : SELECT FOR UPDATE empêche une autre transaction d'interférer.
                # (REQUIERT LA TABLE ARTICLE)
                try:
                    cur.execute("SELECT statut FROM article WHERE article_id = %s FOR UPDATE;", (article_id,))
                    resultat = cur.fetchone()
                except psycopg.ProgrammingError:
                    # Gérer l'exception si la table 'article' n'existe pas encore pour le test
                    print(f"ATTENTION : La table 'article' n'existe pas. Impossible de tester FOR UPDATE pour l'ID {article_id}.")
                    statut_actuel = 'Disponible' # Simuler la disponibilité pour continuer
                else:
                    if not resultat:
                        raise ArticleIndisponibleError(f"Article ID {article_id} introuvable.")
                    
                    statut_actuel = resultat[0]

                if statut_actuel != 'Disponible':
                    # Déclenche le Rollback dans le bloc except
                    raise ArticleIndisponibleError(f"Article ID {article_id} n'est pas disponible (Statut: {statut_actuel}).") 

                # Si disponible, changer le statut à 'Loué' (REQUIERT LA TABLE ARTICLE)
                # cur.execute("UPDATE article SET statut = 'Loué' WHERE article_id = %s;", (article_id,))
                
                # Simuler l'insertion de la ligne de contrat (REQUIERT LA TABLE LIGNE_CONTRAT)
                # cur.execute("INSERT INTO LIGNE_CONTRAT (contrat_id, article_id) VALUES (%s, %s)", (contrat_id, article_id))
                
            # --- 3. COMMIT (Succès) ---
            conn.commit()
            print(f"Contrat {contrat_id} validé (COMMIT).")
            return contrat_id

    except ArticleIndisponibleError as e:
        # Erreur métier/concurrence, on annule tout
        conn.rollback()
        raise Exception(f"Validation annulée : {e}") 
        
    except psycopg.Error as e:
        # Erreur technique/Violation de contrainte d'intégrité
        conn.rollback()
        raise Exception(f"Erreur technique lors de la validation : {e}. Contactez le support.")
        
    finally:
        if conn:
            conn.close()



def get_ca_30_jours():
    """Calcule le chiffre d'affaires total sur les 30 derniers jours."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # REQUIERT LA TABLE CONTRAT_LOCATION
            sql = "SELECT SUM(montant_total) FROM CONTRAT_LOCATION WHERE date_debut >= (CURRENT_DATE - INTERVAL '30 days');"
            cur.execute(sql)
            ca = cur.fetchone()[0]
            return ca if ca is not None else 0.0
    finally:
        if conn: conn.close()

def get_top_5_rentables():
    """Récupère les 5 modèles les plus rentables sur le dernier mois."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # REQUIERT les tables LIGNE_CONTRAT, CONTRAT_LOCATION, ARTICLE, MODELE
            sql = """
            SELECT 
                M.nom_modele, 
                SUM(CL.montant_total) AS rentabilite_totale
            FROM LIGNE_CONTRAT LC
            JOIN CONTRAT_LOCATION CL ON LC.contrat_id = CL.contrat_id
            JOIN ARTICLE A ON LC.article_id = A.article_id
            JOIN MODELE M ON A.modele_id = M.modele_id
            WHERE CL.date_debut >= (CURRENT_DATE - INTERVAL '30 days')
            GROUP BY M.nom_modele
            ORDER BY rentabilite_totale DESC
            LIMIT 5;
            """
            cur.execute(sql)
            return cur.fetchall()
    finally:
        if conn: conn.close()

def get_alerte_retards():
    """Liste tous les articles dont la date de fin prévue est dépassée (non retournés)."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # REQUIERT les tables CONTRAT_LOCATION, CLIENT, LIGNE_CONTRAT, ARTICLE
            sql = """
            SELECT 
                A.no_serie, 
                C.nom, 
                L.date_fin_prevue
            FROM CONTRAT_LOCATION L
            JOIN CLIENT C ON L.client_id = C.client_id
            JOIN LIGNE_CONTRAT LC ON L.contrat_id = LC.contrat_id
            JOIN ARTICLE A ON LC.article_id = A.article_id
            WHERE L.date_retour_reel IS NULL 
            AND L.date_fin_prevue < CURRENT_DATE;
            """
            cur.execute(sql)
            return cur.fetchall()
    finally:
        if conn: conn.close()




def get_tableau_de_bord_data():
    """
    Récupère toutes les données agrégées nécessaires au tableau de bord.
    """
    data = {}
    try:
        # Appeler les fonctions d'agrégation
        data['ca_30_jours'] = get_ca_30_jours()
        data['top_5_rentables'] = get_top_5_rentables()
        data['alertes_retard'] = get_alerte_retards()
        # Ajoutez ici d'autres agrégations si nécessaire (ex: nombre_articles_loues)
        return data
    except Exception as e:
        # Gérer et masquer l'erreur technique pour le DAL
        raise Exception("Impossible de charger les données du Tableau de Bord (Erreur DB).")
        
# NOTE: Vous devez aussi ajouter des stubs (fonctions vides) pour get_all_articles 
# et get_article_by_id si vous les utilisez dans app.py.
# Ex: def get_all_articles(): return []



# Ajoutez un test d'exécution dans le if __name__ == '__main__': de db_access.py pour valider la transaction :
# Exemple de données de test (vous devez adapter si vous implémentez les tables DB)
if __name__ == '__main__':
    # ... (Ancien test get_db_connection) ...
    
    # Nouveau test transactionnel
    try:
        data_panier = {
            'client_id': 1, 
            'montant_total': 120.00
        }
        lignes = [
            {'article_id': 1, 'prix_unitaire': 50.0},
            {'article_id': 2, 'prix_unitaire': 70.0},
        ]
        
        # Pour ce test, nous ne gérons que le succès simulé car les tables ne sont pas créées.
        valider_panier_transactionnel(data_panier, lignes)
        
    except Exception as e:
        print(f"Erreur lors du test de validation : {e}")



if __name__ == '__main__':
    # Ceci est un bloc de test pour s'assurer que la connexion fonctionne
    try:
        # Nous allons juste tester la connexion, pas la fonction get_all_clients() car la table n'existe pas encore.
        get_db_connection()
        print("Test de la DAL réussi.")
        
    except Exception as e:
        print(f"Test de la DAL ÉCHOUÉ : {e}")