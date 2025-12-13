#!/bin/bash

###############################################
# 🚀 SCRIPT AUTOMATIQUE POUR GIT (Linux Mint)
# Projet : projet_de_developpement_sgbd
# Repo GitHub : alzuhairia/projet_de_developpement_sgbd
###############################################

# Se placer dans le dossier du script
cd "$(dirname "$0")"

echo "-----------------------------------"
echo "🚀 SCRIPT DE MISE À JOUR GIT"
echo "📁 Projet : projet_de_developpement_sgbd"
echo "-----------------------------------"

# Vérifier que le remote origin est correct
remote_url=$(git remote get-url origin 2>/dev/null)

expected_url="git@github.com:alzuhairia/projet_de_developpement_sgbd.git"

if [ "$remote_url" != "$expected_url" ]; then
    echo "⚠️ Remote incorrect détecté !"
    echo "➡️ Remplacement par : $expected_url"
    git remote remove origin 2>/dev/null
    git remote add origin "$expected_url"
fi

echo "🔗 Remote actuel : $(git remote get-url origin)"

# Demander un message de commit
read -p "📝 Entrez un titre pour le commit : " titre

if [ -z "$titre" ]; then
    echo "❌ Erreur : vous devez entrer un titre pour le commit."
    exit 1
fi

# Ajouter date/heure
commit_message="$titre - $(date +"%Y-%m-%d %H:%M:%S")"

echo "🔄 Ajout des fichiers..."
git add .

# Vérifier s'il y a quelque chose à commit
if git diff --cached --quiet; then
    echo "ℹ️ Aucun changement. Rien à commit."
    exit 0
fi

echo "💾 Création du commit..."
git commit -m "$commit_message"

echo "📤 Envoi à GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo "✔️ Succès ! Mise à jour envoyée sur GitHub."
else
    echo "❌ Échec du push."
    echo "➡️ Conseil : vérifiez votre connexion ou votre SSH."
fi
