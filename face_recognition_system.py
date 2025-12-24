import cv2
import numpy as np
import face_recognition
from deepface import DeepFace
import logging
from typing import List, Tuple, Dict, Any
import os

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FaceRecognitionSystem:
    def __init__(self):
        """
        Initialise le système de reconnaissance faciale
        """
        self.known_faces = []
        self.known_names = []
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        # DeepFace peut télécharger des modèles et bloquer; on le désactive par défaut
        # Pour activer explicitement: exporter ENABLE_DEEPFACE=true
        self.use_deepface = os.getenv('ENABLE_DEEPFACE', 'false').lower() in ('1', 'true', 'yes')
        # Tolérance pour les correspondances (plus haut = plus tolérant)
        try:
            self.match_tolerance = float(os.getenv('FACE_MATCH_TOLERANCE', '0.60'))
        except ValueError:
            self.match_tolerance = 0.60
        
    def load_known_faces(self, faces_directory: str):
        """
        Charge les visages connus depuis un répertoire
        
        Args:
            faces_directory (str): Chemin vers le répertoire contenant les images de visages
        """
        try:
            # Réinitialiser les listes pour éviter les doublons lors des rechargements
            self.known_faces = []
            self.known_names = []

            if not os.path.exists(faces_directory):
                os.makedirs(faces_directory)
                logger.info(f"Créé le répertoire: {faces_directory}")
                return
                
            for filename in os.listdir(faces_directory):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    image_path = os.path.join(faces_directory, filename)
                    image = face_recognition.load_image_file(image_path)
                    encodings = face_recognition.face_encodings(image)
                    
                    if encodings:
                        self.known_faces.append(encodings[0])
                        # Utilise le nom du fichier (sans extension) comme nom de la personne
                        name = os.path.splitext(filename)[0]
                        self.known_names.append(name)
                        logger.info(f"Visage chargé: {name}")
                    else:
                        logger.warning(f"Aucun visage détecté dans {filename}")

            logger.info(f"Chargé {len(self.known_names)} visages connus depuis {faces_directory}")
        except Exception as e:
            logger.error(f"Erreur lors du chargement des visages: {str(e)}")
    
    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Détecte les visages dans une image
        
        Args:
            image (np.ndarray): Image d'entrée
            
        Returns:
            List[Tuple[int, int, int, int]]: Liste des coordonnées des visages (x, y, w, h)
        """
        try:
            # Utiliser la détection face_recognition pour rester cohérent avec l'encodage
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_image)
            # Convertir (top, right, bottom, left) en (x, y, w, h)
            faces = []
            for (top, right, bottom, left) in face_locations:
                faces.append((left, top, right - left, bottom - top))
            return faces
        except Exception as e:
            logger.error(f"Erreur lors de la détection des visages: {str(e)}")
            return []
    
    def recognize_faces(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Reconnaît les visages dans une image
        
        Args:
            image (np.ndarray): Image d'entrée
            
        Returns:
            List[Dict]: Liste des informations sur les visages reconnus
        """
        try:
            # Convertir BGR en RGB pour face_recognition
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Trouver les emplacements et encodages des visages
            face_locations = face_recognition.face_locations(rgb_image)
            face_encodings = face_recognition.face_encodings(rgb_image, face_locations)
            
            results = []
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Comparer avec les visages connus
                if not self.known_faces:
                    logger.warning("Aucun visage connu chargé; impossible de comparer.")
                    return []

                matches = face_recognition.compare_faces(self.known_faces, face_encoding, tolerance=self.match_tolerance)
                name = "Inconnu"
                confidence = 0.0
                
                if True in matches:
                    # Calculer les distances
                    face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
                    best_match_index = np.argmin(face_distances)
                    
                    if matches[best_match_index]:
                        name = self.known_names[best_match_index]
                        confidence = 1 - face_distances[best_match_index]
                
                results.append({
                    'name': name,
                    'confidence': confidence,
                    'location': (left, top, right, bottom),
                    'bbox': (left, top, right - left, bottom - top)
                })
                
            return results
            
        except Exception as e:
            logger.error(f"Erreur lors de la reconnaissance: {str(e)}")
            return []
    
    def analyze_demographics(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """
        Analyse les caractéristiques démographiques (âge, genre, race, émotion)
        
        Args:
            image (np.ndarray): Image d'entrée
            
        Returns:
            List[Dict]: Analyses démographiques pour chaque visage
        """
        if not self.use_deepface:
            logger.info("Analyse démographique désactivée (ENABLE_DEEPFACE non défini).")
            return []

        try:
            # Analyser avec DeepFace
            analyses = DeepFace.analyze(
                image, 
                actions=['age', 'gender', 'race', 'emotion'],
                enforce_detection=False
            )
            
            # Si analyses n'est pas une liste, la convertir en liste
            if not isinstance(analyses, list):
                analyses = [analyses]
            
            results = []
            for analysis in analyses:
                result = {
                    'age': analysis.get('age', 'N/A'),
                    'gender': analysis.get('dominant_gender', 'N/A'),
                    'race': analysis.get('dominant_race', 'N/A'),
                    'emotion': analysis.get('dominant_emotion', 'N/A'),
                    'gender_confidence': analysis.get('gender', {}),
                    'race_confidence': analysis.get('race', {}),
                    'emotion_confidence': analysis.get('emotion', {}),
                    'region': analysis.get('region', {})
                }
                results.append(result)
                
            return results
            
        except Exception as e:
            logger.error(f"Erreur lors de l'analyse démographique: {str(e)}")
            return []
    
    def process_image(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Traite une image complète : détection, reconnaissance et analyse démographique
        
        Args:
            image (np.ndarray): Image d'entrée
            
        Returns:
            Dict: Résultats complets de l'analyse
        """
        try:
            # Détecter les visages
            face_locations = self.detect_faces(image)
            
            # Reconnaître les visages
            recognition_results = self.recognize_faces(image)
            
            # Analyser les caractéristiques démographiques
            demographic_results = self.analyze_demographics(image)
            
            # Combiner les résultats
            combined_results = []
            for i, recognition in enumerate(recognition_results):
                result = recognition.copy()
                if i < len(demographic_results):
                    result.update(demographic_results[i])
                combined_results.append(result)
            
            return {
                'faces_detected': len(face_locations),
                'faces_analyzed': combined_results,
                'status': 'success'
            }
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement de l'image: {str(e)}")
            return {
                'faces_detected': 0,
                'faces_analyzed': [],
                'status': 'error',
                'error': str(e)
            }
    
    def draw_results(self, image: np.ndarray, results: Dict[str, Any]) -> np.ndarray:
        """
        Dessine les résultats sur l'image
        
        Args:
            image (np.ndarray): Image d'entrée
            results (Dict): Résultats de l'analyse
            
        Returns:
            np.ndarray: Image avec les annotations
        """
        annotated_image = image.copy()
        
        for face_data in results.get('faces_analyzed', []):
            # Récupérer les coordonnées
            location = face_data.get('location')
            if not location:
                continue
                
            left, top, right, bottom = location
            
            # Dessiner le rectangle autour du visage
            cv2.rectangle(annotated_image, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Préparer le texte d'annotation
            name = face_data.get('name', 'Inconnu')
            age = face_data.get('age', 'N/A')
            gender = face_data.get('gender', 'N/A')
            race = face_data.get('race', 'N/A')
            emotion = face_data.get('emotion', 'N/A')
            confidence = face_data.get('confidence', 0)
            
            # Créer les labels
            labels = [
                f"Nom: {name} ({confidence:.2f})",
                f"Age: {age}",
                f"Genre: {gender}",
                f"Origine: {race}",
                f"Emotion: {emotion}"
            ]
            
            # Dessiner les labels
            y_offset = top - 10
            for label in labels:
                y_offset -= 25
                if y_offset < 25:
                    y_offset = bottom + 25
                    
                cv2.putText(annotated_image, label, (left, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return annotated_image

if __name__ == "__main__":
    # Test du système
    face_system = FaceRecognitionSystem()
    
    # Charger les visages connus
    face_system.load_known_faces("known_faces")
    
    print(f"Système initialisé avec {len(face_system.known_names)} visages connus")