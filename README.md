# 📄 PaperlessUploader_by_Walfrosch92

**🇩🇪 Lade Dokumente in deine selbst gehostete [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx)-Instanz hoch – per Rechtsklick (Windows), per Drag & Drop aufs Dock-Symbol (macOS) oder im App-Fenster. Ganz ohne Python oder Terminal.**  
**🇬🇧 Upload documents to your self-hosted [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) – via right-click (Windows), by dropping files onto the Dock icon (macOS) or in the app window. No Python, no terminal required.**

---

☕ **Unterstützung willkommen / Support appreciated**  
**Wenn dir dieses Tool Zeit spart oder du es nützlich findest, freue ich mich über eine kleine Unterstützung.**  
**If this tool saves you time or you find it helpful, I’d appreciate a small contribution on [Buy Me a Coffee](https://buymeacoffee.com/walfrosch92).**

---

## ⬇️ Download

**Immer die neueste Version unter [Releases](https://github.com/Walfrosch92/PaperlessUploader_by_Walfrosch92/releases/latest)**
- 🪟 Windows: `PaperlessUploader-Setup.exe`
- 🍏 macOS: `PaperlessUploader.dmg`

| | Voraussetzungen / Requirements |
|---|---|
| 🪟 Windows | Windows 10 / 11, 64-Bit |
| 🍏 macOS | macOS 11 (Big Sur) oder neuer, Mac mit Apple-Chip (M1 und neuer) / Apple silicon |
| 📄 Paperless | Paperless-ngx mit API-Token / with API token |

Ab Version 1.2.0 sucht die App selbst nach Updates und installiert sie auf Wunsch. / From version 1.2.0 on, the app checks for updates itself and installs them on request.

---

## 🇩🇪 Deutsch

### 🪟 Windows

- 📎 **Rechtsklick** auf eine oder mehrere Dateien → **„Zu Paperless hochladen“**
- 📌 **App-Fenster** (Startmenü, Desktop oder an die **Taskleiste angeheftet**) mit:
  - Upload-Bereich: Dateien hineinziehen oder klicken zum Auswählen
  - Server-Adresse mit Verbindungsstatus (verbunden / Schlüssel ungültig / nicht erreichbar)
  - **Einstellungen ändern** – Sprache, Server-Adresse und API-Schlüssel ansehen und bearbeiten, mit Verbindungstest;
    **App zurücksetzen** löscht nach Rückfrage alle Einstellungen und startet die Einrichtung neu
  - **Nach Updates suchen**, **App deinstallieren**, **Schließen**
- 🧭 Einrichtung beim ersten Start direkt in der App
- 🎨 Gleiches Aussehen wie die Mac-App, hell oder dunkel passend zur Windows-Einstellung
- 🔄 Updates aus der App heraus – still im Hintergrund, danach startet die App neu
- 👤 Installation pro Benutzer, keine Administratorrechte nötig
- 💾 Konfiguration unter `%APPDATA%\PaperlessUploader\config.json`

**Installation:** `PaperlessUploader-Setup.exe` starten. Danach die App öffnen, mit der rechten Maustaste auf ihr Symbol in der Taskleiste klicken → **„An Taskleiste anheften“**.
Eine vorhandene Version 1.0 wird beim Setup entfernt, die Einstellungen werden übernommen.
Da das Setup nicht signiert ist, warnt Windows SmartScreen beim ersten Start: **„Weitere Informationen“** → **„Trotzdem ausführen“**.

**Deinstallation:** in der App über **„App deinstallieren …“** oder unter *Einstellungen → Apps*. Entfernt Programm, Verknüpfungen, Kontextmenü-Eintrag und Einstellungen.

### 🍏 macOS

- 📂 Dateien per **Drag & Drop aufs Dock-Icon** hochladen (das Icon hüpft während des Uploads) – auch mehrere auf einmal
- 🪟 **App-Fenster** (App ohne Datei öffnen) mit:
  - Upload-Bereich: klicken zum Auswählen oder Dateien hineinziehen
  - Server-Adresse mit Verbindungsstatus, Version und Hinweis auf neue Versionen
  - **Einstellungen ändern** – bestehende Werte ansehen und bearbeiten, mit Verbindungstest;
    **App zurücksetzen** löscht nach Rückfrage alle Einstellungen und startet die Einrichtung neu
  - **Nach Updates suchen**, **App deinstallieren**, **Schließen** – alle anderen Aktionen führen zurück ins Fenster
- 🧭 Einrichtungsassistent beim ersten Start (Sprache → Server-URL → API-Key) mit **Verbindungstest**
- 🔄 Updates: Die App lädt die neue Version, ersetzt sich selbst und startet neu
- 💾 Konfiguration unter `~/Library/Application Support/PaperlessUploader/config.json`

**Installation:** DMG öffnen, Ordner `PaperlessUploader` auf `Applications` ziehen, App starten und ins Dock ziehen.
Da die App nicht von Apple notarisiert ist, blockiert macOS den ersten Start. Dann unter
*Systemeinstellungen → Datenschutz & Sicherheit* auf **„Dennoch öffnen“** klicken – oder im Terminal:
`xattr -dr com.apple.quarantine /Applications/PaperlessUploader`

**Deinstallation:** in der App über **„App deinstallieren …“** oder per Doppelklick auf `Uninstall PaperlessUploader.command` (liegt im Ordner neben der App). Entfernt App und Einstellungen.

### 🌐 Gemeinsamkeiten

- 🌐 Deutsch & Englisch
- 🔒 Authentifizierung über API-Token
- ✅ Getestet mit Paperless-ngx v2.17.1+

---

## 🇬🇧 English

### 🪟 Windows

- 📎 **Right-click** one or more files → **"Upload to Paperless"**
- 📌 **App window** (Start menu, desktop or **pinned to the taskbar**) with:
  - Upload area: drop files in or click to choose
  - Server address with connection status (connected / key invalid / not reachable)
  - **Change Settings** – view and edit language, server address and API key, with connection test;
    **Reset App** deletes all settings after confirmation and restarts the setup
  - **Check for Updates**, **Uninstall App**, **Close**
- 🧭 Setup on first launch, right inside the app
- 🎨 Same look as the Mac app, light or dark to match your Windows setting
- 🔄 Updates from within the app – silent, the app restarts afterwards
- 👤 Per-user installation, no administrator rights required
- 💾 Configuration in `%APPDATA%\PaperlessUploader\config.json`

**Installation:** Run `PaperlessUploader-Setup.exe`. Then open the app, right-click its icon in the taskbar → **"Pin to taskbar"**.
An existing version 1.0 is removed during setup; its settings are kept.
The setup is not signed, so Windows SmartScreen warns on first launch: **"More info"** → **"Run anyway"**.

**Uninstall:** in the app via **"Uninstall App …"** or under *Settings → Apps*. Removes program, shortcuts, context menu entry and settings.

### 🍏 macOS

- 📂 Upload files by **dropping them onto the Dock icon** (the icon bounces while uploading) – several at once, too
- 🪟 **App window** (open the app without a file) with:
  - Upload area: click to choose or drop files in
  - Server address with connection status, version and a hint when a new version is available
  - **Change Settings** – view and edit current values, with connection test;
    **Reset App** deletes all settings after confirmation and restarts the setup
  - **Check for Updates**, **Uninstall App**, **Close** – all other actions return to the window
- 🧭 Setup assistant on first launch (language → server URL → API key) with **connection test**
- 🔄 Updates: the app downloads the new version, replaces itself and restarts
- 💾 Configuration in `~/Library/Application Support/PaperlessUploader/config.json`

**Installation:** Open the DMG, drag the `PaperlessUploader` folder onto `Applications`, launch the app and drag it to the Dock.
The app is not notarized by Apple, so macOS blocks the first launch. Click **"Open Anyway"** under
*System Settings → Privacy & Security* – or run in Terminal:
`xattr -dr com.apple.quarantine /Applications/PaperlessUploader`

**Uninstall:** in the app via **"Uninstall App …"** or by double-clicking `Uninstall PaperlessUploader.command` (in the folder next to the app). Removes the app and its settings.

### 🌐 Shared Features

- 🌐 English & German
- 🔒 API token authentication
- ✅ Tested with Paperless-ngx v2.17.1+

---

## 🛠 Bauen / Building

Releases werden von **GitHub Actions** gebaut (`.github/workflows/bauen.yml`) /
Releases are built by **GitHub Actions**:

1. Version in der Datei `VERSION` erhöhen (z. B. `1.2.0` → `1.3.0`) und pushen. /
   Increase the version in `VERSION` and push.
2. *Actions* → **„Bauen und veröffentlichen“** → *Run workflow* (optional „Was ist neu?“ ausfüllen). /
   *Actions* → **"Bauen und veröffentlichen"** → *Run workflow* (optionally fill in "Was ist neu?").
3. Der Workflow baut `PaperlessUploader-Setup.exe` (PyInstaller + Inno Setup) und `PaperlessUploader.dmg` (PyInstaller)
   und veröffentlicht das Release `v<VERSION>` – inklusive aller seit dem letzten Release geschlossenen Issues. /
   The workflow builds both files and publishes release `v<VERSION>`, including all issues closed since the last release.

Pull Requests und Pushes auf andere Zweige werden nur gebaut (Dateien unter *Artifacts*), nicht veröffentlicht. /
Pull requests and pushes to other branches are only built (files under *Artifacts*), not published.

Lokal bauen / Local builds:

| | Voraussetzungen / Requirements | Befehl / Command | Ergebnis / Output |
|---|---|---|---|
| 🪟 Windows | Python 3.10+, [Inno Setup 6.3+](https://jrsoftware.org/isdl.php) | `Windows\build.bat` | `Windows\output\PaperlessUploader-Setup.exe` |
| 🍏 macOS | Python 3.10+ | `MacOS/build.sh` | `MacOS/dist/PaperlessUploader.dmg` |

Aufbau / Structure:
- `Windows/uploader.py` – App-Fenster und Rechtsklick-Upload (Tk) / app window and right-click upload
- `MacOS/uploader.py` – Dock-App mit Hauptfenster (AppKit) / Dock app with main window
- `common/updater.py` – Update-Prüfung über GitHub Releases (gemeinsam) / update check via GitHub Releases (shared)
