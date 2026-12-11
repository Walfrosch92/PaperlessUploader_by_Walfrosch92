"""
Update-Prüfung über GitHub-Releases – gemeinsam für macOS und Windows.

Das Repo ist öffentlich, deshalb braucht es (anders als beim Lernomat) keinen Zugangsschlüssel.
Die installierte Version steht in bauinfo.py, das beim Bauen aus der Datei VERSION erzeugt wird.
Fehlt bauinfo.py (Start aus dem Quellcode), sind Updates aus.

Ein Release enthält:
  PaperlessUploader-Setup.exe  (Windows)
  PaperlessUploader.dmg        (macOS)
"""
import os
import re
import tempfile

import requests

REPO = "Walfrosch92/PaperlessUploader_by_Walfrosch92"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"
USER_AGENT = "PaperlessUploader-Updater"


def version_tuple(text):
    """'v1.2.0', 'V1.0_MacOS', '1.1' → (1, 2, 0), (1, 0, 0), (1, 1, 0). Leer → ()."""
    nums = [int(n) for n in re.findall(r"\d+", text or "")[:3]]
    if not nums:
        return ()
    return tuple(nums + [0] * (3 - len(nums)))


def version_text(text):
    v = version_tuple(text)
    return ".".join(str(n) for n in v) if v else (text or "")


def check(current_version, asset_name, timeout=6):
    """Fragt das neueste Release ab.

    Gibt ein dict zurück:
      ok         – False bei Fehler (dann 'error': 'dev' | 'connect' | 'http' und 'detail')
      available  – True, wenn es eine neuere Version mit passender Datei gibt
      latest     – neueste Version als Text (z. B. '1.3.0')
      notes      – Release-Text („Was ist neu?“)
      url, size  – Download-Adresse und Größe der passenden Datei
      page       – Release-Seite im Browser
    """
    if not version_tuple(current_version):
        return {"ok": False, "error": "dev", "detail": ""}
    try:
        r = requests.get(
            LATEST_URL,
            headers={"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT},
            timeout=timeout,
        )
    except Exception as e:
        return {"ok": False, "error": "connect", "detail": str(e)}
    if r.status_code != 200:
        return {"ok": False, "error": "http", "detail": str(r.status_code)}
    try:
        data = r.json()
    except ValueError:
        return {"ok": False, "error": "http", "detail": "JSON"}

    tag = data.get("tag_name") or ""
    asset = next((a for a in data.get("assets") or [] if a.get("name") == asset_name), None)
    latest = version_tuple(tag)
    return {
        "ok": True,
        "available": bool(asset and latest and latest > version_tuple(current_version)),
        "latest": version_text(tag),
        "notes": (data.get("body") or "").strip(),
        "url": (asset or {}).get("browser_download_url") or "",
        "size": int((asset or {}).get("size") or 0),
        "page": data.get("html_url") or RELEASES_PAGE,
    }


def download(url, size=0, progress=None, timeout=30):
    """Lädt die Update-Datei in den Temp-Ordner. progress(geladen, gesamt) wird laufend aufgerufen.
    Gibt den Pfad zurück, wirft eine Exception bei Fehlern."""
    folder = os.path.join(tempfile.gettempdir(), "PaperlessUploader-Update")
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, url.rsplit("/", 1)[-1] or "update.bin")
    part = target + ".part"

    with requests.get(url, headers={"User-Agent": USER_AGENT}, stream=True, timeout=timeout) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length") or size or 0)
        done = 0
        with open(part, "wb") as f:
            for chunk in r.iter_content(chunk_size=256 * 1024):
                if chunk:
                    f.write(chunk)
                    done += len(chunk)
                    if progress:
                        progress(done, total)

    if size and os.path.getsize(part) != size:
        os.remove(part)
        raise IOError("Download unvollständig / download incomplete")
    os.replace(part, target)
    return target
