#!/usr/bin/env python3
import sys
import os
import json
import shlex
import shutil
import requests
import subprocess

import updater

try:
    import bauinfo  # wird beim Bauen aus der Datei VERSION erzeugt
    VERSION = str(getattr(bauinfo, "VERSION", "") or "")
except Exception:
    VERSION = ""

DMG_ASSET = "PaperlessUploader.dmg"

# Konfiguration in Application Support speichern (schreibbar, auch wenn App in /Applications ist)
CONFIG_DIR = os.path.join(os.path.expanduser("~"), "Library", "Application Support", "PaperlessUploader")
os.makedirs(CONFIG_DIR, exist_ok=True)
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")

# Sprachdefinitionen
LANG = {
    "de": {
        "title": "Paperless Uploader by Walfrosch92",
        # Einrichtung
        "welcome": (
            "Willkommen bei PaperlessUploader!\n\n"
            "Diese App lädt Dateien direkt in dein Paperless-Archiv hoch.\n\n"
            "Für die Einrichtung brauchst du:\n"
            "1. Die Adresse deines Paperless-Servers\n"
            "   (z. B. https://paperless.zuhause.de)\n\n"
            "2. Deinen API-Schlüssel\n"
            "   (in Paperless unter Einstellungen → API-Token)"
        ),
        "welcome_start": "Einrichten",
        "welcome_cancel": "Abbrechen",
        "server_prompt": (
            "Schritt 1 von 2 – Server-Adresse\n\n"
            "Gib die Adresse deines Paperless-Servers ein.\n\n"
            "Beispiele:\n"
            "  https://paperless.zuhause.de\n"
            "  http://192.168.1.100:8000"
        ),
        "server_empty": "Bitte eine Server-Adresse eingeben.",
        "apikey_prompt": (
            "Schritt 2 von 2 – API-Schlüssel\n\n"
            "Den Schlüssel findest du in Paperless unter:\n"
            "Einstellungen → API-Token\n\n"
            "Nur den Schlüssel eingeben – NICHT das Wort »Token«."
        ),
        "apikey_empty": "Der API-Schlüssel darf nicht leer sein.",
        # Verbindungstest
        "test_title": "Verbindungstest",
        "test_ok": (
            "Verbindung erfolgreich!\n\n"
            "Server ist erreichbar und API-Schlüssel ist gültig.\n\n"
            "Einrichtung abgeschlossen!\n\n"
            "Tipp: Ziehe diese App in dein Dock. Dann kannst du\n"
            "Dateien einfach auf das Symbol ziehen, um sie hochzuladen."
        ),
        "test_auth_fail": (
            "API-Schlüssel ungültig\n\n"
            "Der Server ist erreichbar, aber der API-Schlüssel\n"
            "wurde abgelehnt (Fehler 401/403).\n\n"
            "Bitte prüfe den Schlüssel in den Paperless-Einstellungen\n"
            "unter Konto → API-Token."
        ),
        "test_connect_fail": (
            "Server nicht erreichbar\n\n"
            "Bitte prüfe die Server-Adresse und deine\n"
            "Netzwerkverbindung.\n\n"
            "Details: {error}"
        ),
        "test_other_fail": (
            "Verbindungsfehler\n\n"
            "Der Server hat HTTP-Fehler {code} gemeldet.\n"
            "Bitte prüfe Server-URL und API-Schlüssel."
        ),
        "test_retry_key": "API-Schlüssel ändern",
        "test_retry_server": "Server-Adresse ändern",
        "test_save_anyway": "Trotzdem speichern",
        "setup_done": (
            "Einrichtung abgeschlossen!\n\n"
            "Tipp: Ziehe diese App in dein Dock. Dann kannst du\n"
            "Dateien einfach auf das Symbol ziehen, um sie hochzuladen."
        ),
        # Info-Menü
        "info_text": (
            "\n\n"
            "Server: {server}\n"
            "Version: {version}\n\n"
            "Ziehe Dateien auf das App-Symbol im Dock,\n"
            "um sie in dein Paperless-Archiv hochzuladen."
        ),
        "close": "Schließen",
        # Updates
        "updates_btn": "Nach Updates suchen",
        "update_title": "Update verfügbar",
        "update_available": (
            "Version {new} ist verfügbar (installiert: {current}).\n\n"
            "Die App lädt das Update, ersetzt sich selbst und startet neu.\n\n{notes}"
        ),
        "update_now": "Jetzt aktualisieren",
        "update_later": "Später",
        "update_none": "Du verwendest die neueste Version ({current}).",
        "update_error": "Die Update-Prüfung hat nicht geklappt.\n\n{error}",
        "update_dev": "In der Entwicklungsversion gibt es keine Updates.",
        "update_failed": "Das Update hat nicht geklappt:\n\n{error}",
        "update_manual": (
            "Die neue Version wurde geladen und geöffnet.\n\n"
            "Bitte ziehe den Ordner »PaperlessUploader« erneut auf »Programme«."
        ),
        "reconfigure": "Einstellungen ändern",
        "uninstall_btn": "App deinstallieren",
        # Einstellungen ansehen/ändern
        "settings_title": "Einstellungen",
        "settings_info": "Hier siehst du die gespeicherte Verbindung und kannst sie ändern. Vor dem Speichern wird die Verbindung getestet.",
        "label_lang": "Sprache:",
        "label_server": "Server-Adresse:",
        "label_key": "API-Schlüssel:",
        "save": "Speichern",
        "cancel": "Abbrechen",
        "edit_again": "Zurück zu den Einstellungen",
        "settings_saved": "Einstellungen gespeichert.",
        "reset_btn": "App zurücksetzen …",
        "reset_title": "App wirklich zurücksetzen?",
        "reset_confirm": (
            "Alle Einstellungen (Server-Adresse, API-Schlüssel, Sprache)\n"
            "werden gelöscht und die Einrichtung startet neu."
        ),
        "reset_yes": "Zurücksetzen",
        # Deinstallation
        "uninstall_title": "App wirklich deinstallieren?",
        "uninstall_confirm": (
            "PaperlessUploader und alle gespeicherten Einstellungen\n"
            "werden dauerhaft gelöscht.\n\n"
            "Dieser Vorgang kann nicht rückgängig gemacht werden."
        ),
        "uninstall_yes": "Deinstallieren",
        "uninstall_no": "Abbrechen",
        "uninstall_done": "PaperlessUploader wurde vollständig deinstalliert.",
        # Upload
        "success": "Erfolgreich hochgeladen!\n\nDokument-ID: {id}",
        "success_noid": "Erfolgreich hochgeladen!",
        "error_http": (
            "Upload fehlgeschlagen (Fehler {code})\n\n"
            "Mögliche Ursachen:\n"
            "  • API-Schlüssel falsch oder abgelaufen\n"
            "  • Datei wird von Paperless nicht akzeptiert\n\n"
            "Serverantwort:\n{text}"
        ),
        "error_connect": (
            "Verbindung fehlgeschlagen\n\n"
            "Der Server ist nicht erreichbar.\n\n"
            "Bitte prüfen:\n"
            "  • Bist du im richtigen Netzwerk?\n"
            "  • Ist die Server-Adresse korrekt?\n\n"
            "Technische Details:\n{error}"
        ),
        "nofile": (
            "Keine Datei übergeben.\n\n"
            "Bitte eine Datei auf das App-Symbol\n"
            "im Dock ziehen."
        ),
    },
    "en": {
        "title": "Paperless Uploader by Walfrosch92",
        # Setup
        "welcome": (
            "Welcome to PaperlessUploader!\n\n"
            "This app uploads files directly to your Paperless archive.\n\n"
            "For setup you will need:\n"
            "1. Your Paperless server address\n"
            "   (e.g. https://paperless.home.net)\n\n"
            "2. Your API key\n"
            "   (in Paperless under Settings → API Token)"
        ),
        "welcome_start": "Set Up",
        "welcome_cancel": "Cancel",
        "server_prompt": (
            "Step 1 of 2 – Server Address\n\n"
            "Enter your Paperless server address.\n\n"
            "Examples:\n"
            "  https://paperless.home.net\n"
            "  http://192.168.1.100:8000"
        ),
        "server_empty": "Please enter a server address.",
        "apikey_prompt": (
            "Step 2 of 2 – API Key\n\n"
            "Find your key in Paperless under:\n"
            "Settings → API Token\n\n"
            "Enter the key only – NOT the word \"Token\"."
        ),
        "apikey_empty": "The API key must not be empty.",
        # Connection test
        "test_title": "Connection Test",
        "test_ok": (
            "Connection successful!\n\n"
            "Server is reachable and API key is valid.\n\n"
            "Setup complete!\n\n"
            "Tip: Drag this app to your Dock. Then drop files\n"
            "onto the icon to upload them to your archive."
        ),
        "test_auth_fail": (
            "API key rejected\n\n"
            "The server is reachable, but the API key was\n"
            "rejected (error 401/403).\n\n"
            "Please check the key in Paperless under\n"
            "Account → API Token."
        ),
        "test_connect_fail": (
            "Server not reachable\n\n"
            "Please check the server address and your\n"
            "network connection.\n\n"
            "Details: {error}"
        ),
        "test_other_fail": (
            "Connection error\n\n"
            "The server returned HTTP error {code}.\n"
            "Please check server URL and API key."
        ),
        "test_retry_key": "Change API Key",
        "test_retry_server": "Change Server Address",
        "test_save_anyway": "Save Anyway",
        "setup_done": (
            "Setup complete!\n\n"
            "Tip: Drag this app to your Dock. Then drop files\n"
            "onto the icon to upload them to your Paperless archive."
        ),
        # Info menu
        "info_text": (
            "\n\n"
            "Server: {server}\n"
            "Version: {version}\n\n"
            "Drop files onto the app icon in your Dock\n"
            "to upload them to your Paperless archive."
        ),
        "close": "Close",
        # Updates
        "updates_btn": "Check for Updates",
        "update_title": "Update available",
        "update_available": (
            "Version {new} is available (installed: {current}).\n\n"
            "The app downloads the update, replaces itself and restarts.\n\n{notes}"
        ),
        "update_now": "Update now",
        "update_later": "Later",
        "update_none": "You are using the latest version ({current}).",
        "update_error": "The update check failed.\n\n{error}",
        "update_dev": "There are no updates for the development version.",
        "update_failed": "The update failed:\n\n{error}",
        "update_manual": (
            "The new version was downloaded and opened.\n\n"
            "Please drag the »PaperlessUploader« folder onto »Applications« again."
        ),
        "reconfigure": "Change Settings",
        "uninstall_btn": "Uninstall App",
        # View/change settings
        "settings_title": "Settings",
        "settings_info": "This is your saved connection. You can change it here. The connection is tested before saving.",
        "label_lang": "Language:",
        "label_server": "Server address:",
        "label_key": "API key:",
        "save": "Save",
        "cancel": "Cancel",
        "edit_again": "Back to Settings",
        "settings_saved": "Settings saved.",
        "reset_btn": "Reset App …",
        "reset_title": "Really reset the app?",
        "reset_confirm": (
            "All settings (server address, API key, language)\n"
            "will be deleted and the setup starts again."
        ),
        "reset_yes": "Reset",
        # Uninstall
        "uninstall_title": "Really uninstall?",
        "uninstall_confirm": (
            "PaperlessUploader and all saved settings\n"
            "will be permanently deleted.\n\n"
            "This action cannot be undone."
        ),
        "uninstall_yes": "Uninstall",
        "uninstall_no": "Cancel",
        "uninstall_done": "PaperlessUploader has been completely uninstalled.",
        # Upload
        "success": "Upload successful!\n\nDocument ID: {id}",
        "success_noid": "Upload successful!",
        "error_http": (
            "Upload failed (Error {code})\n\n"
            "Possible causes:\n"
            "  • API key incorrect or expired\n"
            "  • File not accepted by Paperless\n\n"
            "Server response:\n{text}"
        ),
        "error_connect": (
            "Connection failed\n\n"
            "The server is not reachable.\n\n"
            "Please check:\n"
            "  • Are you on the correct network?\n"
            "  • Is the server address correct?\n\n"
            "Technical details:\n{error}"
        ),
        "nofile": (
            "No file provided.\n\n"
            "Please drop a file onto the app icon\n"
            "in your Dock."
        ),
    }
}


# ── AppleScript-Hilfsfunktionen ──────────────────────────────────────────────

def _esc(text):
    """Text für AppleScript-Strings escapen."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def show_dialog(text, title, buttons, default=0):
    """Dialog mit 1–3 Buttons. Gibt den Text des geklickten Buttons zurück, None bei Abbruch."""
    btns = ", ".join(f'"{_esc(b)}"' for b in buttons)
    default_btn = _esc(buttons[default])
    script = (
        f'set dlg to display dialog "{_esc(text)}" with title "{_esc(title)}" '
        f'buttons {{{btns}}} default button "{default_btn}"\n'
        f'return button returned of dlg'
    )
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def show_critical_alert(title, message, confirm_btn, cancel_btn):
    """Warndialog mit rotem Ausrufezeichen-Icon für destruktive Aktionen.
    Gibt True zurück wenn bestätigt, sonst False."""
    script = (
        f'set dlg to display alert "{_esc(title)}" '
        f'message "{_esc(message)}" '
        f'as critical '
        f'buttons {{"{_esc(cancel_btn)}", "{_esc(confirm_btn)}"}} '
        f'default button 1 cancel button 1\n'
        f'return button returned of dlg'
    )
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode != 0:
        return False
    return result.stdout.strip() == confirm_btn


def show_info_dialog(text, title, close_btn, settings_btn, uninstall_btn, updates_btn=None):
    """Info-Menü mit nativem AppKit-Dialog: roter 'Deinstallieren'-Button (macOS 12+).
    Fällt auf AppleScript zurück falls AppKit nicht verfügbar."""
    try:
        from AppKit import NSAlert, NSApplication

        NSApplication.sharedApplication()
        alert = NSAlert.alloc().init()
        alert.setMessageText_(title)
        alert.setInformativeText_(text)

        # Buttons werden von rechts nach links hinzugefügt (erster = ganz rechts)
        btn_u = alert.addButtonWithTitle_(uninstall_btn)  # rechts  → 1000
        btn_s = alert.addButtonWithTitle_(settings_btn)   # mitte   → 1001
        if updates_btn:
            alert.addButtonWithTitle_(updates_btn)        # → 1002
        alert.addButtonWithTitle_(close_btn)              # links   → 1002 bzw. 1003

        # Roter Button (macOS 12+)
        try:
            btn_u.setHasDestructiveAction_(True)
        except AttributeError:
            pass

        # Einstellungen ändern nicht als Default hervorheben
        btn_s.setKeyEquivalent_("")

        response = alert.runModal()
        if response == 1000:
            return uninstall_btn
        elif response == 1001:
            return settings_btn
        elif updates_btn and response == 1002:
            return updates_btn
        else:
            return close_btn

    except Exception:
        # Fallback: AppleScript ohne roten Button
        return show_dialog(text, title, [close_btn, settings_btn, uninstall_btn], default=0)


def _ensure_edit_menu(app):
    """Ohne Bearbeiten-Menü funktionieren ⌘C/⌘V/⌘A in Textfeldern nicht – also eins anlegen."""
    from AppKit import NSMenu, NSMenuItem
    if app.mainMenu() is not None and app.mainMenu().itemWithTitle_("Edit") is not None:
        return
    main = app.mainMenu() or NSMenu.alloc().init()
    for title in ("PaperlessUploader", "Edit"):
        item = NSMenuItem.alloc().init()
        main.addItem_(item)
        sub = NSMenu.alloc().initWithTitle_(title)
        item.setSubmenu_(sub)
        if title == "Edit":
            for name, action, key in (("Undo", "undo:", "z"), ("Cut", "cut:", "x"), ("Copy", "copy:", "c"),
                                      ("Paste", "paste:", "v"), ("Select All", "selectAll:", "a")):
                sub.addItemWithTitle_action_keyEquivalent_(name, action, key)
    app.setMainMenu_(main)


def edit_settings_dialog(t, values):
    """Einstellungsfenster mit den aktuellen Werten (Sprache, Server, API-Schlüssel).
    Gibt die geänderten Werte als dict zurück, None bei Abbrechen, "reset" für „App zurücksetzen“.
    Wirft ImportError, falls AppKit fehlt (dann Assistent als Ersatz)."""
    from AppKit import NSAlert, NSApplication, NSView, NSTextField, NSPopUpButton, NSMakeRect

    app = NSApplication.sharedApplication()
    _ensure_edit_menu(app)
    app.activateIgnoringOtherApps_(True)

    width, row, label_w = 380, 30, 120
    view = NSView.alloc().initWithFrame_(NSMakeRect(0, 0, width, row * 3))

    def label(text, y):
        lbl = NSTextField.labelWithString_(text)
        lbl.setFrame_(NSMakeRect(0, y + 3, label_w - 8, 20))
        view.addSubview_(lbl)

    label(t["label_lang"], row * 2)
    popup = NSPopUpButton.alloc().initWithFrame_pullsDown_(NSMakeRect(label_w - 3, row * 2, 140, 26), False)
    popup.addItemsWithTitles_(["Deutsch", "English"])
    popup.selectItemAtIndex_(0 if values.get("language") == "de" else 1)
    view.addSubview_(popup)

    label(t["label_server"], row)
    server = NSTextField.alloc().initWithFrame_(NSMakeRect(label_w, row, width - label_w, 24))
    server.setStringValue_(values.get("server", ""))
    server.setPlaceholderString_("https://paperless.example.com")
    view.addSubview_(server)

    label(t["label_key"], 0)
    key = NSTextField.alloc().initWithFrame_(NSMakeRect(label_w, 0, width - label_w, 24))
    key.setStringValue_(values.get("api_key", ""))
    view.addSubview_(key)

    alert = NSAlert.alloc().init()
    alert.setMessageText_(t["settings_title"])
    alert.setInformativeText_(t["settings_info"])
    alert.setAccessoryView_(view)
    alert.addButtonWithTitle_(t["save"])     # → 1000
    alert.addButtonWithTitle_(t["cancel"])   # → 1001
    btn_reset = alert.addButtonWithTitle_(t["reset_btn"])  # → 1002
    try:
        btn_reset.setHasDestructiveAction_(True)
    except AttributeError:
        pass
    btn_reset.setKeyEquivalent_("")
    alert.window().setInitialFirstResponder_(server)

    response = alert.runModal()
    if response == 1002:
        return "reset"
    if response != 1000:
        return None
    return {
        "language": "de" if popup.indexOfSelectedItem() == 0 else "en",
        "server": str(server.stringValue()).strip(),
        "api_key": str(key.stringValue()).strip(),
    }


def edit_settings(config):
    """„Einstellungen ändern“: bestehende Werte anzeigen und ändern – nicht den Einrichtungsassistenten neu starten."""
    values = dict(config)
    while True:
        t = LANG.get(values.get("language", "en"), LANG["en"])
        try:
            new = edit_settings_dialog(t, values)
        except ImportError:
            # Ohne AppKit (sollte im gebauten Programm nicht vorkommen): Assistent als Ersatz
            return create_config_interactively()
        if new is None:
            return config
        if new == "reset":
            if show_critical_alert(t["reset_title"], t["reset_confirm"], t["reset_yes"], t["cancel"]):
                if os.path.exists(CONFIG_PATH):
                    os.remove(CONFIG_PATH)
                return create_config_interactively()
            continue
        new["server"] = new["server"].rstrip("/")
        if new["api_key"].lower().startswith("token "):
            new["api_key"] = new["api_key"][6:].strip()
        values = new
        t = LANG.get(new["language"], LANG["en"])

        if not new["server"]:
            show_dialog(t["server_empty"], t["title"], ["OK"])
            continue
        if not new["api_key"]:
            show_dialog(t["apikey_empty"], t["title"], ["OK"])
            continue

        status, error = test_connection(new["server"], new["api_key"])
        if status != "ok":
            text = {
                "auth_error": t["test_auth_fail"],
                "connect_error": t["test_connect_fail"].format(error=error),
            }.get(status, t["test_other_fail"].format(code=error))
            choice = show_dialog(text, t["test_title"], [t["test_save_anyway"], t["edit_again"]], default=1)
            if choice != t["test_save_anyway"]:
                continue

        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(new, f, indent=4)
        show_dialog(t["settings_saved"], t["title"], ["OK"])
        return new


def prompt_input(prompt, default="", title="Paperless Upload"):
    """Texteingabe-Dialog. Gibt eingegebenen Text zurück, None bei Abbruch."""
    script = (
        f'set dlg to display dialog "{_esc(prompt)}" default answer "{_esc(default)}" '
        f'with title "{_esc(title)}"\n'
        f'return text returned of dlg'
    )
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def prompt_language():
    """Sprachauswahl. Gibt 'de' oder 'en' zurück."""
    script = (
        'set dlg to display dialog "Sprache wählen / Select language:" '
        'buttons {"Deutsch", "English"} default button 2 with title "PaperlessUploader"\n'
        'if button returned of dlg is "Deutsch" then\n'
        '    return "de"\n'
        'else\n'
        '    return "en"\n'
        'end if'
    )
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(0)
    return result.stdout.strip()


# ── Verbindungstest ──────────────────────────────────────────────────────────

def test_connection(server, api_key):
    """Verbindung zum Paperless-Server testen.
    Gibt ('ok', None), ('auth_error', None), ('connect_error', str) oder ('http_error', code) zurück."""
    key = api_key if api_key.startswith("Token ") else "Token " + api_key
    url = server.rstrip("/") + "/api/documents/?page_size=1"
    try:
        response = requests.get(url, headers={"Authorization": key}, timeout=8)
        if response.status_code == 200:
            return "ok", None
        elif response.status_code in (401, 403):
            return "auth_error", None
        else:
            return "http_error", str(response.status_code)
    except Exception as e:
        return "connect_error", str(e)


# ── Eingabe-Helfer ───────────────────────────────────────────────────────────

def _ask_server(t):
    """Server-URL abfragen bis eine Eingabe vorliegt. Gibt URL-String zurück oder beendet."""
    server = ""
    while not server:
        entered = prompt_input(t["server_prompt"], title=t["title"])
        if entered is None:
            sys.exit(0)
        server = entered.strip()
        if not server:
            show_dialog(t["server_empty"], t["title"], ["OK"])
    return server


def _ask_api_key(t):
    """API-Schlüssel abfragen bis eine Eingabe vorliegt. Gibt Schlüssel zurück oder beendet."""
    api_key = ""
    while not api_key:
        entered = prompt_input(t["apikey_prompt"], title=t["title"])
        if entered is None:
            sys.exit(0)
        api_key = entered.strip()
        if not api_key:
            show_dialog(t["apikey_empty"], t["title"], ["OK"])
    return api_key


# ── Einrichtung ──────────────────────────────────────────────────────────────

def create_config_interactively():
    """Einrichtungsassistent: Sprache → Begrüßung → Server → API-Key → Verbindungstest → Fertig."""
    lang_code = prompt_language()
    t = LANG.get(lang_code, LANG["en"])

    # Begrüßung
    choice = show_dialog(t["welcome"], t["title"], [t["welcome_cancel"], t["welcome_start"]], default=1)
    if choice != t["welcome_start"]:
        sys.exit(0)

    server = _ask_server(t)
    api_key = _ask_api_key(t)

    # Verbindungstest mit Retry-Option
    while True:
        status, error = test_connection(server, api_key)

        if status == "ok":
            show_dialog(t["test_ok"], t["test_title"], ["OK"])
            break

        elif status == "auth_error":
            choice = show_dialog(
                t["test_auth_fail"], t["test_title"],
                [t["test_save_anyway"], t["test_retry_key"]], default=1
            )
            if choice == t["test_retry_key"]:
                api_key = _ask_api_key(t)
                continue
            else:
                show_dialog(t["setup_done"], t["title"], ["OK"])
                break

        elif status == "connect_error":
            choice = show_dialog(
                t["test_connect_fail"].format(error=error), t["test_title"],
                [t["test_save_anyway"], t["test_retry_server"]], default=1
            )
            if choice == t["test_retry_server"]:
                server = _ask_server(t)
                continue
            else:
                show_dialog(t["setup_done"], t["title"], ["OK"])
                break

        else:  # http_error
            show_dialog(t["test_other_fail"].format(code=error), t["test_title"], ["OK"])
            show_dialog(t["setup_done"], t["title"], ["OK"])
            break

    config = {"language": lang_code, "server": server, "api_key": api_key}
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4)
    return config


# ── Deinstallation ───────────────────────────────────────────────────────────

def do_uninstall(t):
    """App und alle Konfigurationsdaten entfernen."""
    confirmed = show_critical_alert(
        t["uninstall_title"],
        t["uninstall_confirm"],
        t["uninstall_yes"],
        t["uninstall_no"]
    )
    if not confirmed:
        return

    # Konfiguration löschen
    if os.path.exists(CONFIG_DIR):
        shutil.rmtree(CONFIG_DIR, ignore_errors=True)

    # App-Ordner löschen (/Applications/PaperlessUploader/)
    app_folder = "/Applications/PaperlessUploader"
    if os.path.exists(app_folder):
        shutil.rmtree(app_folder, ignore_errors=True)

    show_dialog(t["uninstall_done"], t["title"], ["OK"])
    sys.exit(0)


# ── Konfiguration laden ──────────────────────────────────────────────────────

def load_config():
    if not os.path.exists(CONFIG_PATH):
        return create_config_interactively()
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ── Dock-Animation ───────────────────────────────────────────────────────────

def start_dock_bounce():
    """Lässt das Dock-Icon während des Uploads kontinuierlich hüpfen."""
    try:
        from AppKit import NSApplication
        token = NSApplication.sharedApplication().requestUserAttention_(0)  # 0 = NSCriticalRequest
        return token
    except Exception:
        return None


def stop_dock_bounce(token):
    """Stoppt das Hüpfen des Dock-Icons."""
    if token is None:
        return
    try:
        from AppKit import NSApplication
        NSApplication.sharedApplication().cancelUserAttentionRequest_(token)
    except Exception:
        pass


# ── Upload ───────────────────────────────────────────────────────────────────

def upload_file(file_path):
    config = load_config()
    lang_code = config.get("language", "en")
    t = LANG.get(lang_code, LANG["en"])

    api_key = config.get("api_key", "")
    if not api_key.startswith("Token "):
        api_key = "Token " + api_key

    url = config["server"].rstrip("/") + "/api/documents/post_document/"
    headers = {"Authorization": api_key}

    spinner = start_dock_bounce()
    try:
        with open(file_path, "rb") as f:
            response = requests.post(url, headers=headers, files={"document": f})

        if response.status_code in (200, 201):
            try:
                doc_id = response.json().get("id", "")
                msg = t["success"].format(id=doc_id) if doc_id else t["success_noid"]
            except Exception:
                msg = t["success_noid"]
            show_dialog(msg, t["title"], ["OK"])
        else:
            show_dialog(
                t["error_http"].format(code=response.status_code, text=response.text[:300]),
                t["title"], ["OK"]
            )
    except Exception as e:
        show_dialog(t["error_connect"].format(error=str(e)), t["title"], ["OK"])
    finally:
        stop_dock_bounce(spinner)


# ── Updates ──────────────────────────────────────────────────────────────────

def current_bundle():
    """Pfad der laufenden .app (nur im gebauten Programm), sonst None."""
    if not getattr(sys, "frozen", False):
        return None
    bundle = os.path.abspath(os.path.join(os.path.dirname(sys.executable), "..", ".."))
    return bundle if bundle.endswith(".app") else None


def check_for_updates(t, silent):
    """Fragt GitHub nach einer neuen Version. silent=True: nur melden, wenn es eine gibt."""
    if not VERSION:
        if not silent:
            show_dialog(t["update_dev"], t["title"], ["OK"])
        return
    info = updater.check(VERSION, DMG_ASSET, timeout=3 if silent else 8)
    if not info.get("ok"):
        if not silent:
            show_dialog(t["update_error"].format(error=info.get("detail") or info.get("error")), t["title"], ["OK"])
        return
    if not info.get("available"):
        if not silent:
            show_dialog(t["update_none"].format(current=VERSION), t["title"], ["OK"])
        return

    notes = info.get("notes") or ""
    if len(notes) > 500:
        notes = notes[:500] + " …"
    choice = show_dialog(
        t["update_available"].format(new=info["latest"], current=VERSION, notes=notes),
        t["update_title"], [t["update_later"], t["update_now"]], default=1,
    )
    if choice == t["update_now"]:
        install_update(info, t)


def install_update(info, t):
    """DMG laden, laufende App durch die neue ersetzen und neu starten."""
    spinner = start_dock_bounce()
    try:
        dmg = updater.download(info["url"], info.get("size") or 0)
    except Exception as e:
        stop_dock_bounce(spinner)
        show_dialog(t["update_failed"].format(error=e), t["title"], ["OK"])
        return
    stop_dock_bounce(spinner)

    bundle = current_bundle()
    if not bundle or not os.access(os.path.dirname(bundle), os.W_OK):
        # Kein Schreibrecht (oder Start aus dem Quellcode): DMG öffnen, Benutzer installiert selbst
        subprocess.run(["open", dmg])
        show_dialog(t["update_manual"], t["title"], ["OK"])
        sys.exit(0)

    # Ein kleines Skript wartet, bis diese App beendet ist, tauscht das Bundle aus und startet neu.
    q = shlex.quote
    script = f"""#!/bin/bash
while kill -0 {os.getpid()} 2>/dev/null; do sleep 0.3; done
MNT=$(mktemp -d /tmp/paperlessuploader.XXXXXX)
if ! hdiutil attach -nobrowse -readonly -mountpoint "$MNT" {q(dmg)} >/dev/null; then
  open {q(dmg)}; exit 1
fi
NEW=$(find "$MNT" -maxdepth 3 -name "PaperlessUploader.app" -type d | head -1)
if [ -n "$NEW" ]; then
  rm -rf {q(bundle + ".old")}
  if mv {q(bundle)} {q(bundle + ".old")}; then
    if ditto "$NEW" {q(bundle)}; then
      rm -rf {q(bundle + ".old")}
    else
      rm -rf {q(bundle)}; mv {q(bundle + ".old")} {q(bundle)}
    fi
  fi
fi
hdiutil detach "$MNT" -quiet
rmdir "$MNT" 2>/dev/null
xattr -dr com.apple.quarantine {q(bundle)} 2>/dev/null
open {q(bundle)}
rm -f "$0"
"""
    path = os.path.join(os.path.dirname(dmg), "install_update.sh")
    with open(path, "w", encoding="utf-8") as f:
        f.write(script)
    subprocess.Popen(["/bin/bash", path], start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sys.exit(0)


# ── Hauptprogramm ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        if len(sys.argv) < 2:
            # App ohne Datei gestartet → Info-Menü anzeigen
            config = load_config()
            lang_code = config.get("language", "en")
            t = LANG.get(lang_code, LANG["en"])

            # Beim Öffnen der App kurz nach einer neuen Version schauen (ohne Meldung, wenn keine da ist)
            check_for_updates(t, silent=True)

            choice = show_info_dialog(
                t["info_text"].format(server=config.get("server", "?"), version=VERSION or "–"),
                t["title"],
                t["close"],
                t["reconfigure"],
                t["uninstall_btn"],
                t["updates_btn"],
            )

            if choice == t["updates_btn"]:
                check_for_updates(t, silent=False)
            elif choice == t["reconfigure"]:
                edit_settings(config)
            elif choice == t["uninstall_btn"]:
                do_uninstall(t)
        else:
            upload_file(sys.argv[1])

    except SystemExit:
        pass
    except Exception as e:
        show_dialog(f"Fehler / Error:\n{str(e)}", "Paperless Upload", ["OK"])
