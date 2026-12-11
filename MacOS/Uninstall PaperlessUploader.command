#!/bin/bash
# Uninstall PaperlessUploader.command
# Doppelklick zum Deinstallieren / Double-click to uninstall

APP_DIR="/Applications/PaperlessUploader"
SUPPORT_DIR="$HOME/Library/Application Support/PaperlessUploader"

# Bestätigung einholen / Ask for confirmation
osascript -e '
    display dialog "PaperlessUploader wirklich deinstallieren?\n\nUninstall PaperlessUploader?" \
    buttons {"Abbrechen / Cancel", "Deinstallieren / Uninstall"} \
    default button 2 \
    with title "PaperlessUploader" \
    with icon caution
' 2>/dev/null || exit 0

# App beenden falls sie läuft / Kill app if running
pgrep -x "PaperlessUploader" >/dev/null 2>&1 && killall "PaperlessUploader" 2>/dev/null
sleep 1

# Konfiguration entfernen / Remove config
[ -d "$SUPPORT_DIR" ] && rm -rf "$SUPPORT_DIR"

# App-Ordner entfernen / Remove app folder
[ -d "$APP_DIR" ] && rm -rf "$APP_DIR"

# Abschlussmeldung / Completion message
osascript -e '
    display dialog "PaperlessUploader wurde vollständig entfernt.\n\nPaperlessUploader has been completely removed." \
    buttons {"OK"} \
    default button 1 \
    with title "Deinstallation abgeschlossen / Uninstall complete"
'
