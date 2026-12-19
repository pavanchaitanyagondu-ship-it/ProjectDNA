@echo off
setlocal EnableExtensions
title ProjectDNA - Run

rem ProjectDNA runner (Windows): backend on 8000, frontend on 5173.
rem Handles paths with spaces: every path below is quoted.

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
set "BACKEND=%ROOT%\backend"
set "FRONTEND=%ROOT%\frontend"
set "VENV_PY=%BACKEND%\.venv\Scripts\python.exe"

echo ============================================
echo  ProjectDNA - Run
echo  Root: "%ROOT%"
echo ============================================
echo.

if not exist "%VENV_PY%" (
    echo [ERROR] Backend virtual environment not found:
    echo         "%VENV_PY%"
    echo         Run setup.bat first.
    pause
    exit /b 1
)
if not exist "%BACKEND%\.env" (
    echo [WARN] backend\.env not found. Defaults + Ollama auto-detection will be used.
    echo        Run setup.bat to create it - see docs\OLLAMA_SETUP.md
    echo.
)

rem --- Check Ollama is reachable (warn only, do not fail) ---
curl -s -m 3 http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo [WARN] Ollama not reachable at http://localhost:11434
    echo        Start the Ollama app or run: ollama serve
    echo        ProjectDNA will start anyway with labelled fallbacks;
    echo        start Ollama, then restart the backend for real AI output.
    echo.
) else (
    echo [OK] Ollama reachable at http://localhost:11434
    echo      Using qwen2.5:3b ^(chat^) + nomic-embed-text:latest ^(embeddings^).
    echo      Active models will be printed by the backend and shown at
    echo      http://localhost:8000/api/health
    echo.
)
if not exist "%FRONTEND%\node_modules" (
    echo [WARN] frontend\node_modules not found. Run setup.bat first if the frontend fails to start.
    echo.
)

rem --- Start backend: uvicorn app.main:app --port 8000, from backend folder ---
echo Starting backend on http://localhost:8000 ...
start "ProjectDNA Backend (port 8000)" /D "%BACKEND%" cmd /k ""%VENV_PY%" -m uvicorn app.main:app --port 8000"

rem Give the backend a moment to come up before starting the frontend.
timeout /t 3 /nobreak >nul

rem --- Start frontend: npm run dev -- --port 5173, from frontend folder ---
echo Starting frontend on http://localhost:5173 ...
start "ProjectDNA Frontend (port 5173)" /D "%FRONTEND%" cmd /k "npm run dev -- --port 5173"

rem Give Vite a moment to start, then open the browser.
timeout /t 5 /nobreak >nul
echo Opening browser: http://localhost:5173
start "" "http://localhost:5173"

echo.
echo ProjectDNA is starting in two new windows:
echo   Backend : http://localhost:8000  (health: http://localhost:8000/api/health)
echo   Frontend: http://localhost:5173
echo.
echo To stop: close the backend and frontend windows (or press Ctrl+C in each).
echo If the page does not load immediately, wait a few seconds and refresh.
pause
endlocal
exit /b 0
