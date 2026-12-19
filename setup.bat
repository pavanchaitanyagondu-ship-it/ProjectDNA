@echo off
setlocal EnableExtensions
title ProjectDNA - Setup

rem ProjectDNA one-time setup (Windows)
rem Student: Gondu Chaitanya Pavan - M.Tech Dissertation, Mid Review 1
rem Handles paths with spaces: every path below is quoted.

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
set "BACKEND=%ROOT%\backend"
set "FRONTEND=%ROOT%\frontend"
set "VENV=%BACKEND%\.venv"
set "VENV_PY=%VENV%\Scripts\python.exe"

echo ============================================
echo  ProjectDNA - Setup
echo  Root: "%ROOT%"
echo ============================================
echo.

rem --- Check Python: need 3.12+ (pinned numpy 2.5 / networkx 3.7 require 3.12; 3.11 and older are too old) ---
echo Checking Python ^(need 3.12 or newer^)...
set "PY_CMD="
set "OLD_PY_CMD="
call :try_python "py -3.12"
call :try_python "py -3.13"
call :try_python "py -3.11"
call :try_python "python"
if defined PY_CMD goto python_ok

echo.
if defined OLD_PY_CMD goto python_too_old
echo [ERROR] Python 3.12 or newer was not found.
goto python_install_help

:python_too_old
echo [ERROR] Your Python is too old for ProjectDNA:
echo.
%OLD_PY_CMD% --version
echo.
echo         ProjectDNA needs Python 3.12 or newer.
echo         Python 3.11 and older cannot install the required packages
echo         ^(numpy 2.5 and networkx 3.7 need Python 3.12+^).
goto python_install_help

:python_install_help
echo.
echo         Fix: install Python 3.12 64-bit from:
echo           https://www.python.org/downloads/
echo         During installation, tick BOTH:
echo           - "Add python.exe to PATH"
echo           - the py launcher option
echo         Older Pythons can stay installed - 3.12 installs alongside them.
echo         Then CLOSE this CMD window, open a NEW one, verify with:
echo           py -3.12 --version
echo         and re-run setup.bat.
echo.
pause
exit /b 1

:python_ok
echo [OK] Python command: %PY_CMD%
%PY_CMD% --version
echo.

rem --- Check Node.js / npm ---
echo Checking Node.js and npm...
node --version >nul 2>&1
if not errorlevel 1 goto node_ok
echo [ERROR] Node.js not found.
echo         Install Node.js LTS from https://nodejs.org/
echo         Then close this CMD window, open a NEW one, and re-run setup.bat.
pause
exit /b 1

:node_ok
rem NOTE: npm is npm.cmd (a batch shim) - it MUST be invoked with CALL,
rem otherwise control never returns to this script and setup exits silently.
call npm --version >nul 2>&1
if not errorlevel 1 goto npm_ok
echo [ERROR] npm not found. Reinstall Node.js LTS from https://nodejs.org/
echo         Then close this CMD window, open a NEW one, and re-run setup.bat.
pause
exit /b 1

:npm_ok
echo [OK] Node.js:
node --version
echo [OK] npm:
call npm --version
echo.

rem --- Create backend virtual environment ---
if not exist "%VENV_PY%" goto create_venv
"%VENV_PY%" -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if not errorlevel 1 goto venv_exists
echo [ERROR] The existing backend\.venv was created with Python older than 3.12:
"%VENV_PY%" --version
echo         Delete or rename the backend\.venv folder, then re-run setup.bat
echo         so it is recreated with Python 3.12.
pause
exit /b 1

:venv_exists
echo [OK] Virtual environment already exists: "%VENV%"
goto venv_done

:create_venv
echo Creating virtual environment: "%VENV%"
%PY_CMD% -m venv "%VENV%"
if not errorlevel 1 goto venv_done
echo [ERROR] Failed to create virtual environment.
pause
exit /b 1

:venv_done

rem --- Install backend dependencies ---
if not exist "%BACKEND%\requirements.txt" (
    echo [ERROR] Missing "%BACKEND%\requirements.txt"
    pause
    exit /b 1
)
echo.
echo Installing backend dependencies...
"%VENV_PY%" -m pip install --upgrade pip
if errorlevel 1 echo [WARN] pip upgrade failed; continuing with existing pip.
"%VENV_PY%" -m pip install -r "%BACKEND%\requirements.txt"
if errorlevel 1 (
    echo [ERROR] Backend dependency installation failed. See messages above.
    echo         If FAISS failed to install, see docs\TROUBLESHOOTING.md - a NumPy fallback exists.
    pause
    exit /b 1
)
echo [OK] Backend dependencies installed.

rem --- Create data directories ---
echo.
echo Creating data directories...
if not exist "%BACKEND%\data" mkdir "%BACKEND%\data"
if not exist "%BACKEND%\data\cache" mkdir "%BACKEND%\data\cache"
if not exist "%BACKEND%\data\faiss" mkdir "%BACKEND%\data\faiss"
echo [OK] Data directories ready: "%BACKEND%\data"

rem --- Copy .env.example to .env if missing (never overwrite) ---
echo.
if exist "%BACKEND%\.env" (
    echo [OK] backend\.env already exists - left unchanged.
) else if exist "%BACKEND%\.env.example" (
    copy /Y "%BACKEND%\.env.example" "%BACKEND%\.env" >nul
    if errorlevel 1 (
        echo [ERROR] Failed to copy .env.example to .env
        pause
        exit /b 1
    )
    echo [OK] Created backend\.env from .env.example
    echo      Edit backend\.env to set your Ollama model names ^(ollama list^).
    echo      No API key needed. See docs\OLLAMA_SETUP.md - never commit .env.
) else (
    echo [WARN] backend\.env.example not found.
    echo        Create backend\.env manually - see docs\OLLAMA_SETUP.md
)

rem --- Install frontend dependencies ---
echo.
if not exist "%FRONTEND%\package.json" (
    echo [ERROR] Missing "%FRONTEND%\package.json"
    pause
    exit /b 1
)
echo Installing frontend dependencies...
pushd "%FRONTEND%"
if exist "package-lock.json" (
    echo Running: npm ci
    call npm ci
) else (
    echo No package-lock.json found. Running: npm install
    call npm install
)
set "NPM_ERR=%ERRORLEVEL%"
popd
if not "%NPM_ERR%"=="0" (
    echo [ERROR] Frontend dependency installation failed. See messages above.
    pause
    exit /b 1
)
echo [OK] Frontend dependencies installed.

echo.
rem --- Check Ollama (warn only; models are local, no API key) ---
echo.
ollama --version >nul 2>&1
if errorlevel 1 (
    echo [WARN] Ollama not found on PATH. Install it from https://ollama.com/download
    echo        ProjectDNA still runs with labelled fallbacks, but real AI
    echo        output needs Ollama + a chat and an embedding model.
) else (
    echo [OK] Ollama found. Installed models:
    ollama list
    echo      ProjectDNA uses qwen2.5:3b ^(chat^) + nomic-embed-text:latest
    echo      ^(embeddings^) - already installed on this laptop, no pull needed.
    echo      Only if one is missing from the list above, pull it with:
    echo        ollama pull qwen2.5:3b
    echo        ollama pull nomic-embed-text
)

echo ============================================
echo  Setup complete.
echo.
echo  Next steps:
echo    1. Make sure Ollama is running ^(ollama list should work^)
echo    2. Models are preset in backend\.env: qwen2.5:3b +
echo       nomic-embed-text:latest ^(already installed; no pull needed^)
echo    3. Run run.bat - browser opens http://localhost:5173
echo ============================================
pause
endlocal
exit /b 0

rem --- Subroutine: try_python "command" ---
rem Sets PY_CMD if the command exists and is Python 3.12+.
rem Remembers OLD_PY_CMD if it exists but is older than 3.12.
:try_python
if defined PY_CMD goto :eof
%~1 --version >nul 2>&1
if errorlevel 1 goto :eof
%~1 -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" >nul 2>&1
if errorlevel 1 goto try_python_old
set "PY_CMD=%~1"
goto :eof
:try_python_old
if not defined OLD_PY_CMD set "OLD_PY_CMD=%~1"
goto :eof
