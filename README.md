# 📄 PaperlessUploader_by_Walfrosch92

**🇩🇪 Lade Dokumente direkt per Rechtsklick (Windows) oder per Drag & Drop aufs Dock (macOS) in deine selbst gehostete [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx)-Instanz hoch – ganz ohne Python oder Terminal.**  
**🇬🇧 Upload documents to your self-hosted [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) via right-click (Windows) or by dropping files onto the Dock (macOS) – no Python, no terminal required.**

---

☕ **Unterstützung willkommen / Support appreciated**  
**Wenn dir dieses Tool Zeit spart oder du es nützlich findest, freue ich mich über eine kleine Unterstützung.**  
**If this tool saves you time or you find it helpful, I’d appreciate a small contribution on [Buy Me a Coffee](https://buymeacoffee.com/walfrosch92).**

---

## ⬇️ Download

**Immer die neueste Version unter [Releases](https://github.com/Walfrosch92/PaperlessUploader_by_Walfrosch92/releases/latest)**
- 🪟 Windows: `PaperlessUploader-Setup.exe`
- 🍏 macOS: `PaperlessUploader.dmg`

Ab Version 1.2.0 sucht die App selbst nach Updates und installiert sie auf Wunsch. / From version 1.2.0 on, the app checks for updates itself and installs them on request.

---

## 🇩🇪 Deutsch

### 🪟 Windows

- 📎 **Rechtsklick** auf eine oder mehrere Dateien → **„Zu Paperless hochladen“**
- 📌 **App-Fenster** (Startmenü, Desktop oder an die **Taskleiste angeheftet**) mit:
  - Upload-Bereich: Dateien hineinziehen oder klicken zum Auswählen
  - Anzeige des Servers und der Version
  - **Einstellungen ändern** – Sprache, Server-Adresse und API-Schlüssel ansehen und bearbeiten, mit Verbindungstest
  - **Nach Updates suchen**, **App deinstallieren**, **Schließen**
- 🧭 Einrichtung beim ersten Start direkt in der App
- 🔄 Updates aus der App heraus – still im Hintergrund, danach startet die App neu
- 👤 Installation pro Benutzer, keine Administratorrechte nötig
- 💾 Konfiguration unter `%APPDATA%\PaperlessUploader\config.json`

**Installation:** `PaperlessUploader-Setup.exe` starten. Danach die App öffnen, mit der rechten Maustaste auf ihr Symbol in der Taskleiste klicken → **„An Taskleiste anheften“**.
Eine vorhandene Version 1.0 wird beim Setup entfernt, die Einstellungen werden übernommen.

### 🍏 macOS

- 📂 Dateien per **Drag & Drop aufs Dock-Icon** hochladen (das Icon hüpft während des Uploads)
- 🧭 Einrichtungsassistent beim ersten Start (Sprache → Server-URL → API-Key) mit **Verbindungstest**
- ⚙️ App ohne Datei öffnen → Info-Menü: Server und Version, **Einstellungen ändern** (bestehende Werte ansehen und bearbeiten), **Nach Updates suchen**, **App deinstallieren**
- 🔄 Updates: Die App lädt die neue Version, ersetzt sich selbst und startet neu
- 💾 Konfiguration unter `~/Library/Application Support/PaperlessUploader/config.json`

**Installation:** DMG öffnen, Ordner `PaperlessUploader` auf `Applications` ziehen, App starten und ins Dock ziehen.
Da die App nicht von Apple notarisiert ist, blockiert macOS den ersten Start. Dann unter
*Systemeinstellungen → Datenschutz & Sicherheit* auf **„Dennoch öffnen“** klicken – oder im Terminal:
`xattr -dr com.apple.quarantine /Applications/PaperlessUploader`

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
  - Server and version info
  - **Change Settings** – view and edit language, server address and API key, with connection test
  - **Check for Updates**, **Uninstall App**, **Close**
- 🧭 Setup on first launch, right inside the app
- 🔄 Updates from within the app – silent, the app restarts afterwards
- 👤 Per-user installation, no administrator rights required
- 💾 Configuration in `%APPDATA%\PaperlessUploader\config.json`

**Installation:** Run `PaperlessUploader-Setup.exe`. Then open the app, right-click its icon in the taskbar → **"Pin to taskbar"**.
An existing version 1.0 is removed during setup; its settings are kept.

### 🍏 macOS

- 📂 Upload files by **dropping them onto the Dock icon** (the icon bounces while uploading)
- 🧭 Setup assistant on first launch (language → server URL → API key) with **connection test**
- ⚙️ Open the app without a file → info menu: server and version, **Change Settings** (view and edit current values), **Check for Updates**, **Uninstall App**
- 🔄 Updates: the app downloads the new version, replaces itself and restarts
- 💾 Configuration in `~/Library/Application Support/PaperlessUploader/config.json`

**Installation:** Open the DMG, drag the `PaperlessUploader` folder onto `Applications`, launch the app and drag it to the Dock.
The app is not notarized by Apple, so macOS blocks the first launch. Click **"Open Anyway"** under
*System Settings → Privacy & Security* – or run in Terminal:
`xattr -dr com.apple.quarantine /Applications/PaperlessUploader`

### 🌐 Shared Features

- 🌐 English & German
- 🔒 API token authentication
- ✅ Tested with Paperless-ngx v2.17.1+

---

## 🛠 Bauen / Building

Releases are built by **GitHub Actions** (`.github/workflows/bauen.yml`):

1. Increase the version in the file `VERSION` (e.g. `1.2.0` → `1.3.0`) and push.
2. *Actions* → **"Bauen und veröffentlichen"** → *Run workflow* (optionally enter "Was ist neu?").
3. The workflow builds `PaperlessUploader-Setup.exe` (Windows, PyInstaller + Inno Setup) and `PaperlessUploader.dmg` (macOS, PyInstaller) and publishes release `v<VERSION>` – including all issues closed since the last release.

Pull requests and pushes to other branches are only built (files under *Artifacts*), not published.

Local builds:

| | Requirements | Command | Output |
|---|---|---|---|
| 🪟 Windows | Python 3.10+, [Inno Setup 6.3+](https://jrsoftware.org/isdl.php) | `Windows\build.bat` | `Windows\output\PaperlessUploader-Setup.exe` |
| 🍏 macOS | Python 3.10+ | `MacOS/build.sh` | `MacOS/dist/PaperlessUploader.dmg` |

Structure: `Windows/uploader.py` (Tk window + context menu), `MacOS/uploader.py` (Dock app), `common/updater.py` (update check via GitHub Releases, shared).
