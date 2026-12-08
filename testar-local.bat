@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

set "PY_CMD="
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sys" >nul 2>&1
  if not errorlevel 1 set "PY_CMD=py -3"
)

if not defined PY_CMD (
  where python3 >nul 2>&1
  if not errorlevel 1 set "PY_CMD=python3"
)

if not defined PY_CMD (
  where python >nul 2>&1
  if not errorlevel 1 set "PY_CMD=python"
)

if not defined PY_CMD (
  echo [ERRO] Python 3 nao encontrado no PATH.
  echo Instale Python 3 ou adicione ao PATH para testar o portfolio localmente.
  pause
  exit /b 1
)

echo === Iniciando previa local do portfolio ===
%PY_CMD% -m src.cli serve %*
set "EXIT_CODE=%errorlevel%"
if not "%EXIT_CODE%"=="0" (
  echo.
  echo [ERRO] A previa local falhou com codigo %EXIT_CODE%.
  pause
  exit /b %EXIT_CODE%
)
exit /b 0
