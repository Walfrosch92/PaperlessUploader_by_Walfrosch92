@echo off
rem =====================================================================
rem Paperless Uploader - Windows bauen (lokal oder in GitHub Actions)
rem Ergebnis: Windows\output\PaperlessUploader-Setup.exe
rem Voraussetzungen: Python 3.10+ und Inno Setup 6.3+ (https://jrsoftware.org/isdl.php)
rem =====================================================================
setlocal
cd /d "%~dp0"

set /p VERSION=<..\VERSION
set VERSION=%VERSION: =%
echo ==^> Version %VERSION%

echo ==^> Virtuelle Umgebung und Abhaengigkeiten
if not exist .venv\Scripts\python.exe python -m venv .venv || goto :fehler
.venv\Scripts\python -m pip install --quiet --disable-pip-version-check --upgrade pip
.venv\Scripts\python -m pip install --quiet --disable-pip-version-check -r requirements.txt "pyinstaller>=6,<7" || goto :fehler

echo ==^> Version ins Programm schreiben (bauinfo.py, nicht im Repo)
> bauinfo.py echo VERSION = "%VERSION%"

echo ==^> Programm bauen (PyInstaller)
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed ^
  --name PaperlessUploader ^
  --icon paperless.ico ^
  --add-data "paperless.ico;." ^
  --add-data "icons;icons" ^
  --paths ..\common ^
  --collect-all tkinterdnd2 ^
  --distpath dist --workpath build ^
  uploader.py || goto :fehler
del bauinfo.py

echo ==^> Setup bauen (Inno Setup)
set ISCC=
for %%P in ("%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%ProgramFiles%\Inno Setup 6\ISCC.exe" "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe") do (
  if exist %%P set ISCC=%%P
)
if not defined ISCC (
  where choco >nul 2>nul && choco install innosetup -y --no-progress >nul
  if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
)
if not defined ISCC (
  echo FEHLER: Inno Setup 6 nicht gefunden. Bitte installieren: https://jrsoftware.org/isdl.php
  goto :fehler
)
%ISCC% /Q /DAppVersion=%VERSION% setup.iss || goto :fehler

echo.
echo ==^> Fertig: %~dp0output\PaperlessUploader-Setup.exe
exit /b 0

:fehler
if exist bauinfo.py del bauinfo.py
echo.
echo ==^> Bauen fehlgeschlagen.
exit /b 1
