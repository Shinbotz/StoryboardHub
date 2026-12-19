#!/usr/bin/env python3
"""Storyboard Hub updater: put a newer version's program files into a copy you already use.

    python update.py "<the Storyboard Hub folder you already use>" [--yes] [--allow-older] [--from <folder or zip>]

Run it from the NEW (freshly unzipped) folder and point it at the OLD one. The board's own "Update" button in
Settings uses the same code, with the zip you pick or the one the board downloads when you press Download and install.

What it does, in order:
  1. finds both copies and reads their version numbers
  2. saves a safety copy (every project's .json files, and each program file it is about to replace) in
     <old>/Storyboard/.before-update/ (the newest 3 are kept)
  3. copies the program files across, only the ones that differ, and puts them all back if one cannot be written
  4. checks the projects folder is exactly as it was

What it never does: write, move or delete anything inside Storyboard/projects, delete any file anywhere else, or
download anything. Standard library only.
"""
import argparse
import hashlib
import io
import json
import os
import sys
import time
import zipfile

KEEP = 3                               # safety copies kept in .before-update
SAFETY_DIR = ".before-update"
SKIP_DIRS = {"__pycache__", ".git", ".claude", ".vscode"}
SKIP_STORE_TOP = {"projects", SAFETY_DIR}     # in the Storyboard folder itself: the user's work, and our safety copies
SKIP_TOP = ("FLOATING_MEMORY.md", "AUDIT_")          # personal notes: never part of an update
START_FILES = ("StartWIN.bat", "StartLIN.sh")
MAX_BYTES = 300 * 2**20
MAX_TOP_FILES = 40


class UpdateError(Exception):
    """A plain-language reason the update did not happen. Nothing was changed when this is raised before step 3."""


def is_store(p):
    return os.path.isfile(os.path.join(p, "server.py")) and os.path.isfile(os.path.join(p, "hub.html"))


def find_store(path):
    """The folder holding server.py + hub.html, given that folder, its parent, anything inside it, or the folder
    one above the install (an unzip often adds one)."""
    p = os.path.abspath(os.path.expanduser(str(path).strip().strip("\"'")))
    if os.path.isfile(p):
        p = os.path.dirname(p)
    if not os.path.isdir(p):
        return None
    q = p
    for _ in range(4):
        for cand in (q, os.path.join(q, "Storyboard")):
            if is_store(cand):
                return cand
        up = os.path.dirname(q)
        if up == q:
            break
        q = up
    try:
        below = [os.path.join(p, c, "Storyboard") for c in sorted(os.listdir(p))]
    except OSError:
        below = []
    below = [c for c in below if is_store(c)]
    return below[0] if len(below) == 1 else None


def version_of(raw):
    try:
        v = json.loads(raw.decode("utf-8")).get("version")
        return v if isinstance(v, str) and v else None
    except (ValueError, AttributeError, UnicodeDecodeError):
        return None


def vkey(v):
    out = []
    for part in str(v or "0").split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out + [0, 0, 0])[:3]


def skip_name(name):
    return name.endswith(".pyc") or name in (".DS_Store", "Thumbs.db")


def read_folder(store):
    """{("top"|"store", "posix/rel/path"): bytes} for an unzipped install. Projects are never read."""
    top, out, total = os.path.dirname(store), {}, 0
    if any(os.path.isfile(os.path.join(top, s)) for s in START_FILES):
        names = [n for n in sorted(os.listdir(top)) if os.path.isfile(os.path.join(top, n))]
        if len(names) > MAX_TOP_FILES:
            raise UpdateError("The new version's folder has too many loose files next to its Storyboard folder to be "
                              "a clean unzipped copy. Unzip the download into a new, empty folder and try again.")
        for n in names:
            if not skip_name(n) and not n.startswith(SKIP_TOP):
                out[("top", n)] = os.path.join(top, n)
    for d, dirs, files in os.walk(store):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS and not (d == store and x in SKIP_STORE_TOP))
        for f in sorted(files):
            if not skip_name(f):
                full = os.path.join(d, f)
                out[("store", os.path.relpath(full, store).replace(os.sep, "/"))] = full
    data = {}
    for key, full in out.items():
        with open(full, "rb") as fh:
            data[key] = fh.read()
        total += len(data[key])
        if total > MAX_BYTES:
            raise UpdateError("The new version is far bigger than a Storyboard Hub should be. Nothing was changed.")
    return data


def read_zip(src):
    """Same, from a downloaded zip (a path or a file-like object)."""
    try:
        zf = zipfile.ZipFile(src)
    except (zipfile.BadZipFile, OSError):
        raise UpdateError("That file is not a zip, or it is damaged. Download it again.")
    with zf:
        infos = {}
        for i in zf.infolist():
            n = i.filename
            if n.endswith("/") or (i.external_attr >> 16) & 0o170000 == 0o120000:   # folders, links
                continue
            parts = n.split("/")
            if n.startswith("/") or "\\" in n or ":" in n or any(p in ("", ".", "..") for p in parts):
                raise UpdateError("That zip has a file path that is not safe to unpack. Nothing was changed.")
            infos[n] = i
        stores = [n[:-len("server.py")] for n in infos if n == "server.py" or n.endswith("/server.py")]
        stores = [s for s in stores if s + "hub.html" in infos]
        if not stores:
            raise UpdateError("That zip is not a Storyboard Hub download (it has no server.py and hub.html together).")
        sp = min(stores, key=len)                              # "Storyboard Hub/Storyboard/"
        tp = sp[:-1].rpartition("/")[0]
        tp = tp + "/" if tp else ""                            # "Storyboard Hub/"
        if sum(i.file_size for i in infos.values()) > MAX_BYTES:
            raise UpdateError("That zip is far bigger than a Storyboard Hub should be. Nothing was changed.")
        data = {}
        for n, i in sorted(infos.items()):
            if n.startswith(sp):
                rel = n[len(sp):]
                folders = rel.split("/")[:-1]
                if any(p in SKIP_DIRS for p in folders) or (folders and folders[0] in SKIP_STORE_TOP) or skip_name(rel):
                    continue
                data[("store", rel)] = zf.read(i)
            elif sp and n.startswith(tp) and "/" not in n[len(tp):]:
                rel = n[len(tp):]
                if not skip_name(rel) and not rel.startswith(SKIP_TOP):
                    data[("top", rel)] = zf.read(i)
        return data


def load_source(source):
    """(files, the source's own store folder or None)."""
    if not isinstance(source, (str, bytes, os.PathLike)):
        return read_zip(source), None
    p = os.path.abspath(os.path.expanduser(str(source).strip().strip("\"'")))
    if os.path.isfile(p) and zipfile.is_zipfile(p):
        return read_zip(p), None
    store = find_store(p)
    if not store:
        raise UpdateError("No Storyboard Hub was found at the new version's location: " + p)
    return read_folder(store), store


def fingerprint(projects):
    """(file count, digest, {path: (size, mtime)}) of everything under projects, to prove it was left alone."""
    seen = {}
    for d, dirs, files in os.walk(projects):
        dirs.sort()
        for f in files:
            full = os.path.join(d, f)
            try:
                st = os.stat(full)
            except OSError:
                continue
            seen[os.path.relpath(full, projects).replace(os.sep, "/")] = (st.st_size, st.st_mtime_ns)
    h = hashlib.sha256(repr(sorted(seen.items())).encode("utf-8")).hexdigest()
    return len(seen), h, seen


def inside(path, folder):
    a, b = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(folder))
    return a == b or a.startswith(b + os.sep)


def write_file(dest, data, executable):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    mode = None
    if os.name != "nt":
        try:
            mode = os.stat(dest).st_mode & 0o777
        except OSError:
            mode = 0o644
        if executable:
            mode |= 0o755
    tmp = dest + ".updating"
    with open(tmp, "wb") as fh:
        fh.write(data)
    if mode is not None:
        os.chmod(tmp, mode)
    for attempt in range(6):            # Windows: a virus scanner can hold a file for a moment
        try:
            os.replace(tmp, dest)
            return
        except PermissionError:
            if attempt == 5:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                raise
            time.sleep(0.3)


def safety_copy(store, projects, changed, old_version):
    """One zip: every project's .json files plus each program file about to be replaced. Returns its path."""
    folder = os.path.join(store, SAFETY_DIR)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, time.strftime("%Y-%m-%d %H%M%S") + ".zip")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", "Made by the Storyboard Hub updater before it replaced any file.\n"
                   "Version before the update: %s\n\nprojects/  every project's .json files (cards, settings, "
                   "comments). Pictures and other assets were not copied: the updater never touches them.\n"
                   "program/   the program files that were replaced, as they were.\n" % (old_version or "unknown"))
        if os.path.isdir(projects):
            for d, dirs, files in os.walk(projects):
                dirs[:] = sorted(x for x in dirs if x != ".backups")
                for f in sorted(files):
                    if f.lower().endswith(".json"):
                        full = os.path.join(d, f)
                        z.write(full, "projects/" + os.path.relpath(full, projects).replace(os.sep, "/"))
        for label, old in changed:
            if old is not None:
                z.writestr("program/" + label, old)
    if zipfile.ZipFile(path).testzip() is not None:
        raise UpdateError("The safety copy could not be written correctly, so nothing was changed.")
    zips = sorted(f for f in os.listdir(folder) if f.endswith(".zip"))
    for f in zips[:-KEEP]:
        try:
            os.remove(os.path.join(folder, f))
        except OSError:
            pass
    return path


def apply(source, target, dry=False, allow_older=False):
    """Update the install at `target` from `source` (an unzipped folder, a zip path, or an open zip file).

    Returns a report dict. Raises UpdateError with a plain reason when it will not or could not update; if that
    happens while copying, every file already replaced is put back first.
    """
    store = find_store(target)
    if not store:
        raise UpdateError("No Storyboard Hub was found at: %s\nGive the folder that holds StartWIN.bat / StartLIN.sh "
                          "and the Storyboard folder." % target)
    top, projects = os.path.dirname(store), os.path.join(store, "projects")
    files, src_store = load_source(source)
    if src_store and (inside(src_store, store) or inside(store, src_store)):
        raise UpdateError("That is the same folder as the new version. Point me at the copy you already use (the one "
                          "with your projects in it), not the one you just unzipped.")
    for must in ("hub.html", "server.py", "version.json"):
        if ("store", must) not in files:
            raise UpdateError("The new version is missing %s, so it is not a complete download." % must)
    new_v = version_of(files[("store", "version.json")])
    try:
        with open(os.path.join(store, "version.json"), "rb") as fh:
            old_v = version_of(fh.read())
    except OSError:
        old_v = None
    if not new_v:
        raise UpdateError("The new version does not say which version it is, so it is not a complete download.")
    older = bool(old_v) and vkey(new_v) < vkey(old_v)
    with_top = any(os.path.isfile(os.path.join(top, s)) for s in START_FILES)

    plan, same = [], 0
    for (where, rel), data in sorted(files.items()):
        if where == "top" and not with_top:
            continue
        dest = os.path.join(top if where == "top" else store, *rel.split("/"))
        if inside(dest, projects):                       # the one hard rule
            raise UpdateError("Refusing to write inside the projects folder: " + dest)
        try:
            with open(dest, "rb") as fh:
                old = fh.read()
        except OSError:
            old = None
        if old == data:
            same += 1
            continue
        label = rel if where == "top" else os.path.basename(store) + "/" + rel
        plan.append((dest, data, old, label, rel.endswith(".sh") or rel in ("server.py", "update.py")))

    report = {"from": old_v, "to": new_v, "older": older, "folder": top, "store": store,
              "changed": [p[3] for p in plan], "new": [p[3] for p in plan if p[2] is None], "same": same,
              "applied": False, "safety": None}
    if dry or not plan:
        return report
    if older and not allow_older:
        raise UpdateError("The download is version %s, which is OLDER than the %s you already have. Nothing was "
                          "changed." % (new_v, old_v))

    count, digest, before = fingerprint(projects)
    report["safety"] = safety_copy(store, projects, [(p[3], p[2]) for p in plan], old_v)
    done = []
    try:
        for dest, data, old, label, exe in plan:
            write_file(dest, data, exe)
            done.append((dest, old, exe))
    except Exception as e:                               # put back whatever was already replaced
        for dest, old, exe in reversed(done):
            try:
                if old is None:
                    os.remove(dest)
                else:
                    write_file(dest, old, exe)
            except OSError:
                pass
        raise UpdateError("A file could not be replaced (%s), so every file was put back as it was. Close the board "
                          "and anything else using this folder, then try again." % e)
    count2, digest2, after = fingerprint(projects)
    moved = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    report.update(applied=True, projects=count2, untouched=digest == digest2, moved=moved[:5])
    return report


def lines(r):
    """The report as plain text lines (ASCII only: a Windows console may not print anything else)."""
    out = ["Storyboard Hub folder : " + r["folder"],
           "Version               : %s -> %s" % (r["from"] or "unknown (older than 0.9.0)", r["to"])]
    if not r["changed"]:
        return out + ["Every program file is already the same as the new version. Nothing to do.",
                      "UPDATE OK: already up to date (%s)." % r["to"]]
    out.append("Program files replaced: %d (%d new, %d were already the same)" % (len(r["changed"]), len(r["new"]), r["same"]))
    if not r["applied"]:
        return out
    out.append("Safety copy           : " + r["safety"])
    if r["untouched"]:
        out.append("Your projects         : %d files, untouched" % r["projects"])
    else:
        out.append("Your projects         : %d files. Something else changed %d of them while the update ran (%s). The "
                   "updater itself never writes there; this happens when the board or an AI was still working."
                   % (r["projects"], len(r["moved"]), ", ".join(r["moved"])))
    out.append("Next                  : close the board's tab if it is open, then start Storyboard Hub again.")
    out.append("UPDATE OK: now version %s." % r["to"])
    return out


def main():
    ap = argparse.ArgumentParser(description="Update a Storyboard Hub you already use from this newer copy. "
                                             "Your projects are never touched.")
    ap.add_argument("old", nargs="?", help="the Storyboard Hub folder you already use")
    ap.add_argument("--from", dest="src", help="the new version: an unzipped folder or the zip (default: the copy this file is in)")
    ap.add_argument("--yes", action="store_true", help="do not stop to ask (for scripts and AIs)")
    ap.add_argument("--allow-older", action="store_true", help="allow going back to an older version")
    a = ap.parse_args()
    src = a.src or os.path.dirname(os.path.abspath(__file__))
    try:
        old = a.old
        if not old:
            if a.yes:
                raise UpdateError("Say which folder to update: python update.py \"<your Storyboard Hub folder>\" --yes")
            print("This puts the new version into the Storyboard Hub you already use. Your projects are not touched.\n")
            print("Drag the folder of the Storyboard Hub you ALREADY USE into this window (or type its path),")
            old = input("then press Enter: ")
            if not old.strip():
                raise UpdateError("No folder was given.")
        plan = apply(src, old, dry=True)
        if plan["changed"] and not a.yes:
            print("\n".join(lines(plan)[:3]))
            if plan["older"] and not a.allow_older:
                raise UpdateError("This copy (version %s) is OLDER than the %s you already have." % (plan["to"], plan["from"]))
            print("\nClose the board's browser tab first if it is open.")
            if input("Update now? Type y and press Enter: ").strip().lower() not in ("y", "yes"):
                raise UpdateError("Stopped: you did not type y.")
        print("\n".join(lines(apply(src, old, allow_older=a.allow_older))))
        return 0
    except UpdateError as e:
        print("UPDATE FAILED: %s" % e)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nUPDATE FAILED: stopped before anything was changed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
