@echo off
REM

setlocal

REM 
python --version >nul 2>&1
if errorlevel 1 (
  echo Python n'est pas trouve dans le PATH. Installe Python 3.10+ et relance.
  pause
  exit /b 1
)

REM 
if not exist ".venv" (
  echo Creation de l'environnement virtuel...
  python -m venv .venv
  if errorlevel 1 (
    echo Echec creation venv.
    pause
    exit /b 1
  )
)

REM
call .venv\Scripts\activate.bat
if errorlevel 1 (
  echo Echec activation venv.
  pause
  exit /b 1
)

REM 
echo Mise a jour pip et installation des dependances...
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
  echo Echec installation des dependances.
  pause
  exit /b 1
)

REM 
echo Lancement de l'application Flask...
python app.py
if errorlevel 1 (
  echo L'application s'est terminee avec une erreur.
)

endlocal
pause
