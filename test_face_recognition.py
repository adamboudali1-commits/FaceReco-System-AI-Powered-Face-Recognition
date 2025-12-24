import pytest
import cv2
import numpy as np
from face_recognition_system import FaceRecognitionSystem
import tempfile
import os

class TestFaceRecognitionSystem:
    def setup_method(self):
        """Setup pour chaque test"""
        self.face_system = FaceRecognitionSystem()
        self.temp_dir = tempfile.mkdtemp()
    
    def test_init(self):
        """Test d'initialisation du système"""
        assert self.face_system is not None
        assert len(self.face_system.known_faces) == 0
        assert len(self.face_system.known_names) == 0
    
    def test_detect_faces_empty_image(self):
        """Test de détection sur une image vide"""
        # Créer une image vide
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        faces = self.face_system.detect_faces(image)
        assert isinstance(faces, list)
    
    def test_process_image_empty(self):
        """Test de traitement d'une image vide"""
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        result = self.face_system.process_image(image)
        
        assert 'status' in result
        assert 'faces_detected' in result
        assert 'faces_analyzed' in result
        assert isinstance(result['faces_analyzed'], list)
    
    def test_load_known_faces_empty_directory(self):
        """Test de chargement avec un répertoire vide"""
        self.face_system.load_known_faces(self.temp_dir)
        assert len(self.face_system.known_faces) == 0
        assert len(self.face_system.known_names) == 0
    
    def test_draw_results(self):
        """Test de dessin des résultats"""
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        results = {
            'status': 'success',
            'faces_detected': 0,
            'faces_analyzed': []
        }
        
        annotated_image = self.face_system.draw_results(image, results)
        assert annotated_image is not None
        assert annotated_image.shape == image.shape

if __name__ == "__main__":
    pytest.main([__file__])