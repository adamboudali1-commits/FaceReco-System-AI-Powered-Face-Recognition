import cv2
import numpy as np
from face_recognition_system import FaceRecognitionSystem
import argparse
import os

def main():
    parser = argparse.ArgumentParser(description='Démonstration du système de reconnaissance faciale')
    parser.add_argument('--source', type=str, default='0', 
                       help='Source vidéo (0 pour webcam, chemin pour fichier)')
    parser.add_argument('--known-faces', type=str, default='known_faces',
                       help='Répertoire des visages connus')
    parser.add_argument('--output', type=str, default=None,
                       help='Fichier de sortie vidéo (optionnel)')
    
    args = parser.parse_args()
    
    # Initialiser le système
    face_system = FaceRecognitionSystem()
    face_system.load_known_faces(args.known_faces)
    
    print(f"Système initialisé avec {len(face_system.known_names)} visages connus")
    
    # Ouvrir la source vidéo
    if args.source.isdigit():
        cap = cv2.VideoCapture(int(args.source))
    else:
        cap = cv2.VideoCapture(args.source)
    
    if not cap.isOpened():
        print("Erreur: Impossible d'ouvrir la source vidéo")
        return
    
    # Configuration pour l'enregistrement (optionnel)
    writer = None
    if args.output:
        fourcc = cv2.VideoWriter_fourcc(*'MJPG')
        fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = cv2.VideoWriter(args.output, fourcc, fps, (width, height))
    
    print("Appuyez sur 'q' pour quitter, 's' pour sauvegarder une frame")
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Analyser une frame sur 5 pour les performances
        if frame_count % 5 == 0:
            try:
                # Analyser la frame
                results = face_system.process_image(frame)
                
                # Dessiner les résultats
                frame = face_system.draw_results(frame, results)
                
                # Afficher les informations dans la console
                if results['faces_detected'] > 0:
                    print(f"Frame {frame_count}: {results['faces_detected']} visage(s) détecté(s)")
                    for i, face_data in enumerate(results['faces_analyzed']):
                        name = face_data.get('name', 'Inconnu')
                        age = face_data.get('age', 'N/A')
                        gender = face_data.get('gender', 'N/A')
                        emotion = face_data.get('emotion', 'N/A')
                        confidence = face_data.get('confidence', 0)
                        
                        print(f"  Visage {i+1}: {name} ({confidence:.2f}) - "
                              f"Âge: {age}, Genre: {gender}, Émotion: {emotion}")
                
            except Exception as e:
                print(f"Erreur lors de l'analyse de la frame {frame_count}: {str(e)}")
        
        # Afficher la frame
        cv2.imshow('Reconnaissance Faciale', frame)
        
        # Enregistrer si nécessaire
        if writer:
            writer.write(frame)
        
        # Gestion des touches
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            # Sauvegarder la frame actuelle
            filename = f'frame_{frame_count}.jpg'
            cv2.imwrite(filename, frame)
            print(f"Frame sauvegardée: {filename}")
    
    # Nettoyage
    cap.release()
    if writer:
        writer.release()
    cv2.destroyAllWindows()
    
    print(f"Traitement terminé. {frame_count} frames traitées.")

if __name__ == "__main__":
    main()