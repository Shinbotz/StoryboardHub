#!/usr/bin/env python3
"""Storyboard Hub listener: wait, at no AI token cost, until the board has work for one tab.

    python listen.py "<absolute path of your tab file>" [--minutes 30]

It blocks, then prints ONE line and exits:

    WAKE: sent 1E3, 1F2                   prompts the user pressed Send on: do a "check the hub" now
    WAKE: answered 1E4                    a question card of yours got its answer
    IDLE: nothing new in 30 minutes       the wait ran out
    OFF: <reason>                         stop listening (Listen mode is off, or the tab file is gone)

A prompt counts only when it is "status": "unread" AND "sent": true. The board sets "sent" when the user presses
Send, so a prompt that is still being typed never wakes anyone.

While it waits it touches <project>/.listen-<tab> every few seconds, so the board can show that this AI is
listening; the marker is removed on exit. It reads config.json and the tab file, writes only that marker, and
uses the standard library only. See rules/listen.md for what an AI does with each line.
"""
import argparse
import json
import os
import sys
import time

POLL = 2.0          # seconds between looks at the tab file
BEAT = 4.0          # seconds between touches of the marker


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None          # missing, or caught mid-write: look again on the next round


def work(data):
    """(ids of prompts the user sent, ids of question cards that have an answer)."""
    sent, answered = [], []
    for n in (data or {}).get("nodes") or []:
        if not isinstance(n, dict):
            continue
        if n.get("type") == "prompt" and n.get("status") == "unread" and n.get("sent") is True:
            sent.append(str(n.get("id")))
        elif n.get("type") == "message" and n.get("options") and str(n.get("answer") or "").strip():
            answered.append(str(n.get("id")))
    return sent, answered


def main():
    ap = argparse.ArgumentParser(description="Wait until a Storyboard Hub tab has work, then print one line.")
    ap.add_argument("tab", help="absolute path of your tab file, e.g. .../Storyboard/projects/My Project/claude.json")
    ap.add_argument("--minutes", type=float, default=30, help="how long to wait before giving up (default 30)")
    a = ap.parse_args()
    tab = os.path.abspath(os.path.expanduser(a.tab.strip().strip("\"'")))
    project, name = os.path.dirname(tab), os.path.basename(tab)
    if not os.path.isfile(tab) or not os.path.isfile(os.path.join(project, "config.json")):
        print("OFF: no tab file at " + tab)
        return 1
    marker = os.path.join(project, ".listen-" + os.path.splitext(name)[0])
    wait = max(0.2, min(float(a.minutes), 720.0)) * 60
    start = time.time()
    seen, last_m, last_beat, baseline = None, None, 0.0, None
    try:
        while True:
            cfg = read_json(os.path.join(project, "config.json"))
            if cfg is not None and cfg.get("listen") is not True:
                print("OFF: Listen mode is off for this project (Settings). Stop listening.")
                return 0
            now = time.time()
            if now - last_beat >= BEAT:
                try:
                    with open(marker, "w") as fh:
                        fh.write(str(int(now)))
                    last_beat = now
                except OSError:
                    pass
            try:
                m = os.stat(tab).st_mtime_ns
            except OSError:
                print("OFF: the tab file is gone: " + tab)
                return 0
            if m != last_m:
                data = read_json(tab)
                if data is not None:
                    last_m, seen = m, work(data)
                    if baseline is None:
                        baseline = set(seen[1])      # answers that were already there are not news
            if seen:
                sent, answered = seen[0], [i for i in seen[1] if i not in baseline]
                if sent:
                    print("WAKE: sent " + ", ".join(sent))
                    return 0
                if answered:
                    print("WAKE: answered " + ", ".join(answered))
                    return 0
            if now - start >= wait:
                mins = wait / 60
                print("IDLE: nothing new in %s minutes" % (("%d" % mins) if mins == int(mins) else ("%.1f" % mins)))
                return 0
            time.sleep(POLL)
    except KeyboardInterrupt:
        print("OFF: stopped by the user.")
        return 0
    finally:
        sys.stdout.flush()
        try:
            os.remove(marker)
        except OSError:
            pass


if __name__ == "__main__":
    sys.exit(main())
