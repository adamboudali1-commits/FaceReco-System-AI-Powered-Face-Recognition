#!/bin/bash

# Script de démarrage pour le projet de reconnaissance faciale

echo "🚀 Démarrage du système de reconnaissance faciale..."

# Créer les répertoires nécessaires
echo "📁 Création des répertoires..."
mkdir -p known_faces
mkdir -p uploads
mkdir -p static/images
mkdir -p models
mkdir -p logs

# Vérifier si Docker est installé
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Veuillez installer Docker pour continuer."
    exit 1
fi

# Vérifier si Docker Compose est installé
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé. Veuillez installer Docker Compose pour continuer."
    exit 1
fi

echo "✅ Docker et Docker Compose sont disponibles"

# Construire et démarrer les conteneurs
echo "🔨 Construction de l'image Docker..."
docker-compose build

echo "🚀 Démarrage des services..."
docker-compose up -d

# Attendre que le service soit prêt
echo "⏳ Attente du démarrage des services..."
sleep 10

# Vérifier le statut des conteneurs
echo "📊 Statut des conteneurs:"
docker-compose ps

# Afficher les logs
echo "📋 Logs du service:"
docker-compose logs face-recognition-app

echo ""
echo "🎉 Le système de reconnaissance faciale est maintenant démarré!"
echo "🌐 Accédez à l'application web: http://localhost:5000"
echo ""
echo "Commandes utiles:"
echo "  - Voir les logs: docker-compose logs -f"
echo "  - Arrêter les services: docker-compose down"
echo "  - Redémarrer: docker-compose restart"
echo ""