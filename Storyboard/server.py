#!/usr/bin/env python3
"""Storyboard Hub local server. Python 3 standard library only.

Serves hub.html, lists/creates projects under projects/<name>/, reads/writes the
tab JSON files listed in each project's config.json (comment cards go to a separate
<tab>.comments.json that AIs never read), and exits ~2-3 s after the
last browser tab closes (heartbeat + /shutdown beacon).

    python3 server.py [--port 8000] [--no-browser]
"""
import argparse
import io
import json
import os
import re
import shutil
import sys
import threading
import time
import urllib.request
import webbrowser
import zipfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECTS = os.path.join(ROOT, "projects")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _.\-]{0,63}$")
DEFAULT_TABS = [
    {"id": 1, "label": "Claude", "role": "AI", "color": "#ff9e64", "file": "claude.json"},
    {"id": 2, "label": "Gemini", "role": "AI", "color": "#7aa2f7", "file": "gemini.json"},
    {"id": 3, "label": "Codex", "role": "AI", "color": "#9ece6a", "file": "codex.json"},
    {"id": 4, "label": "Collab", "role": "Notes & Changelog", "color": "#bb9af7", "file": "collab.json"},
]
TAB_COLORS = ["#ff9e64", "#7aa2f7", "#9ece6a", "#7dcfff", "#e0af68", "#bb9af7", "#73daca", "#ff007c", "#2ac3de", "#fca7ea"]
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
# Comments (AI comments, wire comments, comment boxes) are for people only: the board keeps them in
# <tab>.comments.json next to the tab file, so an AI reading its tab file never pays for them.
CM_TYPES = {"aicomment", "comment", "cbox"}
# what the project is (config.json "type"; missing = game): picks the New-category suggestions, and AIs adapt to it
PROJECT_TYPES = ("game", "website", "video", "room", "realestate", "business", "shopping", "career", "homework", "story", "book", "other")
MAX_UPLOAD = 200 * 2**20  # 200 MB
MAX_UPDATE = 60 * 2**20   # the biggest update zip the board will download
_upd = {"url": "", "raw": b"", "t": 0.0}


def fetch_update_zip():
    """Settings > Check for an update > Download and install: fetch the zip named by "zip" in OUR OWN version.json
    (https only, never an address taken from a request). Runs only when the user presses that button. The bytes are kept
    for 10 minutes so the "what would change" check and the install that follows share one download."""
    try:
        with open(os.path.join(ROOT, "version.json"), encoding="utf-8") as fh:
            url = json.load(fh).get("zip")
    except (OSError, ValueError, AttributeError):
        url = None
    if not isinstance(url, str) or not url.startswith("https://"):
        raise OSError("This copy does not say where to download updates from. Download the newer zip yourself and "
                      "use Choose the zip.")
    if _upd["url"] == url and time.time() - _upd["t"] < 600:
        return _upd["raw"]
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "StoryboardHub-updater"})
        with urllib.request.urlopen(req, timeout=45) as r:
            if not r.geturl().startswith("https://"):
                raise OSError("the download address is not a secure one")
            raw = r.read(MAX_UPDATE + 1)
    except Exception as e:
        raise OSError("The download did not work (%s). Check the internet connection, or download the newer zip "
                      "yourself and use Choose the zip." % e)
    if len(raw) > MAX_UPDATE:
        raise OSError("The download is far bigger than a Storyboard Hub should be. Nothing was changed.")
    _upd.update(url=url, raw=raw, t=time.time())
    return raw
# "linked" media: a card's media may be an absolute path to the original file, served only from the folders the user listed in
# the project's config.json "linkRoots" (Settings > Linked folders). LINK_EXT adds the side files a .gltf/.obj may load.
MAX_WALK = 200000
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".mp3", ".wav", ".ogg", ".mp4", ".webm", ".glb", ".gltf", ".fbx", ".obj", ".stl", ".ply")

LINK_EXT = MEDIA_EXT + (".bin", ".mtl", ".tga", ".ktx2", ".dds", ".bmp", ".tif", ".tiff")
# writing: a card may link a text file, and the board shows it as a readable page (GET /api/p/<p>/text). Read-only.
TEXT_EXT = (".md", ".txt", ".docx")
MAX_TEXT = 4 * 2**20   # bytes of text the board will read from one file
HEAD_CHARS = 1500      # how much of it a card shows before it is opened

STARTUP_GRACE = 60.0   # exit if no browser ever connects
VISIBLE_TIMEOUT = 2.5  # seconds without a heartbeat from a visible tab
HIDDEN_TIMEOUT = 12 * 3600.0  # a background tab can be frozen or put to sleep by the browser for hours: keep serving it
CLOSE_GRACE = 1.5      # after a /shutdown beacon, wait this long for a reload

lock = threading.Lock()
write_lock = threading.Lock()
clients = {}           # cid -> (last_beat, hidden)
closed = set()         # cids that sent /shutdown (ignore stray beats)
state = {"ever": False, "close_at": None}
started = time.time()


def project_dir(name):
    name = unquote(name)
    if not NAME_RE.match(name) or ".." in name:
        return None
    d = os.path.join(PROJECTS, name)
    return d if os.path.isfile(os.path.join(d, "config.json")) else None


def read_config(pdir):
    try:
        with open(os.path.join(pdir, "config.json"), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def tab_files(pdir):
    return {t["file"] for t in read_config(pdir).get("tabs", []) if isinstance(t.get("file"), str)}


def tab_path(pdir, name):
    name = unquote(name)
    if name not in tab_files(pdir) or os.path.basename(name) != name or not name.endswith(".json"):
        return None
    return os.path.join(pdir, name)


def project_names():
    try:
        return sorted(n for n in os.listdir(PROJECTS) if project_dir(n))
    except OSError:
        return []


def project_summary(name):
    pdir = project_dir(name)
    cfg = read_config(pdir)
    s = {"name": name, "title": cfg.get("title") or name, "tabs": len(cfg.get("tabs", [])), "type": cfg.get("type") or "game",
         "nodes": 0, "approved": 0, "unread": 0, "rejected": 0, "completed": 0}
    for f in tab_files(pdir):
        try:
            with open(os.path.join(pdir, f), encoding="utf-8") as fh:
                nodes = json.load(fh).get("nodes", [])
        except Exception:
            continue
        for n in nodes if isinstance(nodes, list) else []:
            if not isinstance(n, dict) or n.get("type") in CM_TYPES:
                continue
            s["nodes"] += 1
            st = n.get("status")
            s["approved"] += st == "approved"
            s["rejected"] += st == "rejected"
            s["unread"] += n.get("type") == "prompt" and st == "unread"
            s["completed"] += n.get("type") == "prompt" and st == "completed"
    return s


def link_roots(pdir):
    """The project's linked folders (config.json "linkRoots"), as real absolute paths that exist."""
    out = []
    for r in read_config(pdir).get("linkRoots") or []:
        if isinstance(r, str) and os.path.isabs(r) and os.path.isdir(r):
            out.append(os.path.realpath(r))
    return out


def linked_file(pdir, path):
    """Real path of a linked media file, or (None, code): 403 outside every linked folder / wrong type, 404 missing."""
    if not path or not os.path.isabs(path) or not path.lower().endswith(LINK_EXT + TEXT_EXT):
        return None, 403
    full = os.path.realpath(path)
    for root in link_roots(pdir):
        try:
            inside = os.path.commonpath([full, root]) == root
        except ValueError:
            inside = False
        if inside:
            return (full, 200) if os.path.isfile(full) else (None, 404)
    return None, 403


def read_text(full):
    """The words of a text file a card links to: .md/.txt as they are, .docx as its paragraphs (headings marked "# ").
    Never writes. Raises when the file cannot be read as text."""
    if full.lower().endswith(".docx"):
        import xml.etree.ElementTree as ET
        w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        with zipfile.ZipFile(full) as z:
            info = z.getinfo("word/document.xml")
            if info.file_size > MAX_TEXT * 16:
                raise ValueError("too big")
            root = ET.fromstring(z.read(info))
        out = []
        for p in root.iter(w + "p"):
            style = p.find(w + "pPr/" + w + "pStyle")
            style = (style.get(w + "val") or "") if style is not None else ""
            parts = []
            for el in p.iter():
                if el.tag == w + "t":
                    parts.append(el.text or "")
                elif el.tag == w + "tab":
                    parts.append("\t")
                elif el.tag in (w + "br", w + "cr"):
                    parts.append("\n")
            line = "".join(parts).strip()
            if line:
                out.append("# " + line if re.match(r"(?i)(heading|title)", style) else line)
        return "\n\n".join(out)[:MAX_TEXT]
    with open(full, "rb") as fh:
        raw = fh.read(MAX_TEXT + 1)
    cut = len(raw) > MAX_TEXT
    raw = raw[:MAX_TEXT]
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    try:
        return raw.decode("utf-8-sig", "ignore" if cut else "strict")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def link_match(pdir, name, size):
    """A file in the linked folders with this exact name and size (the browser's file picker gives no path), or None."""
    name = os.path.normcase(os.path.basename(name or ""))
    if not name.endswith(MEDIA_EXT + TEXT_EXT):
        return None
    seen = 0
    for root in link_roots(pdir):
        for base, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            seen += len(names)
            for n in names:
                if os.path.normcase(n) == name:
                    f = os.path.join(base, n)
                    try:
                        if os.path.getsize(f) == size:
                            return f.replace(os.sep, "/")
                    except OSError:
                        pass
            if seen > MAX_WALK:
                return None
    return None


def write_config(pdir, cfg):
    atomic_write(os.path.join(pdir, "config.json"), json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")


KEEP_BACKUPS = 3  # the newest plus the two before it; each new backup pushes the oldest out
BACKUP_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{6}\.zip$")


def list_backups(pdir):
    """This project's backups, newest first: [{name, size}]. They live in <project>/.backups."""
    d = os.path.join(pdir, ".backups")
    try:
        names = sorted((n for n in os.listdir(d) if BACKUP_RE.match(n)), reverse=True)
    except OSError:
        return []
    out = []
    for n in names:
        try:
            out.append({"name": n, "size": os.path.getsize(os.path.join(d, n))})
        except OSError:
            pass
    return out


def make_backup(pdir, protect=None):
    """One zip of the board's own files: config.json plus every tab and comments file. Pictures, models and
    other media are left out (they are not what a bad edit breaks, and they would make every copy huge).
    Only the newest KEEP_BACKUPS stay; `protect` names one that must survive this clean-up."""
    d = os.path.join(pdir, ".backups")
    os.makedirs(d, exist_ok=True)
    name = time.strftime("%Y-%m-%d %H%M%S") + ".zip"
    tmp = os.path.join(d, name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for fn in sorted(os.listdir(pdir)):
            if fn.endswith(".json") and os.path.isfile(os.path.join(pdir, fn)):
                z.write(os.path.join(pdir, fn), fn)
    os.replace(tmp, os.path.join(d, name))
    extra = [b["name"] for b in list_backups(pdir) if b["name"] != protect][KEEP_BACKUPS - (1 if protect else 0):]
    for old in extra:
        try:
            os.remove(os.path.join(d, old))
        except OSError:
            pass
    return name


def restore_backup(pdir, name):
    """Put a backup's files back over the project's. The board as it is right now is backed up first, so a
    restore can itself be undone. Returns an error message, or None when done."""
    if not isinstance(name, str) or not BACKUP_RE.match(name):
        return "unknown backup"
    src = os.path.join(pdir, ".backups", name)
    if not os.path.isfile(src):
        return "unknown backup"
    try:
        with zipfile.ZipFile(src) as z:
            names = [m for m in z.namelist() if m.endswith(".json") and os.path.basename(m) == m and not m.startswith(".")]
            if "config.json" not in names:
                return "that backup has no config.json"
            files = {m: z.read(m).decode("utf-8") for m in names}
        for text in files.values():
            json.loads(text)
    except (OSError, zipfile.BadZipFile, ValueError) as e:
        return "that backup could not be read: " + str(e)
    make_backup(pdir, protect=name)
    for fn, text in files.items():
        atomic_write(os.path.join(pdir, fn), text)
    return None


def tab_rank(t):
    """Tab order: the AIs first, then Collab, then teammates' own tabs (older projects), then Members."""
    k, lb = t.get("kind"), str(t.get("label") or "").strip().lower()
    return 1 if k == "collab" or lb == "collab" else 3 if k == "members" or lb == "members" else 2 if k == "teammate" else 0


def orphan_tabs(pdir, existing):
    """Tab files a removed tab left in the project folder: {file name: (its tabId or None, how many cards it holds)}."""
    used, out = {t.get("file") for t in existing if isinstance(t, dict)}, {}
    try:
        names = os.listdir(pdir)
    except OSError:
        return out
    for fn in names:
        if not fn.endswith(".json") or fn == "config.json" or fn.endswith(".comments.json") or fn in used:
            continue
        try:
            with open(os.path.join(pdir, fn), encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and isinstance(d.get("nodes"), list):
            tid = d.get("tabId")
            out[fn] = (tid if isinstance(tid, int) and not isinstance(tid, bool) and tid > 0 else None, len(d["nodes"]))
    return out


def make_tabs(pdir, wanted, existing, restored=None):
    """Tab entries for the requested [{label, role, color, kind}] after the existing ones: next free ids,
    safe unique file names, a palette color when none is given. An AI that was removed earlier left its file
    behind: adding it again re-attaches that file (and its old tab id when free) instead of starting an empty
    "-2" one; `restored` (a dict, if given) gets {tab id: card count} for those. Ids are never reused."""
    tabs, used = [], {t.get("file") for t in existing}
    orphans = orphan_tabs(pdir, existing)
    taken = {t.get("id") for t in existing if isinstance(t.get("id"), int)}
    nid = max(list(taken) + [o[0] for o in orphans.values() if o[0]] + [0])
    for w in wanted if isinstance(wanted, list) else []:
        if not isinstance(w, dict):
            continue
        label = re.sub(r"[\x00-\x1f<>]+", "", str(w.get("label") or "")).strip()[:40]
        if not label:
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")[:40] or "tab"
        fn, i, back = slug + ".json", 1, None
        if fn in orphans and fn not in used:
            back = orphans[fn]
        else:
            while fn in used or os.path.exists(os.path.join(pdir, fn)):
                i += 1
                fn = f"{slug}-{i}.json"
        used.add(fn)
        if back and back[0] and back[0] not in taken:
            tid = back[0]
        else:
            nid += 1
            tid = nid
        taken.add(tid)
        if back and isinstance(restored, dict):
            restored[tid] = back[1]
        color = w.get("color") if isinstance(w.get("color"), str) and HEX_RE.match(w["color"]) else TAB_COLORS[(tid - 1) % len(TAB_COLORS)]
        t = {"id": tid, "label": label, "role": str(w.get("role") or "")[:40], "color": color, "file": fn}
        if w.get("kind") in ("ai", "collab", "teammate", "members"):
            t["kind"] = w["kind"]
        tabs.append(t)
    return tabs


def create_project(name, tabs=None, board_writer=False, ptype=None, adlib=False, listen=False, demo=False):
    name = (name or "").strip()
    if not NAME_RE.match(name) or ".." in name:
        return None, "Use letters, numbers, spaces, - _ . (max 64 chars)."
    d = os.path.join(PROJECTS, name)
    if os.path.exists(d):
        return None, "A project with that name already exists."
    os.makedirs(os.path.join(d, "assets"))
    made = make_tabs(d, tabs, []) if tabs else []
    cfg = {"title": name, "tabs": made or DEFAULT_TABS}
    if ptype in PROJECT_TYPES:
        cfg["type"] = ptype
    if board_writer is True or board_writer in ("own", "ask"):  # sub-agent orchestration on (see the settings handler)
        cfg["boardWriter"] = board_writer
    if adlib and cfg.get("type") in ("book", "story", "homework"):
        cfg["adlib"] = True
    if listen:  # Listen mode: the AI waits with listen.py instead of being told "check the hub" each time
        cfg["listen"] = True
    if demo:  # made by the board's own "Try the demo": the only kind of project the board may delete (see /remove?purge=1)
        cfg["demo"] = True
    write_config(d, cfg)
    return name, None


def comments_path(tab_file_path):
    return tab_file_path[:-len(".json")] + ".comments.json"


def read_json(path):
    """Parsed JSON, None if the file is missing; raises on invalid JSON."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def load_tab(p):
    """The tab file merged with its comments file (the board shows both). in_tab: comment cards an AI
    wrote into the tab file itself, which the board moves out on its next save."""
    data = read_json(p)
    cm = read_json(comments_path(p))
    in_tab = isinstance(data, dict) and any(isinstance(n, dict) and n.get("type") in CM_TYPES for n in data.get("nodes") or [])
    if isinstance(cm, dict) and (cm.get("nodes") or cm.get("edges")):
        if not isinstance(data, dict):
            data = {"nodes": [], "edges": []}
        for k in ("nodes", "edges"):
            if not isinstance(data.get(k), list):
                data[k] = []
            data[k] += [x for x in cm.get(k) or [] if isinstance(x, dict)]
    return data, in_tab


def save_tab(p, data):
    """Split what the board sends: comment cards (and wires touching them) go to <tab>.comments.json,
    everything else to the tab file the AI reads."""
    nodes = [n for n in data.get("nodes", []) if isinstance(n, dict)]
    cm_ids = {n.get("id") for n in nodes if n.get("type") in CM_TYPES}
    edges = [e for e in data.get("edges") or [] if isinstance(e, dict)]
    cm_edges = [e for e in edges if e.get("from") in cm_ids or e.get("to") in cm_ids]
    tab = dict(data)
    tab["nodes"] = [n for n in nodes if n.get("id") not in cm_ids]
    tab["edges"] = [e for e in edges if not (e.get("from") in cm_ids or e.get("to") in cm_ids)]
    atomic_write(p, dump(tab))
    cp = comments_path(p)
    if cm_ids:
        atomic_write(cp, dump({"nodes": [n for n in nodes if n.get("id") in cm_ids], "edges": cm_edges}))
    elif os.path.exists(cp):
        try:
            os.remove(cp)
        except OSError:
            pass


def asset_files(pdir):
    """Media files under <project>/assets/ as project-relative paths (assets/x.png)."""
    files = []
    for base, _, names in os.walk(os.path.join(pdir, "assets")):
        for n in names:
            if n.lower().endswith(MEDIA_EXT):
                files.append(os.path.relpath(os.path.join(base, n), pdir).replace(os.sep, "/"))
    return sorted(files)


def unused_assets(pdir):
    """Media files in assets/ that no node on any tab mentions. None if a data file can't be read
    (then nobody can be sure what is used, so nothing may be deleted)."""
    texts = []
    for f in os.listdir(pdir):
        # comments never carry media, so <tab>.comments.json files are not part of the scan
        if not f.endswith(".json") or f.endswith(".comments.json") or not os.path.isfile(os.path.join(pdir, f)):
            continue
        try:
            with open(os.path.join(pdir, f), encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception:
            return None
        nodes = data.get("nodes", []) if isinstance(data, dict) else []
        for n in nodes if isinstance(nodes, list) else []:
            if isinstance(n, dict):
                texts += [v for v in n.values() if isinstance(v, str)]
    blob = "\n".join(texts).replace("\\", "/").lower()
    blob += "\n" + unquote(blob)
    files, sizes, size = [], {}, 0
    for rel in asset_files(pdir):
        if rel.lower() not in blob:
            files.append(rel)
            try:
                sizes[rel] = os.path.getsize(os.path.join(pdir, rel))
                size += sizes[rel]
            except OSError:
                pass
    return {"files": files, "sizes": sizes, "bytes": size}


def delete_unused(pdir, wanted):
    """Delete the requested files, but only those still unused and really inside <project>/assets/."""
    res = unused_assets(pdir)
    if res is None:
        return None
    adir = os.path.realpath(os.path.join(pdir, "assets"))
    deleted = []
    for rel in sorted(set(res["files"]) & {w for w in wanted if isinstance(w, str)}):
        raw = os.path.join(pdir, *rel.split("/"))
        full = os.path.realpath(raw)
        try:
            inside = os.path.commonpath([full, adir]) == adir and full != adir
        except ValueError:
            inside = False
        if not inside or os.path.islink(raw) or not os.path.isfile(full):
            continue
        try:
            os.remove(full)
            deleted.append(rel)
        except OSError:
            pass
    return deleted


def mtime(path):
    try:
        return str(os.stat(path).st_mtime_ns)
    except OSError:
        return "0"


def dump(data):
    """Compact, diff-friendly JSON: one node/edge per line."""
    parts = []
    for k, v in data.items():
        key = json.dumps(k)
        if isinstance(v, list) and v:
            rows = ",\n    ".join(json.dumps(i, ensure_ascii=False) for i in v)
            parts.append(f"  {key}: [\n    {rows}\n  ]")
        else:
            parts.append(f"  {key}: {json.dumps(v, ensure_ascii=False)}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    for attempt in range(10):  # Windows / cloud-sync clients can briefly lock files
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.1 * (attempt + 1))
    os.replace(tmp, path)


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html", ".js": "text/javascript", ".json": "application/json",
        ".css": "text/css", ".svg": "image/svg+xml", ".webp": "image/webp", ".gif": "image/gif",
        ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".mp3": "audio/mpeg",
        ".wav": "audio/wav", ".ogg": "audio/ogg", ".mp4": "video/mp4", ".webm": "video/webm",
        ".glb": "model/gltf-binary", ".gltf": "model/gltf+json", ".fbx": "application/octet-stream",
        ".obj": "text/plain", ".stl": "model/stl", ".ply": "application/octet-stream",
    }

    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):  # silent (pythonw has no console)
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def upload(self, pdir, name):
        """Save a picked media file into <project>/assets/ and return its relative path."""
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_UPLOAD:
            return self.send_json({"error": f"file must be 1 byte to {MAX_UPLOAD // 2**20} MB"}, 400)
        base, ext = os.path.splitext(os.path.basename(name.replace("\\", "/")))
        base = re.sub(r"[^A-Za-z0-9_.\-]+", "_", base).strip("._")[:60] or "file"
        ext = ext.lower()
        if not ext.endswith(MEDIA_EXT + TEXT_EXT) or ext == "":
            self.read_body()
            return self.send_json({"error": "unsupported file type"}, 400)
        data = self.rfile.read(n)
        adir = os.path.join(pdir, "assets")
        os.makedirs(adir, exist_ok=True)
        with write_lock:
            fn, i = base + ext, 1
            while os.path.exists(os.path.join(adir, fn)):
                i += 1
                fn = f"{base}_{i}{ext}"
            with open(os.path.join(adir, fn), "wb") as f:
                f.write(data)
        return self.send_json({"path": "assets/" + fn})

    def send_text(self, pdir, path, head):
        """A card's writing as plain text: `path` is the card's media (a linked absolute path, or assets/...)."""
        path = (path or "").replace("\\", "/")
        if not path.lower().endswith(TEXT_EXT):
            return self.send_json({"error": "the board shows .md, .txt and .docx files as text"}, 400)
        if os.path.isabs(path) or re.match(r"^[A-Za-z]:/", path):
            full, code = linked_file(pdir, path)
        else:
            base = os.path.realpath(pdir)
            full = os.path.realpath(os.path.join(base, *path.split("/")))
            try:
                ok = os.path.commonpath([full, base]) == base
            except ValueError:
                ok = False
            full, code = (full, 200) if ok and os.path.isfile(full) else (None, 404 if ok else 403)
        if not full:
            return self.send_json({"error": "file not found" if code == 404 else "not inside a linked folder (Settings > Linked folders)"}, code)
        try:
            text = read_text(full)
        except Exception:
            return self.send_json({"error": "this file could not be read as text"}, 422)
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        words = len(text.split())
        if head:
            return self.send_json({"text": text[:HEAD_CHARS], "words": words, "more": len(text) > HEAD_CHARS})
        return self.send_json({"text": text, "words": words})

    def send_linked(self, pdir, path):
        if re.match(r"^/[A-Za-z]:/", path):  # /C:/... from the URL -> C:/...
            path = path[1:]
        full, code = linked_file(pdir, path)
        if not full:
            return self.send_json({"error": "file not found" if code == 404 else "not inside a linked folder (Settings > Linked folders)"}, code)
        try:
            size = os.path.getsize(full)
            f = open(full, "rb")
        except OSError:
            return self.send_json({"error": "file not found"}, 404)
        with f:
            self.send_response(200)
            self.send_header("Content-Type", self.guess_type(full))
            self.send_header("Content-Length", str(size))
            self.end_headers()
            try:
                while True:
                    chunk = f.read(1 << 20)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def blocked(self, write=False):
        """Local-only guard: refuse requests from other websites or other hostnames.

        Host must be localhost/127.0.0.1 on our own port (stops DNS-rebinding tricks);
        writes must come from our own page (Origin / Sec-Fetch-Site), so a website open
        in another tab cannot post to the board.
        """
        port = self.server.server_address[1]
        ok_hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}
        bad = (self.headers.get("Host") or "").lower() not in ok_hosts
        origin = self.headers.get("Origin")
        if origin and origin.lower() not in {"http://" + h for h in ok_hosts}:
            bad = True
        if write and (self.headers.get("Sec-Fetch-Site") or "same-origin") not in ("same-origin", "none"):
            bad = True
        if bad:
            self.send_response(403)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Forbidden: Storyboard Hub only answers its own page on this computer.")
        return bad

    def do_HEAD(self):
        if self.blocked():
            return
        return super().do_HEAD()

    def do_GET(self):
        if self.blocked():
            return
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if u.path == "/":
            self.send_response(302)
            self.send_header("Location", "/hub.html")
            self.end_headers()
            return
        if u.path == "/api/ping":
            try:
                with open(os.path.join(ROOT, "version.json"), encoding="utf-8") as f:
                    ver = json.load(f).get("version")
            except (OSError, ValueError, AttributeError):
                ver = None
            return self.send_json({"app": "storyboard-hub", "version": ver})
        if u.path == "/api/projects":  # dir/sep: this install's real paths, for the AI setup prompts
            return self.send_json({"projects": [project_summary(n) for n in project_names()], "dir": ROOT, "sep": os.sep})
        pdir, rest = self.project_route(u.path)
        if pdir and rest.startswith("linked/"):  # /api/p/<p>/linked/<absolute path, one encoded segment per folder>
            return self.send_linked(pdir, unquote(rest[len("linked/"):]))
        if pdir and rest == "text":  # a card's linked writing; ?head=1 = only the opening, for the card itself
            return self.send_text(pdir, q.get("path", [""])[0], q.get("head", [""])[0] == "1")
        if pdir and rest == "linkmatch":
            try:
                size = int(q.get("size", ["-1"])[0])
            except ValueError:
                size = -1
            return self.send_json({"path": link_match(pdir, q.get("name", [""])[0], size)})
        if pdir and rest == "assets":
            return self.send_json({"files": asset_files(pdir)})
        if pdir and rest == "backups":  # the backup button's copies, newest first
            return self.send_json({"backups": list_backups(pdir), "keep": KEEP_BACKUPS})
        if pdir and rest == "unused":  # Settings > Cleanup: list asset files no card uses
            res = unused_assets(pdir)
            return self.send_json(res if res is not None else {"error": "a data file could not be read; fix it first"}, 200 if res is not None else 422)
        if pdir and rest.startswith("tab/"):
            p = tab_path(pdir, rest[4:])
            if not p:
                return self.send_json({"error": "unknown tab file"}, 404)
            try:
                data, in_tab = load_tab(p)
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                return self.send_json({"error": f"invalid JSON in {os.path.basename(p)} or its comments file: {e}"}, 422)
            return self.send_json({"data": data, "mtime": mtime(p), "cmInTab": in_tab})
        if u.path.startswith("/api/"):
            return self.send_json({"error": "unknown project or endpoint"}, 404)
        return super().do_GET()

    def project_route(self, path):
        """/api/p/<project>/<rest> -> (project_dir or None, rest)"""
        if not path.startswith("/api/p/"):
            return None, ""
        name, _, rest = path[len("/api/p/"):].partition("/")
        return project_dir(name), rest

    def do_POST(self):
        if self.blocked(write=True):
            return
        u = urlparse(self.path)
        q = parse_qs(u.query)
        cid = q.get("cid", [""])[0]
        if u.path == "/api/heartbeat":
            with lock:
                if cid and cid not in closed:
                    clients[cid] = (time.time(), q.get("hidden", ["0"])[0] == "1")
                    state["ever"] = True
                    state["close_at"] = None
            mt, listening, now = {}, [], time.time()
            for name in project_names():
                pdir = project_dir(name)
                for f in tab_files(pdir):
                    mt[f"{name}/{f}"] = mtime(os.path.join(pdir, f))
                    try:  # listen.py touches this marker every few seconds while an AI waits on that tab
                        if now - os.path.getmtime(os.path.join(pdir, ".listen-" + os.path.splitext(f)[0])) < 12:
                            listening.append(f"{name}/{f}")
                    except OSError:
                        pass
                # an agent touches <project>/.refresh when it has finished, so open boards reload once
                mt[f"{name}/.refresh"] = mtime(os.path.join(pdir, ".refresh"))
            return self.send_json({"mtimes": mt, "listening": listening})
        if u.path == "/api/update":
            # Settings > Update. The zip is either one the user picked (the request body) or, with ?get=1 ("Download and
            # install"), the one our own version.json names. update.py does the work and never writes inside projects/.
            # ?dry=1 only reports what would change.
            if q.get("get", [""])[0] == "1":
                self.read_body()
                try:
                    raw = fetch_update_zip()
                except OSError as e:
                    return self.send_json({"error": str(e)}, 502)
            else:
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0 or n > MAX_UPLOAD:
                    return self.send_json({"error": f"the zip must be 1 byte to {MAX_UPLOAD // 2**20} MB"}, 400)
                raw = self.rfile.read(n)
            try:
                import update
            except ImportError:
                return self.send_json({"error": "update.py is missing from the Storyboard folder"}, 500)
            try:
                with write_lock:
                    rep = update.apply(io.BytesIO(raw), ROOT, dry=q.get("dry", [""])[0] == "1",
                                       allow_older=q.get("older", [""])[0] == "1")
            except update.UpdateError as e:
                return self.send_json({"error": str(e)}, 400)
            if rep["applied"]:
                # this process still runs the old code: stop, so the next start is the new version all the way through
                threading.Timer(1.2, os._exit, [0]).start()
            keys = ("from", "to", "older", "changed", "new", "same", "applied", "safety", "projects", "untouched")
            return self.send_json({k: rep.get(k) for k in keys})
        if u.path == "/api/projects":
            try:
                body = json.loads(self.read_body() or b"{}")
            except json.JSONDecodeError:
                body = {}
            body = body if isinstance(body, dict) else {}
            with write_lock:
                name, err = create_project(body.get("name"), body.get("tabs"), body.get("boardWriter"), body.get("type"), body.get("adlib") is True, body.get("listen") is True, body.get("demo") is True)
            if not name:
                return self.send_json({"error": err}, 400)
            return self.send_json({"name": name, "config": read_config(project_dir(name))})
        if u.path == "/shutdown":
            self.read_body()
            with lock:
                clients.pop(cid, None)
                closed.add(cid)
                if not clients:
                    state["close_at"] = time.time() + CLOSE_GRACE
            return self.send_json({"ok": True})
        pdir, rest = self.project_route(u.path)
        if pdir and rest == "cleanup":  # delete files the user confirmed (re-checked here: unused + inside assets/)
            try:
                body = json.loads(self.read_body() or b"{}")
            except json.JSONDecodeError:
                body = {}
            files = body.get("files") if isinstance(body, dict) else None
            if not isinstance(files, list):
                return self.send_json({"error": "expected {files:[...]}"}, 400)
            with write_lock:
                deleted = delete_unused(pdir, files)
            if deleted is None:
                return self.send_json({"error": "a data file could not be read; fix it first"}, 422)
            return self.send_json({"deleted": deleted})
        if pdir and rest == "untab":  # remove an AI's tab from the project; its data file stays on disk untouched
            try:
                body = json.loads(self.read_body() or b"{}")
            except json.JSONDecodeError:
                body = {}
            tid = body.get("id") if isinstance(body, dict) else None
            with write_lock:
                cfg = read_config(pdir)
                tabs = cfg.get("tabs")
                if not isinstance(tabs, list):
                    return self.send_json({"error": "config.json could not be read"}, 422)
                keep = [t for t in tabs if not (isinstance(t, dict) and t.get("id") == tid)]
                if len(keep) == len(tabs):
                    return self.send_json({"error": "no tab with that id"}, 404)
                if not keep:
                    return self.send_json({"error": "a project needs at least one tab"}, 400)
                cfg["tabs"] = keep
                write_config(pdir, cfg)
            return self.send_json({"config": cfg})
        if pdir and rest in ("backup", "restore"):  # the backup button; Settings > Restore a backup
            try:
                body = json.loads(self.read_body() or b"{}")
            except json.JSONDecodeError:
                body = {}
            with write_lock:
                try:
                    if rest == "backup":
                        made = make_backup(pdir)
                    else:
                        err = restore_backup(pdir, body.get("name") if isinstance(body, dict) else None)
                        if err:
                            return self.send_json({"error": err}, 400)
                        made = None
                except OSError as e:
                    return self.send_json({"error": "could not write the backup: " + str(e)}, 500)
            return self.send_json({"ok": True, "made": made, "backups": list_backups(pdir), "keep": KEEP_BACKUPS})
        if pdir and rest == "remove":  # take the project off the board: its folder moves to projects/.removed, nothing is deleted
            try:
                body = json.loads(self.read_body() or b"{}")
            except json.JSONDecodeError:
                body = {}
            name = os.path.basename(os.path.normpath(pdir))
            if not isinstance(body, dict) or not isinstance(body.get("confirm"), str) or body["confirm"].lower() != name.lower():
                return self.send_json({"error": "expected {confirm: the project's name}"}, 400)
            # The demo cleans up after itself: a project the board made for "Try the demo" (config "demo": true) is
            # deleted outright when the demo ends. Every other project only ever moves to projects/.removed.
            if q.get("purge") == ["1"] and (read_config(pdir) or {}).get("demo") is True:
                with write_lock:
                    try:
                        shutil.rmtree(pdir)
                    except OSError as e:
                        return self.send_json({"error": "could not delete the demo folder: " + str(e)}, 409)
                return self.send_json({"removed": name, "purged": True})
            bin_dir = os.path.join(PROJECTS, ".removed")
            kept = name + " " + time.strftime("%Y-%m-%d %H%M%S")
            with write_lock:
                try:
                    os.makedirs(bin_dir, exist_ok=True)
                    os.rename(pdir, os.path.join(bin_dir, kept))
                except OSError as e:
                    return self.send_json({"error": "could not move the folder (close any program using its files): " + str(e)}, 409)
            return self.send_json({"removed": name, "kept": kept})
        if pdir and rest == "rename":  # rename the project: its folder and config "title"
            try:
                body = json.loads(self.read_body() or b"{}")
            except json.JSONDecodeError:
                body = {}
            new = (body.get("name") if isinstance(body, dict) else None) or ""
            new = " ".join(new.split()) if isinstance(new, str) else ""
            if not NAME_RE.match(new) or ".." in new:
                return self.send_json({"error": "use letters, numbers, spaces, _ . - only (start with a letter or number, max 64)"}, 400)
            nd = os.path.join(PROJECTS, new)
            same = os.path.normcase(nd) == os.path.normcase(pdir)
            if not same and os.path.exists(nd):
                return self.send_json({"error": "a project called " + new + " already exists"}, 409)
            with write_lock:
                try:
                    if same:  # only the capitals change: go through a temporary name (Windows folders ignore case)
                        tmp = pdir + ".renaming"
                        os.rename(pdir, tmp)
                        os.rename(tmp, nd)
                    else:
                        os.rename(pdir, nd)
                except OSError as e:
                    return self.send_json({"error": "could not rename the folder (close any program using its files): " + str(e)}, 409)
                cfg = read_config(nd)
                if isinstance(cfg.get("tabs"), list):
                    cfg["title"] = new
                    write_config(nd, cfg)
            return self.send_json({"name": new, "config": read_config(nd)})
        if pdir and rest == "upload":
            return self.upload(pdir, q.get("name", [""])[0])
        if pdir and rest in ("tabs", "settings"):
            try:
                body = json.loads(self.read_body() or b"{}")
            except json.JSONDecodeError:
                body = {}
            body = body if isinstance(body, dict) else {}
            with write_lock:
                cfg = read_config(pdir)
                if not isinstance(cfg.get("tabs"), list):
                    return self.send_json({"error": "config.json could not be read"}, 422)
                restored = {}
                if rest == "tabs":  # Settings > Add an AI: append tabs to the open project
                    made = make_tabs(pdir, body.get("tabs"), cfg["tabs"], restored)
                    if not made:
                        return self.send_json({"error": "expected {tabs:[{label}]}"}, 400)
                    cfg["tabs"] += made
                    cfg["tabs"].sort(key=tab_rank)  # stable: an AI added later still lands before Collab and Members
                else:  # project settings AIs must be able to read (config.json): boardWriter and the project type
                    bw, pt, lr, ad, ls = body.get("boardWriter"), body.get("type"), body.get("linkRoots"), body.get("adlib"), body.get("listen")
                    if not (isinstance(bw, bool) or bw in ("own", "ask")) and pt not in PROJECT_TYPES and not isinstance(lr, list) and not isinstance(ad, bool) and not isinstance(ls, bool):
                        return self.send_json({"error": "expected {boardWriter:true|\"own\"|\"ask\"|false}, {type:" + "|".join(PROJECT_TYPES) + "}, {adlib:true|false}, {listen:true|false} or {linkRoots:[...]}"}, 400)
                    if ls is True:
                        cfg["listen"] = True
                    elif ls is False:
                        cfg.pop("listen", None)
                    if ad is True:
                        cfg["adlib"] = True
                    elif ad is False:
                        cfg.pop("adlib", None)
                    if isinstance(lr, list):  # linked folders: absolute paths of existing folders, no duplicates
                        roots, bad = [], []
                        for r in lr:
                            r = r.strip() if isinstance(r, str) else ""
                            if not r or not os.path.isabs(r) or not os.path.isdir(r):
                                bad.append(r or "(empty)")
                            elif os.path.normcase(os.path.normpath(r)) not in [os.path.normcase(x) for x in roots]:
                                roots.append(os.path.normpath(r))
                        if bad:
                            return self.send_json({"error": "not an existing folder (use a full path): " + ", ".join(bad)}, 400)
                        if roots:
                            cfg["linkRoots"] = roots
                        else:
                            cfg.pop("linkRoots", None)
                    if bw is True or bw in ("own", "ask"):  # sub-agent orchestration on: true = one helper writes all cards,
                        cfg["boardWriter"] = bw              # "own" = each sub-agent writes its own, "ask" = the AI asks the user
                    elif bw is False:  # absent = orchestration off: the main AI writes every card itself
                        cfg.pop("boardWriter", None)
                    if pt in PROJECT_TYPES:
                        cfg["type"] = pt
                    made = []
                write_config(pdir, cfg)
            return self.send_json({"ok": True, "tabs": made, "config": cfg, "restored": restored})
        if pdir and rest.startswith("tab/"):
            p = tab_path(pdir, rest[4:])
            if not p:
                return self.send_json({"error": "unknown tab file"}, 404)
            try:
                payload = json.loads(self.read_body() or b"null")
            except json.JSONDecodeError:
                return self.send_json({"error": "bad JSON body"}, 400)
            data = payload.get("data") if isinstance(payload, dict) else None
            if not isinstance(data, dict) or not isinstance(data.get("nodes"), list):
                return self.send_json({"error": "expected {data:{nodes:[...]}}"}, 400)
            with write_lock:
                cur = mtime(p)
                base = payload.get("mtime")
                if base is not None and base != cur:
                    return self.send_json({"error": "conflict", "mtime": cur}, 409)
                save_tab(p, data)
                return self.send_json({"ok": True, "mtime": mtime(p)})
        self.send_json({"error": "not found"}, 404)


def watchdog():
    prev = time.time()
    while True:
        time.sleep(0.25)
        now = time.time()
        with lock:
            # the PC slept (or the clock jumped): every heartbeat looks ancient on wake. Give the tabs a fresh start
            # instead of exiting under a board that is still open.
            if now - prev > 2.0 or now < prev:
                for cid, (_last, hidden) in list(clients.items()):
                    clients[cid] = (now + 30.0, hidden)  # the browser needs a moment to wake up too
                if state["close_at"]:
                    state["close_at"] = now + CLOSE_GRACE
            prev = now
            timed_out = False
            for cid, (last, hidden) in list(clients.items()):
                if now - last > (HIDDEN_TIMEOUT if hidden else VISIBLE_TIMEOUT):
                    del clients[cid]
                    timed_out = True
            if clients:
                continue
            if not state["ever"]:
                if now - started > STARTUP_GRACE:
                    os._exit(0)
            elif timed_out or (state["close_at"] and now >= state["close_at"]):
                os._exit(0)


class HubServer(ThreadingHTTPServer):
    # Windows lets two servers share a port when address reuse is on, so a second hub (or a stranger's server) would
    # go unnoticed. Off there: the second start fails, and main() then opens the hub that is already running.
    allow_reuse_address = os.name != "nt"


def fail(msg):
    """Startup error the user can actually see: the start file runs us with no console window on Windows."""
    print(msg, file=sys.stderr)
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, msg, "Storyboard Hub", 0x10)
        except Exception:
            pass
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description="Storyboard Hub server")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    url = f"http://localhost:{args.port}/hub.html"
    try:
        httpd = HubServer(("127.0.0.1", args.port), Handler)
    except OSError:
        try:  # already running? just open it
            with urllib.request.urlopen(f"http://127.0.0.1:{args.port}/api/ping", timeout=1) as r:
                if json.load(r).get("app") == "storyboard-hub":
                    if not args.no_browser:
                        webbrowser.open(url)
                    return
        except Exception:
            pass
        fail(f"Storyboard Hub could not start: another program is already using port {args.port}.\n\n"
             f"Close that program (often another AI tool's test server) and run the start file again.")
    httpd.daemon_threads = True
    threading.Thread(target=watchdog, daemon=True).start()
    if not args.no_browser:
        threading.Timer(0.4, webbrowser.open, [url]).start()
    print(f"Storyboard Hub running at {url}  (closes automatically when the tab closes)")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
