#!/bin/bash

###############################################
# 🛑 SCRIPT PANIC - RESTAURATION GIT
# Projet : projet_de_developpement_sgbd
###############################################

cd "$(dirname "$0")"

echo "------------------------------------------"
echo "🛑 MODE PANIC ACTIVÉ"
echo "📁 Projet : projet_de_developpement_sgbd"
echo "------------------------------------------"

# Vérifier que c'est bien un repo git
if [ ! -d ".git" ]; then
    echo "❌ Erreur : ce dossier n'est pas un dépôt Git."
    exit 1
fi

# Afficher l'état actuel
echo "📌 État actuel du dépôt :"
git status

echo ""
echo "⚠️ ATTENTION ⚠️"
echo "Ce script va SUPPRIMER toutes les modifications locales."
echo "Retour à l'état du DERNIER COMMIT."
echo ""

read -p "❓ Es-tu sûr ? (oui / non) : " confirm

if [ "$confirm" != "oui" ]; then
    echo "❌ Opération annulée."
    exit 0
fi

echo "🔄 Annulation des fichiers modifiés..."
git restore .

echo "🧹 Suppression des fichiers non suivis..."
git clean -fd

echo "🔙 Retour au dernier commit..."
git reset --hard HEAD

echo "📥 Synchronisation avec GitHub..."
git fetch origin
git reset --hard origin/main

echo "✅ RESTAURATION TERMINÉE"
echo "➡️ Le projet est revenu à l'état propre du dernier push GitHub."
