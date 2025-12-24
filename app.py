from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import base64
import os
import json
import logging
from datetime import datetime
from face_recognition_system import FaceRecognitionSystem
from werkzeug.utils import secure_filename

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
UPLOAD_FOLDER = 'uploads'
KNOWN_FACES_FOLDER = 'known_faces'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Créer les répertoires nécessaires
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(KNOWN_FACES_FOLDER, exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('logs', exist_ok=True)

# Initialiser le système de reconnaissance faciale
face_system = FaceRecognitionSystem()
# Charger immédiatement les visages connus (utile pour flask run / gunicorn)
face_system.load_known_faces(KNOWN_FACES_FOLDER)
logger.info(f"Visages connus chargés au démarrage: {len(face_system.known_names)}")

def allowed_file(filename):
    """Vérifie si le fichier a une extension autorisée"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def decode_base64_image(base64_string):
    """Décode une image base64"""
    try:
        # Supprimer le préfixe data:image si présent
        if base64_string.startswith('data:image'):
            base64_string = base64_string.split(',')[1]
        
        # Décoder l'image
        image_data = base64.b64decode(base64_string)
        np_array = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)
        return image
    except Exception as e:
        logger.error(f"Erreur lors du décodage base64: {str(e)}")
        return None

def encode_image_to_base64(image):
    """Encode une image en base64"""
    try:
        _, buffer = cv2.imencode('.jpg', image)
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        return f"data:image/jpeg;base64,{image_base64}"
    except Exception as e:
        logger.error(f"Erreur lors de l'encodage base64: {str(e)}")
        return None

@app.route('/')
def index():
    """Page d'accueil"""
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze_face():
    """API pour analyser une image"""
    try:
        data = request.get_json()
        
        if not data or 'image' not in data:
            return jsonify({'error': 'Aucune image fournie'}), 400
        
        # Décoder l'image
        image = decode_base64_image(data['image'])
        if image is None:
            return jsonify({'error': 'Image invalide'}), 400
        
        # Analyser l'image
        results = face_system.process_image(image)
        
        # Dessiner les résultats sur l'image
        annotated_image = face_system.draw_results(image, results)
        
        # Encoder l'image annotée
        annotated_base64 = encode_image_to_base64(annotated_image)
        
        response = {
            'status': results['status'],
            'faces_detected': results['faces_detected'],
            'faces_analyzed': results['faces_analyzed'],
            'annotated_image': annotated_base64,
            'timestamp': datetime.now().isoformat()
        }
        
        if results['status'] == 'error':
            response['error'] = results.get('error', 'Erreur inconnue')
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Erreur dans analyze_face: {str(e)}")
        return jsonify({'error': f'Erreur serveur: {str(e)}'}), 500

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Upload d'un fichier image"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Aucun fichier fourni'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Aucun fichier sélectionné'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
            filename = timestamp + filename
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            # Lire et analyser l'image
            image = cv2.imread(filepath)
            if image is None:
                return jsonify({'error': 'Impossible de lire l\'image'}), 400
            
            results = face_system.process_image(image)
            
            return jsonify({
                'status': 'success',
                'filename': filename,
                'filepath': filepath,
                'results': results
            })
        else:
            return jsonify({'error': 'Type de fichier non autorisé'}), 400
            
    except Exception as e:
        logger.error(f"Erreur dans upload_file: {str(e)}")
        return jsonify({'error': f'Erreur serveur: {str(e)}'}), 500

@app.route('/api/add-known-face', methods=['POST'])
def add_known_face():
    """Ajoute un visage connu au système"""
    try:
        if 'file' not in request.files or 'name' not in request.form:
            return jsonify({'error': 'Fichier et nom requis'}), 400
        
        file = request.files['file']
        name = request.form['name'].strip()
        
        if not name:
            return jsonify({'error': 'Nom requis'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{name}.jpg")
            filepath = os.path.join(KNOWN_FACES_FOLDER, filename)
            file.save(filepath)
            
            # Recharger les visages connus
            face_system.load_known_faces(KNOWN_FACES_FOLDER)
            
            return jsonify({
                'status': 'success',
                'message': f'Visage de {name} ajouté avec succès',
                'known_faces_count': len(face_system.known_names)
            })
        else:
            return jsonify({'error': 'Type de fichier non autorisé'}), 400
            
    except Exception as e:
        logger.error(f"Erreur dans add_known_face: {str(e)}")
        return jsonify({'error': f'Erreur serveur: {str(e)}'}), 500

@app.route('/api/known-faces', methods=['GET'])
def get_known_faces():
    """Retourne la liste des visages connus"""
    try:
        return jsonify({
            'status': 'success',
            'known_faces': face_system.known_names,
            'count': len(face_system.known_names)
        })
    except Exception as e:
        logger.error(f"Erreur dans get_known_faces: {str(e)}")
        return jsonify({'error': f'Erreur serveur: {str(e)}'}), 500

@app.route('/api/reload-faces', methods=['POST'])
def reload_faces():
    """Recharge les visages connus"""
    try:
        face_system.load_known_faces(KNOWN_FACES_FOLDER)
        return jsonify({
            'status': 'success',
            'message': 'Visages rechargés',
            'known_faces_count': len(face_system.known_names)
        })
    except Exception as e:
        logger.error(f"Erreur dans reload_faces: {str(e)}")
        return jsonify({'error': f'Erreur serveur: {str(e)}'}), 500

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Sert les fichiers uploadés"""
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/known_faces/<filename>')
def known_face_file(filename):
    """Sert les fichiers de visages connus"""
    return send_from_directory(KNOWN_FACES_FOLDER, filename)

@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'Fichier trop volumineux (max 16MB)'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint non trouvé'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Erreur interne du serveur'}), 500

if __name__ == '__main__':
    # Charger les visages connus au démarrage
    face_system.load_known_faces(KNOWN_FACES_FOLDER)
    logger.info(f"Application démarrée avec {len(face_system.known_names)} visages connus")
    
    # Démarrer l'application
    app.run(host='0.0.0.0', port=5000, debug=False)