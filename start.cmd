@echo off
cd /d "%~dp0backend"
set "PERFUME_DB_PATH=%CD%\data\perfumes.sqlite"
if not exist "%PERFUME_DB_PATH%" exit /b 1
echo http://127.0.0.1:8000
".venv\Scripts\python.exe" -B -m uvicorn app.main:app --host 127.0.0.1 --port 8000
if errorlevel 1 pause
