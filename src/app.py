from flask import Flask, render_template, request, redirect, url_for, flash
import os

# Import des fonctions des couches inférieures (via le nom du paquet 'src')
# Cela suppose que nous lançons l'application via 'python -m src.app'
from src.dal.db_access import get_tableau_de_bord_data, ArticleIndisponibleError, valider_panier_transactionnel

# Pour l'UI/BLL, on ne définit pas les stubs ici pour l'exemple
# from src.dal.db_access import get_all_articles, get_article_by_id
# from src.bll.business_logic import calculer_prix_location 

app = Flask(__name__)
# Une bonne pratique : la clé secrète doit être lue depuis une variable d'environnement
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'default_secret_dev') 

# Ajoutez une clé secrète dans votre .env : FLASK_SECRET_KEY='ma_cle_ultra_secrete_123'

# -----------------
# A. Tableau de Bord (Page d'accueil)
# -----------------
@app.route('/')
def index():
    try:
        # L'UI appelle uniquement une fonction du DAL qui retourne le résultat agrégé
        dashboard_data = get_tableau_de_bord_data() 
        return render_template('index.html', data=dashboard_data)
    except Exception as e:
        # Gestion des erreurs techniques (Traduction dans le DAL)
        flash(f"Erreur lors du chargement du Tableau de Bord : {e}", 'error')
        return render_template('index.html', data={'ca_30_jours': 'N/A', 'top_5_rentables': [], 'alertes_retard': []})

# -----------------
# B. Gestion du Parc (CRUD - Stubs pour l'exemple)
# -----------------
@app.route('/articles')
def gerer_articles():
    # Simuler des articles pour l'instant
    articles = [{'article_id': 1, 'nom': 'Marteau Piqueur'}, {'article_id': 2, 'nom': 'Bétonnière'}]
    # try:
    #     articles = get_all_articles() 
    # except Exception as e:
    #     flash(f"Erreur de lecture du catalogue : {e}", 'error')
    #     articles = []
    
    # NOTE: Il faut créer src/templates/articles.html pour cette route
    return render_template('articles.html', articles=articles)

# Ajout d'une route temporaire pour le formulaire de location (Nécessaire pour le redirect)
@app.route('/location/form')
def formulaire_location():
    # Créer src/templates/location.html pour cette route
    return render_template('location.html') 

# -----------------
# C. Création de Location (Cœur de la transaction)
# -----------------
@app.route('/location/valider', methods=['POST'])
def valider_location():
    # 1. Récupération des données du formulaire (simplifié)
    client_id = request.form.get('client_id', 1) # Valeur par défaut pour le test
    date_debut = request.form.get('date_debut')
    date_fin = request.form.get('date_fin')
    articles_selectionnes = request.form.getlist('article_ids')
    
    # 2. Préparation des données BLL/DAL
    contrat_data = {
        'client_id': client_id, 
        'date_debut': date_debut, 
        'date_fin_prevue': date_fin, 
        'montant_total': 120.00 # Simulé
    }
    # NOTE: En réalité, les lignes_panier devraient être construites ici
    lignes_panier = [{'article_id': 1, 'prix_unitaire': 50.0, 'duree': 10}] # Simulé
    
    # 3. Appel au DAL (avec transaction)
    try:
        contrat_id = valider_panier_transactionnel(contrat_data, lignes_panier)
        flash(f"Contrat {contrat_id} validé avec succès ! (Transaction COMMIT)", 'success')
        return redirect(url_for('index'))

    except ArticleIndisponibleError as e:
        # Erreur Concurrence / Stock : Message explicite
        flash(f"**Conflit de Stock** : {e}", 'warning')
        return redirect(url_for('formulaire_location')) 
        
    except Exception as e:
        # Erreur Technique catchée par le DAL et traduite
        flash(f"Échec de la validation de la location : {e}", 'error')
        return redirect(url_for('formulaire_location'))

if __name__ == '__main__':
    # Doit être exécuté depuis la racine avec 'python -m src.app'
    app.run(debug=True)