# 🎯 Système de Reconnaissance Faciale Avancé

Un système complet de reconnaissance faciale avec détection des émotions, estimation d'âge, genre, origine ethnique et identification de personnes. Développé avec Python, OpenCV, et déployable avec Docker.

## 🚀 Fonctionnalités

- **👤 Reconnaissance Faciale** : Identification de personnes connues
- **😊 Détection d'Émotions** : Analyse des expressions faciales (joie, tristesse, colère, etc.)
- **👥 Estimation Démographique** : Âge, genre et origine ethnique
- **📹 Traitement en Temps Réel** : Analyse via webcam ou fichiers vidéo
- **🌐 Interface Web** : Interface utilisateur moderne et intuitive
- **🐳 Déployment Docker** : Containerisation complète
- **📊 API REST** : Intégration facile dans d'autres applications

## 🛠️ Technologies Utilisées

- **Python 3.9+** : Langage principal
- **OpenCV** : Traitement d'images
- **face_recognition** : Reconnaissance faciale
- **DeepFace** : Analyse démographique et émotions
- **Flask** : Serveur web et API
- **Bootstrap 5** : Interface utilisateur
- **Docker** : Containerisation

## 📁 Structure du Projet

```
face-reco/
├── 📄 app.py                    # Application Flask principale
├── 🧠 face_recognition_system.py # Système de reconnaissance faciale
├── 🎬 demo.py                   # Script de démonstration
├── 🐳 Dockerfile               # Image Docker
├── 🔧 docker-compose.yml       # Configuration Docker Compose
├── 📋 requirements.txt         # Dépendances Python
├── 🌐 templates/
│   └── index.html              # Interface web
├── 📁 known_faces/             # Images des personnes connues
├── 📁 uploads/                 # Images uploadées
├── 📁 models/                  # Modèles ML (auto-téléchargés)
├── 📁 logs/                    # Fichiers de logs
├── 🧪 test_face_recognition.py # Tests unitaires
├── ⚙️ .env                     # Variables d'environnement
└── 📚 README.md                # Documentation
```

## 🚀 Installation et Démarrage

### Option 1: Avec Docker (Recommandé)

1. **Cloner le projet** :

   ```bash
   git clone <repository-url>
   cd face-reco
   ```

2. **Démarrer avec Docker** :

   **Sur Windows** :

   ```cmd
   start.bat
   ```

   **Sur Linux/Mac** :

   ```bash
   chmod +x start.sh
   ./start.sh
   ```

   **Manuellement** :

   ```bash
   docker-compose up --build
   ```

3. **Accéder à l'application** :
   Ouvrir [http://localhost:5000](http://localhost:5000) dans votre navigateur

### Option 2: Installation Locale

1. **Prérequis** :

   - Python 3.9+
   - pip
   - cmake (pour dlib)

2. **Installation des dépendances** :

   ```bash
   pip install -r requirements.txt
   ```

3. **Démarrage** :
   ```bash
   python app.py
   ```

## 📋 Utilisation

### Interface Web

1. **Démarrer la caméra** : Cliquez sur "Démarrer la Caméra" pour l'analyse en temps réel
2. **Upload d'images** : Glissez-déposez ou sélectionnez des images à analyser
3. **Ajouter des visages connus** : Utilisez la section "Visages Connus" pour enregistrer de nouvelles personnes
4. **Visualiser les résultats** : Les analyses s'affichent avec toutes les informations détectées

### API REST

#### Analyser une image

```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"image": "data:image/jpeg;base64,..."}'
```

#### Ajouter un visage connu

```bash
curl -X POST http://localhost:5000/api/add-known-face \
  -F "name=Jean Dupont" \
  -F "file=@photo.jpg"
```

#### Lister les visages connus

```bash
curl http://localhost:5000/api/known-faces
```

### Script de Démonstration

```bash
# Analyse via webcam
python demo.py --source 0

# Analyse d'un fichier vidéo
python demo.py --source video.mp4 --output analyzed_video.avi
```

## 🔧 Configuration

Modifiez le fichier `.env` pour personnaliser la configuration :

```env
FLASK_ENV=production
MAX_CONTENT_LENGTH=16777216
DEEPFACE_MODEL=VGG-Face
LOG_LEVEL=INFO
```

## 📊 Fonctionnalités Détaillées

### Reconnaissance Faciale

- Détection automatique des visages dans les images
- Comparaison avec une base de données de visages connus
- Score de confiance pour chaque identification

### Analyse Démographique

- **Âge** : Estimation avec précision de ±5 ans
- **Genre** : Classification homme/femme
- **Origine ethnique** : Estimation basée sur les caractéristiques faciales

### Détection d'Émotions

- Joie, tristesse, colère, surprise, peur, dégoût, neutre
- Scores de confiance pour chaque émotion

### Performance

- Traitement en temps réel (15-30 FPS selon le matériel)
- Optimisations pour réduire la charge CPU
- Support multi-visages simultanés

## 🧪 Tests

```bash
# Exécuter les tests
python -m pytest test_face_recognition.py -v

# Tests avec couverture
pip install pytest-cov
python -m pytest --cov=face_recognition_system test_face_recognition.py
```

## 🐛 Dépannage

### Problèmes Courants

1. **Erreur d'installation de dlib** :

   ```bash
   # Sur Ubuntu/Debian
   sudo apt-get install cmake libopenblas-dev liblapack-dev

   # Sur macOS
   brew install cmake
   ```

2. **Problème de caméra** :

   - Vérifiez les permissions de la caméra dans le navigateur
   - Testez avec `python demo.py --source 0`

3. **Mémoire insuffisante** :
   - Réduisez la résolution des images
   - Traitez moins de frames par seconde

### Logs

Consultez les logs pour diagnostiquer les problèmes :

```bash
# Logs Docker
docker-compose logs -f

# Logs locaux
tail -f logs/app.log
```

## 🔒 Sécurité et Confidentialité

- Les images sont traitées localement (pas d'envoi vers des services externes)
- Chiffrement des données sensibles recommandé pour la production
- Gestion des permissions d'accès aux fichiers
- Limitation de la taille des uploads (16MB par défaut)

## 🚀 Déploiement en Production

1. **Variables d'environnement** :

   ```env
   FLASK_ENV=production
   SECRET_KEY=votre_cle_secrete_forte
   ```

2. **Reverse Proxy** (nginx recommandé) :

   ```nginx
   server {
       listen 80;
       server_name votre-domaine.com;

       location / {
           proxy_pass http://localhost:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

3. **Base de données** :
   Décommentez la section PostgreSQL dans `docker-compose.yml` pour une base de données persistante

## 🤝 Contribution

1. Fork le projet
2. Créez une branche (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commit vos changements (`git commit -am 'Ajout nouvelle fonctionnalité'`)
4. Push vers la branche (`git push origin feature/nouvelle-fonctionnalite`)
5. Créez une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 🙏 Remerciements

- [OpenCV](https://opencv.org/) pour le traitement d'images
- [face_recognition](https://github.com/ageitgey/face_recognition) pour la reconnaissance faciale
- [DeepFace](https://github.com/serengil/deepface) pour l'analyse démographique
- La communauté open source pour les nombreuses bibliothèques utilisées

## 📞 Support

Pour toute question ou problème :

- Ouvrez une issue sur GitHub
- Consultez la documentation des dépendances
- Vérifiez les logs d'erreur

---

**Développé avec ❤️ pour la reconnaissance faciale avancée**
