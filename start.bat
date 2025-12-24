@echo off
REM Script de demarrage pour Windows

echo [INFO] Demarrage du systeme de reconnaissance faciale...

REM Creer les repertoires necessaires
echo [INFO] Creation des repertoires...
if not exist "known_faces" mkdir known_faces
if not exist "uploads" mkdir uploads
if not exist "static\images" mkdir static\images
if not exist "models" mkdir models
if not exist "logs" mkdir logs

REM Verifier si Docker est installe
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker n'est pas installe. Veuillez installer Docker Desktop pour continuer.
    pause
    exit /b 1
)

REM Verifier si Docker Compose est installe
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose n'est pas installe. Veuillez installer Docker Compose pour continuer.
    pause
    exit /b 1
)

echo [OK] Docker et Docker Compose sont disponibles

REM Construire et demarrer les conteneurs
echo [INFO] Construction de l'image Docker...
docker-compose build

echo [INFO] Demarrage des services...
docker-compose up -d

REM Attendre que le service soit pret
echo [INFO] Attente du demarrage des services...
timeout /t 10 /nobreak >nul

REM Verifier le statut des conteneurs
echo [INFO] Statut des conteneurs:
docker-compose ps

REM Afficher les logs
echo [INFO] Logs du service:
docker-compose logs face-recognition-app

echo.
echo [SUCCESS] Le systeme de reconnaissance faciale est maintenant demarre!
echo [INFO] Accedez a l'application web: http://localhost:5000
echo.
echo Commandes utiles:
echo   - Voir les logs: docker-compose logs -f
echo   - Arreter les services: docker-compose down
echo   - Redemarrer: docker-compose restart
echo.
pause