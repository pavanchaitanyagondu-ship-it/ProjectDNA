@echo off
setlocal EnableExtensions
title ProjectDNA - Tests

rem ProjectDNA backend tests (Windows): pytest via the backend venv.
rem Handles paths with spaces: every path below is quoted.
rem Mocked tests need no Ollama/network; live checks are distinguished in
rem docs\TEST_RESULTS.md.

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
set "BACKEND=%ROOT%\backend"
set "VENV_PY=%BACKEND%\.venv\Scripts\python.exe"

echo ============================================
echo  ProjectDNA - Backend Tests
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

pushd "%BACKEND%"
"%VENV_PY%" -m pytest tests -v %*
set "TEST_ERR=%ERRORLEVEL%"
popd

echo.
if "%TEST_ERR%"=="0" (
    echo [OK] All executed tests passed. Record the run in docs\TEST_RESULTS.md
) else (
    echo [FAIL] pytest exited with code %TEST_ERR%. See output above.
    echo        Record failures honestly in docs\TEST_RESULTS.md - do not delete failing rows.
)
pause
endlocal
exit /b %TEST_ERR%
