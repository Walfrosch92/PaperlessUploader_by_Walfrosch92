#!/bin/bash
# build.sh – Erstellt PaperlessUploader.app und PaperlessUploader.dmg (lokal oder in GitHub Actions)
# Voraussetzung: Python 3.10+ (z. B. via Homebrew: brew install python)
# Ergebnis: MacOS/dist/PaperlessUploader.dmg

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_NAME="PaperlessUploader"
DIST_DIR="$SCRIPT_DIR/dist"
BUILD_DIR="$SCRIPT_DIR/build"
DMG_STAGING="$SCRIPT_DIR/dmg_staging"
DMG_OUT="$DIST_DIR/${APP_NAME}.dmg"
VERSION="$(tr -d ' \r\n' < "$SCRIPT_DIR/../VERSION")"
PYTHON="${PYTHON:-python3}"
UNINSTALLER="$SCRIPT_DIR/Uninstall PaperlessUploader.command"

echo "==> Virtuelle Umgebung vorbereiten..."
echo "==> Version $VERSION"
"$PYTHON" -m venv "$SCRIPT_DIR/.venv"
source "$SCRIPT_DIR/.venv/bin/activate"

echo "==> Abhängigkeiten installieren..."
pip install --quiet --upgrade pip
pip install --quiet -r "$SCRIPT_DIR/requirements.txt" "pyinstaller>=6,<7"

echo "==> Version ins Programm schreiben (bauinfo.py, nicht im Repo)..."
echo "VERSION = \"$VERSION\"" > "$SCRIPT_DIR/bauinfo.py"
trap 'rm -f "$SCRIPT_DIR/bauinfo.py"' EXIT

echo "==> App bauen mit PyInstaller..."
rm -rf "$DIST_DIR" "$BUILD_DIR"
cd "$SCRIPT_DIR"
pyinstaller \
    --noconfirm \
    --distpath "$DIST_DIR" \
    --workpath "$BUILD_DIR" \
    --clean \
    uploader.spec

APP_BUNDLE="$DIST_DIR/$APP_NAME.app"

if [ ! -d "$APP_BUNDLE" ]; then
    echo "FEHLER: App-Bundle wurde nicht erstellt."
    exit 1
fi

echo "==> DMG-Struktur aufbauen..."
# Struktur im DMG:
#   PaperlessUploader/
#     ├── PaperlessUploader.app
#     └── Uninstall PaperlessUploader.command
#   Applications -> /Applications  (Symlink zum einfachen Installieren)

rm -rf "$DMG_STAGING"
mkdir -p "$DMG_STAGING/$APP_NAME"
cp -r "$APP_BUNDLE" "$DMG_STAGING/$APP_NAME/"
cp "$UNINSTALLER" "$DMG_STAGING/$APP_NAME/"
chmod +x "$DMG_STAGING/$APP_NAME/Uninstall PaperlessUploader.command"
ln -s /Applications "$DMG_STAGING/Applications"

echo "==> DMG erstellen..."
rm -f "$DMG_OUT"
hdiutil create \
    -volname "$APP_NAME" \
    -srcfolder "$DMG_STAGING" \
    -ov \
    -format UDZO \
    "$DMG_OUT"

rm -rf "$DMG_STAGING"

echo ""
echo "==> Fertig!"
echo "    DMG: $DMG_OUT"
echo ""
echo "Installation:"
echo "  1. DMG öffnen"
echo "  2. Ordner '$APP_NAME' auf 'Applications' ziehen"
echo "  3. App aus /Applications/$APP_NAME/ starten"
