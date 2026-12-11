#!/usr/bin/env python3
"""
PaperlessUploader für Windows

Zwei Arten zu starten:
  • Ohne Datei (Startmenü, Desktop oder an die Taskleiste angeheftet):
    Fenster wie das Info-Menü der Mac-App – Server, Upload-Bereich (Drag & Drop oder Klick),
    „Einstellungen ändern“, „Nach Updates suchen“, „App deinstallieren“, „Schließen“.
  • Mit Datei(en) (Rechtsklick → „Zu Paperless hochladen“):
    kleines Fortschrittsfenster, danach das Ergebnis.

Konfiguration: %APPDATA%\\PaperlessUploader\\config.json
Kontextmenü:   HKCU\\Software\\Classes\\*\\shell\\UploadToPaperless (Text folgt der eingestellten Sprache)
"""
import glob
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import requests

import updater

try:
    import bauinfo  # wird beim Bauen aus der Datei VERSION erzeugt
    VERSION = str(getattr(bauinfo, "VERSION", "") or "")
except Exception:
    VERSION = ""

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
except Exception:  # ohne tkinterdnd2: Upload nur per Klick
    TkinterDnD = None
    DND_FILES = None

IS_WINDOWS = sys.platform == "win32"
APP_ID = "Walfrosch92.PaperlessUploader"
APP_DIR = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
RES_DIR = getattr(sys, "_MEIPASS", APP_DIR)
CONFIG_DIR = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "PaperlessUploader")
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
SETUP_ASSET = "PaperlessUploader-Setup.exe"
MENU_KEY = r"Software\Classes\*\shell\UploadToPaperless"
SETTINGS_KEY = r"Software\Walfrosch92\PaperlessUploader"

DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_NO_WINDOW = 0x08000000

# Farben und Schrift
FONT = "Segoe UI" if IS_WINDOWS else "Helvetica"
BG = "#f6f7f9"
CARD = "#ffffff"
BORDER = "#e3e6eb"
TEXT = "#1f2328"
NAVY = "#1f2a5a"
ACCENT = "#2f6b33"
ACCENT_LIGHT = "#e3efe2"
MUTED = "#6b7280"
DANGER = "#c0392b"
WARN = "#c27c0e"
OK_COLOR = "#2f7d32"
DROP_BG = "#f0f1f6"
DROP_HOVER = "#e7f1e6"
DROP_BORDER = "#c5c8d2"

LANG = {
    "de": {
        "title": "Paperless Uploader by Walfrosch92",
        "version": "Version {v}",
        "version_dev": "Entwicklungsversion",
        "server": "Server: {server}",
        "drop_hint": "Dateien hierher ziehen\noder klicken zum Auswählen",
        "click_hint": "Klicken, um Dateien auszuwählen",
        "choose_title": "Dateien für Paperless auswählen",
        "all_files": "Alle Dateien",
        "uploading": "Wird hochgeladen: {name}",
        "uploading_n": "Wird hochgeladen ({i} von {n}): {name}",
        "up_ok": "✓  {name}",
        "up_fail": "✗  {name} – {error}",
        "err_http": "Fehler {code}",
        "err_auth": "API-Schlüssel abgelehnt",
        "err_connect": "Server nicht erreichbar",
        "err_file": "Datei nicht lesbar",
        "done_ok": "Erfolgreich an Paperless übergeben.",
        "done_ok_n": "{n} Dateien erfolgreich an Paperless übergeben.",
        "done_fail": "Nicht alles hat geklappt:",
        "settings_btn": "Einstellungen ändern",
        "server_caption": "SERVER",
        "conn_checking": "● wird geprüft …",
        "conn_ok": "● verbunden",
        "conn_auth": "● Schlüssel ungültig",
        "conn_fail": "● nicht erreichbar",
        "upload_title": "⊕  Dokumente hochladen",
        "upload_sub": "oder Dateien hierher ziehen",
        "uninstall_link": "App deinstallieren …",
        "uploaded_one": "✓ {name} wurde an Paperless übergeben.",
        "uploaded_n": "✓ {n} Dateien wurden an Paperless übergeben.",
        "upload_some_failed": "✗ {failed} von {n} Dateien nicht hochgeladen.",
        "updates_btn": "Nach Updates suchen",
        "uninstall_btn": "App deinstallieren",
        "close": "Schließen",
        "ok": "OK",
        "taskbar_tip": "Tipp: Rechtsklick auf das Symbol in der Taskleiste → „An Taskleiste anheften“.",
        # Einstellungen
        "settings_title": "Einstellungen",
        "welcome": "Willkommen! Richte zuerst die Verbindung zu deinem Paperless-Server ein.",
        "lang_label": "Sprache",
        "server_label": "Server-Adresse",
        "server_hint": "z. B. https://paperless.zuhause.de oder http://192.168.1.100:8000",
        "key_label": "API-Schlüssel",
        "key_hint": "In Paperless unter Einstellungen → API-Token. Nur den Schlüssel, ohne »Token«.",
        "show_key": "anzeigen",
        "test_btn": "Verbindung testen",
        "save": "Speichern",
        "cancel": "Abbrechen",
        "testing": "Verbindung wird geprüft …",
        "test_ok": "✓ Verbindung erfolgreich – Server erreichbar, Schlüssel gültig.",
        "test_auth": "✗ Server erreichbar, aber der API-Schlüssel wurde abgelehnt (401/403).",
        "test_connect": "✗ Server nicht erreichbar. Adresse und Netzwerk prüfen.",
        "test_http": "✗ Der Server meldet Fehler {code}.",
        "server_empty": "Bitte eine Server-Adresse eingeben.",
        "key_empty": "Bitte den API-Schlüssel eingeben.",
        "save_anyway": "Die Verbindung konnte nicht bestätigt werden.\n\nTrotzdem speichern?",
        "reset_btn": "App zurücksetzen …",
        "reset_title": "App wirklich zurücksetzen?",
        "reset_q": (
            "Alle Einstellungen (Server-Adresse, API-Schlüssel, Sprache) werden gelöscht "
            "und die Einrichtung startet neu.\n\nFortfahren?"
        ),
        # Updates
        "update_banner": "Neue Version {new} verfügbar",
        "update_now": "Jetzt aktualisieren",
        "update_checking": "Suche nach Updates …",
        "update_none": "Du verwendest die neueste Version ({v}).",
        "update_error": "Die Update-Prüfung hat nicht geklappt.\n\n{e}",
        "update_dev": "In der Entwicklungsversion gibt es keine Updates.",
        "update_confirm": (
            "Version {new} installieren?\n\n"
            "Die App wird dafür kurz geschlossen und danach neu gestartet.\n\n{notes}"
        ),
        "update_loading": "Update wird geladen … {p}",
        "update_failed": "Das Update hat nicht geklappt:\n\n{e}",
        # Deinstallation
        "uninstall_title": "App wirklich deinstallieren?",
        "uninstall_q": (
            "PaperlessUploader, der Eintrag im Kontextmenü und alle gespeicherten "
            "Einstellungen werden entfernt.\n\nDas kann nicht rückgängig gemacht werden."
        ),
    },
    "en": {
        "title": "Paperless Uploader by Walfrosch92",
        "version": "Version {v}",
        "version_dev": "Development version",
        "server": "Server: {server}",
        "drop_hint": "Drop files here\nor click to choose",
        "click_hint": "Click to choose files",
        "choose_title": "Choose files for Paperless",
        "all_files": "All files",
        "uploading": "Uploading: {name}",
        "uploading_n": "Uploading ({i} of {n}): {name}",
        "up_ok": "✓  {name}",
        "up_fail": "✗  {name} – {error}",
        "err_http": "Error {code}",
        "err_auth": "API key rejected",
        "err_connect": "Server not reachable",
        "err_file": "File not readable",
        "done_ok": "Successfully sent to Paperless.",
        "done_ok_n": "{n} files successfully sent to Paperless.",
        "done_fail": "Not everything worked:",
        "settings_btn": "Change Settings",
        "server_caption": "SERVER",
        "conn_checking": "● checking …",
        "conn_ok": "● connected",
        "conn_auth": "● key invalid",
        "conn_fail": "● not reachable",
        "upload_title": "⊕  Upload documents",
        "upload_sub": "or drop files here",
        "uninstall_link": "Uninstall App …",
        "uploaded_one": "✓ {name} was sent to Paperless.",
        "uploaded_n": "✓ {n} files were sent to Paperless.",
        "upload_some_failed": "✗ {failed} of {n} files were not uploaded.",
        "updates_btn": "Check for Updates",
        "uninstall_btn": "Uninstall App",
        "close": "Close",
        "ok": "OK",
        "taskbar_tip": "Tip: right-click the icon in the taskbar → \"Pin to taskbar\".",
        # Settings
        "settings_title": "Settings",
        "welcome": "Welcome! First, set up the connection to your Paperless server.",
        "lang_label": "Language",
        "server_label": "Server address",
        "server_hint": "e.g. https://paperless.home.net or http://192.168.1.100:8000",
        "key_label": "API key",
        "key_hint": "In Paperless under Settings → API Token. The key only, without \"Token\".",
        "show_key": "show",
        "test_btn": "Test connection",
        "save": "Save",
        "cancel": "Cancel",
        "testing": "Checking connection …",
        "test_ok": "✓ Connection successful – server reachable, key valid.",
        "test_auth": "✗ Server reachable, but the API key was rejected (401/403).",
        "test_connect": "✗ Server not reachable. Check address and network.",
        "test_http": "✗ The server returned error {code}.",
        "server_empty": "Please enter a server address.",
        "key_empty": "Please enter the API key.",
        "save_anyway": "The connection could not be confirmed.\n\nSave anyway?",
        "reset_btn": "Reset App …",
        "reset_title": "Really reset the app?",
        "reset_q": (
            "All settings (server address, API key, language) will be deleted "
            "and the setup starts again.\n\nContinue?"
        ),
        # Updates
        "update_banner": "New version {new} available",
        "update_now": "Update now",
        "update_checking": "Checking for updates …",
        "update_none": "You are using the latest version ({v}).",
        "update_error": "The update check failed.\n\n{e}",
        "update_dev": "There are no updates for the development version.",
        "update_confirm": (
            "Install version {new}?\n\n"
            "The app will close briefly and restart afterwards.\n\n{notes}"
        ),
        "update_loading": "Downloading update … {p}",
        "update_failed": "The update failed:\n\n{e}",
        # Uninstall
        "uninstall_title": "Really uninstall?",
        "uninstall_q": (
            "PaperlessUploader, the context menu entry and all saved settings "
            "will be removed.\n\nThis cannot be undone."
        ),
    },
}

LANG_NAMES = [("de", "Deutsch"), ("en", "English")]


# ── Konfiguration ─────────────────────────────────────────────────────────────

def clean_key(key):
    key = (key or "").strip()
    if key.lower().startswith("token "):
        key = key[6:].strip()
    return key


def load_config():
    """Gibt die Konfiguration zurück oder None, wenn noch nichts eingerichtet ist."""
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8-sig") as f:
            cfg = json.load(f)
    except Exception:
        return None
    if not cfg.get("server") or not cfg.get("api_key"):
        return None
    cfg["api_key"] = clean_key(cfg["api_key"])
    cfg["language"] = cfg.get("language") if cfg.get("language") in LANG else default_language()
    return cfg


def save_config(cfg):
    os.makedirs(CONFIG_DIR, exist_ok=True)
    tmp = CONFIG_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=4, ensure_ascii=False)
    os.replace(tmp, CONFIG_PATH)
    set_context_menu_text(cfg.get("language", "de"))


def default_language():
    """Sprache aus dem Setup (Registry), sonst Systemsprache."""
    if IS_WINDOWS:
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, SETTINGS_KEY) as k:
                val, _ = winreg.QueryValueEx(k, "InstallerLanguage")
                if str(val).lower().startswith("en"):
                    return "en"
                if str(val).lower().startswith("german"):
                    return "de"
        except Exception:
            pass
        try:
            import ctypes
            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            return "de" if (lang_id & 0x3FF) == 0x07 else "en"
        except Exception:
            pass
    return "de"


def set_context_menu_text(lang):
    """Text des Kontextmenü-Eintrags an die Sprache anpassen (Issue #3).
    Nur wenn der Eintrag existiert, also die App über das Setup installiert ist."""
    if not IS_WINDOWS:
        return
    text = "Upload to Paperless" if lang == "en" else "Zu Paperless hochladen"
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, MENU_KEY, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as k:
            try:
                current, _ = winreg.QueryValueEx(k, "")
            except OSError:
                current = None
            if current != text:
                winreg.SetValueEx(k, "", 0, winreg.REG_SZ, text)
    except OSError:
        pass


# ── Paperless-API ─────────────────────────────────────────────────────────────

def auth_header(api_key):
    return {"Authorization": "Token " + clean_key(api_key)}


def test_connection(server, api_key):
    """('ok', None) | ('auth', None) | ('http', code) | ('connect', text)"""
    url = server.rstrip("/") + "/api/documents/?page_size=1"
    try:
        r = requests.get(url, headers=auth_header(api_key), timeout=8)
    except Exception as e:
        return "connect", str(e)
    if r.status_code == 200:
        return "ok", None
    if r.status_code in (401, 403):
        return "auth", None
    return "http", r.status_code


def upload_file(path, cfg, t):
    """Lädt eine Datei hoch. Gibt (True, '') oder (False, Fehlertext) zurück."""
    url = cfg["server"].rstrip("/") + "/api/documents/post_document/"
    try:
        with open(path, "rb") as f:
            r = requests.post(
                url,
                headers=auth_header(cfg["api_key"]),
                files={"document": (os.path.basename(path), f)},
                timeout=(10, 600),
            )
    except requests.RequestException:  # vor OSError prüfen: RequestException erbt von OSError
        return False, t["err_connect"]
    except OSError as e:
        return False, f"{t['err_file']} ({e.strerror or e})"
    if r.status_code in (200, 201, 202):
        return True, ""
    if r.status_code in (401, 403):
        return False, t["err_auth"]
    detail = (r.text or "").strip().replace("\n", " ")[:160]
    return False, t["err_http"].format(code=r.status_code) + (f": {detail}" if detail else "")


# ── Tk-Hilfen ─────────────────────────────────────────────────────────────────

class Bridge:
    """Ergebnisse aus Hintergrund-Threads sicher im Tk-Thread ausführen."""

    def __init__(self, root):
        self.root = root
        self.q = queue.Queue()
        self._poll()

    def call(self, fn, *args):
        self.q.put((fn, args))

    def _poll(self):
        try:
            while True:
                fn, args = self.q.get_nowait()
                try:
                    fn(*args)
                except tk.TclError:
                    pass  # Fenster bereits geschlossen
        except queue.Empty:
            pass
        try:
            self.root.after(80, self._poll)
        except tk.TclError:
            pass

    def run(self, work, done):
        def runner():
            try:
                result = work()
            except Exception as e:  # noqa: BLE001
                result = e
            self.call(done, result)

        threading.Thread(target=runner, daemon=True).start()


def make_root():
    if IS_WINDOWS:
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = None
    if TkinterDnD is not None:
        try:
            root = TkinterDnD.Tk()
        except Exception:
            root = None
    if root is None:
        root = tk.Tk()
    root.configure(bg=BG)
    ico = os.path.join(RES_DIR, "paperless.ico")
    if IS_WINDOWS and os.path.exists(ico):
        try:
            root.iconbitmap(default=ico)
        except tk.TclError:
            pass
    style = ttk.Style(root)
    try:
        style.theme_use("vista" if IS_WINDOWS else "clam")
    except tk.TclError:
        pass
    root.option_add("*Font", ("Segoe UI", 10) if IS_WINDOWS else ("Helvetica", 12))
    return root


def center(win, parent=None):
    win.update_idletasks()
    w, h = win.winfo_reqwidth(), win.winfo_reqheight()
    if parent is not None and parent.winfo_viewable():
        x = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - h) // 3
    else:
        x = (win.winfo_screenwidth() - w) // 2
        y = (win.winfo_screenheight() - h) // 3
    win.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def bring_to_front(win):
    win.lift()
    win.attributes("-topmost", True)
    win.after(400, lambda: win.attributes("-topmost", False))
    win.focus_force()


# ── Einstellungen ─────────────────────────────────────────────────────────────

class SettingsDialog(tk.Toplevel):
    """Einrichtung bzw. „Einstellungen ändern“ (zeigt die bestehenden Werte).
    self.result = gespeicherte Konfiguration oder None; self.reset_requested = „App zurücksetzen“ bestätigt."""

    def __init__(self, root, bridge, cfg=None, first_run=False):
        super().__init__(root)
        self.bridge = bridge
        self.result = None
        self.reset_requested = False
        cfg = cfg or {}
        self.lang = cfg.get("language") or default_language()
        self.var_lang = tk.StringVar(value=dict(LANG_NAMES)[self.lang])
        self.var_server = tk.StringVar(value=cfg.get("server", ""))
        self.var_key = tk.StringVar(value=cfg.get("api_key", ""))
        self.var_show = tk.BooleanVar(value=False)
        self.first_run = first_run
        self.configure(bg=BG, padx=22, pady=18)
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self._build()
        if root.winfo_viewable():
            self.transient(root)
        center(self, root)
        bring_to_front(self)
        try:
            self.wait_visibility()
            self.grab_set()
        except tk.TclError:
            pass

    @property
    def t(self):
        return LANG[self.lang]

    def _build(self):
        for w in self.winfo_children():
            w.destroy()
        t = self.t
        self.title(f"{t['title']} – {t['settings_title']}")
        if self.first_run:
            tk.Label(self, text=t["welcome"], bg=BG, wraplength=430, justify="left",
                     font=("Segoe UI", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        tk.Label(self, text=t["lang_label"], bg=BG).grid(row=1, column=0, sticky="w", pady=4)
        cb = ttk.Combobox(self, textvariable=self.var_lang, values=[n for _, n in LANG_NAMES],
                          state="readonly", width=14)
        cb.grid(row=1, column=1, sticky="w", pady=4)
        cb.bind("<<ComboboxSelected>>", self._lang_changed)

        tk.Label(self, text=t["server_label"], bg=BG).grid(row=2, column=0, sticky="w", pady=(10, 0))
        e_server = ttk.Entry(self, textvariable=self.var_server, width=46)
        e_server.grid(row=2, column=1, sticky="we", pady=(10, 0))
        tk.Label(self, text=t["server_hint"], bg=BG, fg=MUTED, font=("Segoe UI", 8)).grid(
            row=3, column=1, sticky="w")

        tk.Label(self, text=t["key_label"], bg=BG).grid(row=4, column=0, sticky="w", pady=(10, 0))
        key_row = tk.Frame(self, bg=BG)
        key_row.grid(row=4, column=1, sticky="we", pady=(10, 0))
        self.e_key = ttk.Entry(key_row, textvariable=self.var_key, width=36,
                               show="" if self.var_show.get() else "•")
        self.e_key.pack(side="left", fill="x", expand=True)
        ttk.Checkbutton(key_row, text=t["show_key"], variable=self.var_show,
                        command=lambda: self.e_key.configure(show="" if self.var_show.get() else "•")
                        ).pack(side="left", padx=(8, 0))
        tk.Label(self, text=t["key_hint"], bg=BG, fg=MUTED, font=("Segoe UI", 8),
                 wraplength=360, justify="left").grid(row=5, column=1, sticky="w")

        self.status = tk.Label(self, text="", bg=BG, wraplength=430, justify="left")
        self.status.grid(row=6, column=0, columnspan=2, sticky="w", pady=(12, 4))

        btns = tk.Frame(self, bg=BG)
        btns.grid(row=7, column=0, columnspan=2, sticky="we", pady=(8, 0))
        self.b_test = ttk.Button(btns, text=t["test_btn"], command=self._test)
        self.b_test.pack(side="left")
        self.b_save = ttk.Button(btns, text=t["save"], command=self._save, default="active")
        self.b_save.pack(side="right")
        ttk.Button(btns, text=t["cancel"], command=self.destroy).pack(side="right", padx=(0, 8))
        if not self.first_run:
            tk.Button(self, text=t["reset_btn"], command=self._reset, fg=DANGER, bg=BG, activeforeground=DANGER,
                      relief="flat", borderwidth=0, cursor="hand2").grid(row=8, column=0, columnspan=2,
                                                                         sticky="w", pady=(14, 0))
        self.bind("<Return>", lambda _e: self._save())
        self.bind("<Escape>", lambda _e: self.destroy())
        (e_server if not self.var_server.get() else self.e_key).focus_set()

    def _reset(self):
        if messagebox.askyesno(self.t["reset_title"], self.t["reset_q"], icon="warning", default="no", parent=self):
            self.reset_requested = True
            self.destroy()

    def _lang_changed(self, _e=None):
        self.lang = next(code for code, name in LANG_NAMES if name == self.var_lang.get())
        self._build()

    def _values(self):
        server = self.var_server.get().strip().rstrip("/")
        if server and "://" not in server:
            server = "https://" + server
        return server, clean_key(self.var_key.get())

    def _validate(self):
        server, key = self._values()
        if not server:
            self._show(self.t["server_empty"], DANGER)
            return None
        if not key:
            self._show(self.t["key_empty"], DANGER)
            return None
        return server, key

    def _show(self, text, color="black"):
        self.status.configure(text=text, fg=color)

    def _busy(self, busy):
        state = "disabled" if busy else "normal"
        self.b_test.configure(state=state)
        self.b_save.configure(state=state)
        self.configure(cursor="watch" if busy else "")

    def _run_test(self, then):
        vals = self._validate()
        if not vals:
            return
        self._busy(True)
        self._show(self.t["testing"], MUTED)

        def done(res):
            self._busy(False)
            status, info = res if isinstance(res, tuple) else ("connect", str(res))
            t = self.t
            msg = {"ok": t["test_ok"], "auth": t["test_auth"], "connect": t["test_connect"]}.get(
                status, t["test_http"].format(code=info))
            self._show(msg, OK_COLOR if status == "ok" else DANGER)
            if then:
                then(status == "ok", vals)

        self.bridge.run(lambda: test_connection(*vals), done)

    def _test(self):
        self._run_test(None)

    def _save(self):
        def after_test(ok, vals):
            if not ok and not messagebox.askyesno(self.t["settings_title"], self.t["save_anyway"], parent=self):
                return
            cfg = {"language": self.lang, "server": vals[0], "api_key": vals[1]}
            save_config(cfg)
            self.result = cfg
            self.destroy()

        self._run_test(after_test)


def ensure_config(root, bridge, cfg=None):
    """Einrichtung zeigen, falls nötig. Gibt die Konfiguration zurück oder None (abgebrochen)."""
    if cfg:
        return cfg
    dlg = SettingsDialog(root, bridge, None, first_run=True)
    root.wait_window(dlg)
    return dlg.result


# ── Hauptfenster (ohne Datei gestartet) ───────────────────────────────────────

class MainWindow:
    def __init__(self, root, bridge, cfg):
        self.root = root
        self.bridge = bridge
        self.cfg = cfg
        self.update_info = None
        self.busy = False
        self.logo = None
        logo_path = os.path.join(RES_DIR, "icon.png")
        if os.path.exists(logo_path):
            try:
                self.logo = tk.PhotoImage(file=logo_path)
            except tk.TclError:
                self.logo = None
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.build()
        center(root)
        root.deiconify()
        bring_to_front(root)
        self.check_updates(silent=True)

    @property
    def t(self):
        return LANG[self.cfg.get("language", "de")]

    # Aufbau – gleicher Aufbau wie das Mac-Hauptfenster
    def build(self):
        root, t = self.root, self.t
        for w in root.winfo_children():
            w.destroy()
        root.title(t["title"])
        root.configure(bg=BG)
        outer = tk.Frame(root, bg=BG, padx=26, pady=22)
        outer.pack(fill="both", expand=True)

        # Kopf: Icon, Name, Version
        head = tk.Frame(outer, bg=BG)
        head.pack(fill="x")
        if self.logo:
            tk.Label(head, image=self.logo, bg=BG).pack(side="left", padx=(0, 16))
        titles = tk.Frame(head, bg=BG)
        titles.pack(side="left")
        tk.Label(titles, text="Paperless Uploader", bg=BG, fg=TEXT, font=(FONT, 17, "bold")).pack(anchor="w")
        ver = t["version"].format(v=VERSION) if VERSION else t["version_dev"]
        tk.Label(titles, text=f"by Walfrosch92  ·  {ver}", bg=BG, fg=MUTED, font=(FONT, 10)).pack(anchor="w")

        # Server-Karte mit Verbindungsstatus
        card = tk.Frame(outer, bg=CARD, padx=14, pady=10, highlightthickness=1, highlightbackground=BORDER)
        card.pack(fill="x", pady=(18, 14))
        card.columnconfigure(0, weight=1)
        tk.Label(card, text=t["server_caption"], bg=CARD, fg=MUTED, font=(FONT, 8, "bold")).grid(
            row=0, column=0, sticky="w")
        tk.Label(card, text=self.cfg.get("server", "?"), bg=CARD, fg=TEXT, font=(FONT, 10)).grid(
            row=1, column=0, sticky="w")
        self.conn = tk.Label(card, text=t["conn_checking"], bg=CARD, fg=MUTED, font=(FONT, 9))
        self.conn.grid(row=1, column=1, sticky="e", padx=(12, 0))

        # Update-Hinweis (nur sichtbar, wenn es eine neue Version gibt)
        self.banner_slot = tk.Frame(outer, bg=BG)
        self.banner_slot.pack(fill="x")
        self.banner = tk.Frame(self.banner_slot, bg=ACCENT_LIGHT, padx=14, pady=8)
        self.banner_label = tk.Label(self.banner, text="", bg=ACCENT_LIGHT, fg=ACCENT, font=(FONT, 10, "bold"))
        self.banner_label.pack(side="left")
        self.banner_btn = ttk.Button(self.banner, text=t["update_now"], command=self.start_update)
        self.banner_btn.pack(side="right")
        if self.update_info and self.update_info.get("available"):
            self._show_banner()

        # Upload-Bereich (gestrichelter Rahmen wie in Paperless)
        self.hover = False
        self.drop = tk.Canvas(outer, width=440, height=130, bg=BG, highlightthickness=0, cursor="hand2")
        self.drop.pack(fill="x")
        self.drop.bind("<Configure>", lambda _e: self._draw_drop())
        self.drop.bind("<Button-1>", lambda _e: self.choose_files())
        self.drop.bind("<Enter>", lambda _e: self._hover(True))
        self.drop.bind("<Leave>", lambda _e: self._hover(False))
        if self._dnd_available():
            # Dateien können auf den Bereich oder irgendwo ins Fenster gezogen werden
            for target in (self.drop, root):
                target.drop_target_register(DND_FILES)
                target.dnd_bind("<<Drop>>", self._on_drop)
            self.drop.dnd_bind("<<DropEnter>>", lambda e: self._hover(True) or e.action)
            self.drop.dnd_bind("<<DropLeave>>", lambda e: self._hover(False) or e.action)

        # Statuszeile
        status_row = tk.Frame(outer, bg=BG)
        status_row.pack(fill="x", pady=(8, 0))
        self.progress = ttk.Progressbar(status_row, mode="indeterminate", length=80)
        self.status = tk.Label(status_row, text=t["taskbar_tip"], bg=BG, fg=MUTED, font=(FONT, 9),
                               anchor="w", justify="left", wraplength=440)
        self.status.pack(side="left", fill="x")

        # Buttons
        row = tk.Frame(outer, bg=BG)
        row.pack(fill="x", pady=(16, 0))
        row.columnconfigure((0, 1), weight=1, uniform="b")
        ttk.Button(row, text=t["settings_btn"], command=self.open_settings).grid(
            row=0, column=0, sticky="we", padx=(0, 6), ipady=3)
        ttk.Button(row, text=t["updates_btn"], command=lambda: self.check_updates(silent=False)).grid(
            row=0, column=1, sticky="we", padx=(6, 0), ipady=3)

        tk.Frame(outer, bg=BORDER, height=1).pack(fill="x", pady=(18, 12))
        foot = tk.Frame(outer, bg=BG)
        foot.pack(fill="x")
        link = tk.Label(foot, text=t["uninstall_link"], bg=BG, fg=DANGER, font=(FONT, 10), cursor="hand2")
        link.pack(side="left")
        link.bind("<Button-1>", lambda _e: self.uninstall())
        link.bind("<Enter>", lambda _e: link.configure(font=(FONT, 10, "underline")))
        link.bind("<Leave>", lambda _e: link.configure(font=(FONT, 10)))
        close = ttk.Button(foot, text=t["close"], command=self.close, default="active")
        close.pack(side="right", ipadx=10, ipady=2)
        root.bind("<Escape>", lambda _e: self.close())

        self._check_connection()

    def _check_connection(self):
        t, cfg = self.t, dict(self.cfg)

        def done(res):
            status = res[0] if isinstance(res, tuple) else "connect"
            text, color = {"ok": (t["conn_ok"], OK_COLOR), "auth": (t["conn_auth"], WARN)}.get(
                status, (t["conn_fail"], DANGER))
            self.conn.configure(text=text, fg=color)

        self.bridge.run(lambda: test_connection(cfg.get("server", ""), cfg.get("api_key", "")), done)

    def _dnd_available(self):
        return DND_FILES is not None and hasattr(self.root, "drop_target_register")

    def _draw_drop(self):
        c, t = self.drop, self.t
        c.delete("all")
        w, h = c.winfo_width(), int(c["height"])
        if w < 20:
            return
        x1, y1, x2, y2, r = 2, 2, w - 2, h - 2, 14
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
               x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        c.create_polygon(pts, smooth=True, fill=DROP_HOVER if self.hover else DROP_BG,
                         outline=ACCENT if self.hover else DROP_BORDER, dash=(6, 4), width=2)
        c.create_text(w / 2, h / 2 - 12, text=t["upload_title"], font=(FONT, 15, "bold"),
                      fill=ACCENT if self.hover else NAVY)
        c.create_text(w / 2, h / 2 + 16, text=t["upload_sub"], font=(FONT, 10, "italic"), fill=MUTED)

    def _hover(self, on):
        if self.hover != on and not self.busy:
            self.hover = on
            self._draw_drop()

    def _on_drop(self, event):
        self._hover(False)
        paths = [p for p in self.root.tk.splitlist(event.data) if os.path.isfile(p)]
        self.upload(paths)
        return event.action

    def choose_files(self):
        if self.busy:
            return
        paths = filedialog.askopenfilenames(parent=self.root, title=self.t["choose_title"],
                                            filetypes=[(self.t["all_files"], "*.*")])
        self.upload(list(paths))

    def _set_status(self, text, color=MUTED, busy=None):
        if busy is True:
            self.progress.pack(side="left", padx=(0, 10), before=self.status)
            self.progress.start(12)
        elif busy is False:
            self.progress.stop()
            self.progress.pack_forget()
        self.status.configure(text=text, fg=color)

    # Upload
    def upload(self, paths):
        if self.busy or not paths:
            return
        self.busy = True
        t, cfg, n = self.t, dict(self.cfg), len(paths)
        self.drop.configure(cursor="watch")

        def work():
            errors = []
            for i, p in enumerate(paths, 1):
                name = os.path.basename(p)
                msg = t["uploading_n"].format(i=i, n=n, name=name) if n > 1 else t["uploading"].format(name=name)
                self.bridge.call(self._set_status, msg, MUTED, True)
                ok, err = upload_file(p, cfg, t)
                if not ok:
                    errors.append((name, err))
            return errors

        def done(errors):
            self.busy = False
            self.drop.configure(cursor="hand2")
            if isinstance(errors, Exception):
                errors = [(os.path.basename(p), str(errors)) for p in paths]
            if not errors:
                text = t["uploaded_one"].format(name=os.path.basename(paths[0])) if n == 1 \
                    else t["uploaded_n"].format(n=n)
                self._set_status(text, OK_COLOR, False)
            else:
                self._set_status(t["upload_some_failed"].format(failed=len(errors), n=n), DANGER, False)
                messagebox.showerror(t["title"], "\n\n".join(f"{name}:\n{err}" for name, err in errors),
                                     parent=self.root)

        self.bridge.run(work, done)

    # Einstellungen
    def open_settings(self):
        dlg = SettingsDialog(self.root, self.bridge, self.cfg)
        self.root.wait_window(dlg)
        if dlg.reset_requested:
            # App zurücksetzen: Einstellungen löschen und die Einrichtung von vorne starten
            try:
                os.remove(CONFIG_PATH)
            except OSError:
                pass
            self.root.withdraw()
            cfg = ensure_config(self.root, self.bridge, None)
            if not cfg:  # Einrichtung abgebrochen → ohne Einstellungen geht nichts
                self.root.destroy()
                return
            self.cfg = cfg
            self.build()
            self.root.deiconify()
            bring_to_front(self.root)
        elif dlg.result:
            self.cfg = dlg.result
            self.build()

    # Updates
    def check_updates(self, silent):
        t = self.t
        if not VERSION:
            if not silent:
                messagebox.showinfo(t["updates_btn"], t["update_dev"], parent=self.root)
            return
        if not silent:
            self.root.configure(cursor="watch")

        def done(info):
            self.root.configure(cursor="")
            if isinstance(info, Exception):
                info = {"ok": False, "error": "connect", "detail": str(info)}
            if info.get("ok") and info.get("available"):
                self.update_info = info
                self._show_banner()
                if not silent:
                    self.start_update()
            elif not silent:
                if info.get("ok"):
                    messagebox.showinfo(t["updates_btn"], t["update_none"].format(v=VERSION), parent=self.root)
                else:
                    messagebox.showwarning(t["updates_btn"], t["update_error"].format(
                        e=info.get("detail") or info.get("error")), parent=self.root)

        self.bridge.run(lambda: updater.check(VERSION, SETUP_ASSET), done)

    def _show_banner(self):
        self.banner_label.configure(text=self.t["update_banner"].format(new=self.update_info["latest"]))
        self.banner.pack(fill="x", pady=(0, 14))

    def start_update(self):
        info, t = self.update_info, self.t
        if not info or self.busy:
            return
        notes = info.get("notes") or ""
        if len(notes) > 600:
            notes = notes[:600] + " …"
        if not messagebox.askyesno(t["updates_btn"], t["update_confirm"].format(new=info["latest"], notes=notes),
                                   parent=self.root):
            return
        self.busy = True
        self.banner_btn.configure(state="disabled")

        def progress(done_bytes, total):
            p = f"{done_bytes * 100 // total} %" if total else f"{done_bytes // 1048576} MB"
            self.bridge.call(self.banner_label.configure, {"text": t["update_loading"].format(p=p)})

        def done(res):
            if isinstance(res, Exception):
                self.busy = False
                self.banner_btn.configure(state="normal")
                self._show_banner()
                messagebox.showerror(t["updates_btn"], t["update_failed"].format(e=res), parent=self.root)
                return
            if IS_WINDOWS:
                # Setup still installieren lassen; /restart=1 startet die App danach wieder (siehe setup.iss)
                subprocess.Popen(
                    [res, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/restart=1"],
                    creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP, close_fds=True,
                )
            else:
                subprocess.Popen(["open", res])
            self.root.destroy()

        self.bridge.run(lambda: updater.download(info["url"], info.get("size") or 0, progress), done)

    # Deinstallation
    def uninstall(self):
        t = self.t
        if not messagebox.askyesno(t["uninstall_title"], t["uninstall_q"], icon="warning",
                                   default="no", parent=self.root):
            return
        uninstallers = sorted(glob.glob(os.path.join(APP_DIR, "unins*.exe")))
        if IS_WINDOWS and uninstallers:
            # kurz warten, bis diese App beendet ist – sonst kann das Setup die .exe nicht löschen
            cmd = f'cmd /c "ping -n 3 127.0.0.1 >nul & "{uninstallers[-1]}" /SILENT"'
            subprocess.Popen(cmd, creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS, close_fds=True)
        else:
            shutil.rmtree(CONFIG_DIR, ignore_errors=True)
        self.root.destroy()

    def close(self):
        self.root.destroy()


# ── Upload-Fenster (Rechtsklick → „Zu Paperless hochladen“) ───────────────────

class UploadWindow:
    def __init__(self, root, bridge, cfg, paths):
        self.root, self.bridge, self.cfg, self.paths = root, bridge, cfg, paths
        t = self.t
        root.title(t["title"])
        root.resizable(False, False)
        frame = tk.Frame(root, bg=BG, padx=24, pady=20)
        frame.pack(fill="both", expand=True)
        self.label = tk.Label(frame, text="", bg=BG, wraplength=380, justify="left", width=48, anchor="w")
        self.label.pack(fill="x")
        self.bar = ttk.Progressbar(frame, mode="indeterminate", length=380)
        self.bar.pack(fill="x", pady=(12, 0))
        self.results = tk.Frame(frame, bg=BG)
        self.results.pack(fill="x")
        self.btn = ttk.Button(frame, text=t["ok"], command=root.destroy)
        center(root)
        root.deiconify()
        bring_to_front(root)
        self.bar.start(12)
        self.run()

    @property
    def t(self):
        return LANG[self.cfg.get("language", "de")]

    def run(self):
        t, cfg, paths, n = self.t, dict(self.cfg), self.paths, len(self.paths)

        def work():
            out = []
            for i, p in enumerate(paths, 1):
                name = os.path.basename(p)
                msg = t["uploading_n"].format(i=i, n=n, name=name) if n > 1 else t["uploading"].format(name=name)
                self.bridge.call(self.label.configure, {"text": msg})
                ok, err = upload_file(p, cfg, t)
                out.append((ok, name, err))
            return out

        self.bridge.run(work, self.finished)

    def finished(self, res):
        t = self.t
        self.bar.stop()
        self.bar.pack_forget()
        if isinstance(res, Exception):
            res = [(False, os.path.basename(p), str(res)) for p in self.paths]
        failed = [r for r in res if not r[0]]
        if not failed:
            self.label.configure(text=t["done_ok"] if len(res) == 1 else t["done_ok_n"].format(n=len(res)),
                                 fg=OK_COLOR, font=("Segoe UI", 10, "bold"))
            self.root.after(2500, self.root.destroy)
        else:
            self.label.configure(text=t["done_fail"], fg=DANGER, font=("Segoe UI", 10, "bold"))
        for ok, name, err in res:
            tk.Label(self.results, text=t["up_ok"].format(name=name) if ok else t["up_fail"].format(name=name, error=err),
                     bg=BG, fg=OK_COLOR if ok else DANGER, anchor="w", justify="left",
                     wraplength=380).pack(fill="x", pady=(6, 0))
        self.btn.pack(anchor="e", pady=(14, 0))
        self.btn.focus_set()
        self.root.bind("<Return>", lambda _e: self.root.destroy())
        self.root.bind("<Escape>", lambda _e: self.root.destroy())


# ── Start ─────────────────────────────────────────────────────────────────────

def main():
    paths = [p for p in sys.argv[1:] if os.path.isfile(p)]
    root = make_root()
    root.withdraw()
    bridge = Bridge(root)
    try:
        cfg = ensure_config(root, bridge, load_config())
        if not cfg:
            root.destroy()
            return
        # Kontextmenü-Text immer zur eingestellten Sprache passend halten (Issue #3)
        set_context_menu_text(cfg.get("language", "de"))
        if paths:
            UploadWindow(root, bridge, cfg, paths)
        else:
            MainWindow(root, bridge, cfg)
        root.mainloop()
    except Exception as e:  # letzte Rettung: Fehler sichtbar machen statt still abzustürzen
        try:
            messagebox.showerror("Paperless Uploader", f"Fehler / Error:\n{e}")
        finally:
            try:
                root.destroy()
            except tk.TclError:
                pass


if __name__ == "__main__":
    main()
