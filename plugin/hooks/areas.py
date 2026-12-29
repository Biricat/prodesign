"""The parts of design that plug in: print, colour, type, and what comes later.

A part is one file in this folder, named in NAMES. It may have:

  SETTING = "print"                 its switch in store.SETTINGS. "off" silences finish(), never the commands
  def add(commands)                 its commands, on argparse's subparsers. Each sets run=<function(args)>
  def finish(work)                  what it found when the agent wants to finish. A list of (key, words)

work.root, work.cwd      the project, and where the agent works
work.changed             {file: text before this session, or None if it is new}
work.texts               {file: text now}
work.pages               plain HTML pages that were changed, relative to root

finish() looks only at work.changed, and says only what can be proven or reproduced: one case where it must
step in and one where it must stay quiet belong in its tests. Each key is said once in a session. It should
return at once when nothing concerns it. After SECONDS it is stopped, and what it would have said is lost.

A part that is missing or broken never stops the others, and never stops anyone's work.
"""
import contextlib
import hashlib
import importlib
import json
import os
from pathlib import Path
import stat
import tempfile
import signal
import sys
import time
import traceback

import store

NAMES = ("printing", "proof", "colour", "lettering", "handling")
SECONDS = 12  # for each part. The whole check has 60, and needs some of that itself
WRONG = (Exception, SystemExit)  # a part may not end the program either


class Broken(str):
    """Why a part could not be used."""


class TooSlow(Exception):
    pass


@contextlib.contextmanager
def limited(seconds):
    """Stops a part that hangs. Its own `with` and `finally` still clean up behind it."""
    def ring(*_):
        raise TooSlow(f"took longer than {seconds} seconds")
    try:
        before = signal.signal(signal.SIGALRM, ring)
    except (ValueError, AttributeError):  # not the main thread, or a system without alarms
        yield
        return
    signal.setitimer(signal.ITIMER_REAL, seconds, 1)  # rings again, in case the part swallows the first one
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, before)


def load(name):
    try:
        with limited(SECONDS):
            return importlib.import_module(name)
    except ModuleNotFoundError as error:
        return None if error.name == name else Broken(f"{name}: {error}")
    except WRONG as error:
        return Broken(f"{name}: {type(error).__name__} {error}")


def parts():
    """Every part that is there and works."""
    found = []
    for name in NAMES:
        part = load(name)
        if isinstance(part, Broken):
            print(f"prodesign left out {part}", file=sys.stderr)
        elif part:
            found.append((name, part))
    return found


def add(commands):
    for name, part in parts():
        if hasattr(part, "add"):
            before, listed = dict(commands.choices), list(commands._choices_actions)
            try:
                part.add(commands)
                new = [c for c in commands.choices if c not in before]
                if any(commands.choices[c] is not p for c, p in before.items()) or any(not callable(commands.choices[c].get_default("run")) for c in new):
                    raise ValueError("a command without run=, or one that replaces another")
            except WRONG as error:  # all of its commands or none, also in the help
                print(f"prodesign left out the commands of {name}: {error}", file=sys.stderr)
                commands.choices.clear()
                commands.choices.update(before)
                commands._choices_actions[:] = listed


# Only these parts inspect a single local page independently. A proof,
# project-wide check or later extension always gets the original work.
PAGE_PARTS = {"printing", "lettering", "colour", "handling"}


def finish(work, wanted, told, *, capture=None, cached=None):
    """What the parts have to say, each thing once. `told` is kept for the session."""
    words = []
    for name, part in parts():
        if not hasattr(part, "finish") or wanted.get(getattr(part, "SETTING", ""), "on") == "off":
            continue
        if capture is not None and name not in PAGE_PARTS:
            continue
        try:
            started = time.monotonic()
            with limited(SECONDS):
                if name in PAGE_PARTS and cached is not None and name in cached:
                    found = cached[name]
                else:
                    found = [(key, text) for key, text in part.finish(work) or []]
            if not all(isinstance(key, str) and key and isinstance(text, str) and text.strip() for key, text in found):
                raise TypeError("finish() has to return (key, words), both text")
        except WRONG as error:
            print(f"prodesign {name} skipped: {type(error).__name__} {error}", file=sys.stderr)
            traceback.print_exc(limit=-1, file=sys.stderr)
            continue
        if capture is not None and time.monotonic() - started < 8:
            capture[name] = found
        for key, text in found:
            if f"{name}:{key}" not in told:
                told.append(f"{name}:{key}")
                words.append(text)
    return words


_CACHE_ERRORS = (OSError, ValueError, TypeError, KeyError, RuntimeError, OverflowError)
_CACHE_AGE = 30 * 60


def _cache_path(root, name):
    page = root / name
    if page.suffix.lower() not in (".html", ".htm") or root not in page.resolve().parents or not page.is_file():
        raise ValueError("not a local page")
    return Path(store.session_file({"session_id": str(page)}, "measure"))


def _stamp(root, name, files):
    """Hash the files the browser actually requested, even those that were missing."""
    if not isinstance(files, list) or len(files) > 512:
        raise ValueError("unknown dependencies")
    hooks = Path(__file__).resolve().parent
    code = sorted(hooks.glob("*.py")) + [hooks.parent / "reference" / "scripts.json"]
    inputs = [os.getenv(k) for k in ("LC_ALL", "LC_PAPER", "LANG", "PRODESIGN_BROWSER")]
    inputs += [hashlib.sha256(path.read_bytes()).hexdigest() for path in code]
    left = 64 << 20
    for filename in [name, store.FOLDER + "/print.json", *files]:
        path = root / filename
        if root not in path.resolve().parents:
            raise ValueError("outside the project")
        try:
            info = path.stat()
        except FileNotFoundError:
            inputs.append([str(path), None])
            continue
        left -= info.st_size
        if not stat.S_ISREG(info.st_mode) or left < 0:
            raise ValueError("cannot fingerprint safely")
        inputs.append([str(path), hashlib.sha256(path.read_bytes()).hexdigest()])
    return hashlib.sha256(json.dumps(inputs).encode()).hexdigest()


def _payload_ok(data):
    return (isinstance(data, dict) and isinstance(data.get("core"), list) and isinstance(data.get("parts"), dict)
            and all(isinstance(f, dict) and all(isinstance(f.get(k), str) for k in ("rule", "text", "where", "detail"))
                    for f in data["core"])
            and all(part in PAGE_PARTS and isinstance(rows, list)
                    and all(isinstance(row, (list, tuple)) and len(row) == 2 and all(isinstance(s, str) and s.strip() for s in row)
                            for row in rows) for part, rows in data["parts"].items()))


def _record(root, name):
    path = _cache_path(root, name)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2 << 20:
        raise ValueError("no measurements")
    saved = json.loads(path.read_bytes())
    if not isinstance(saved, dict):
        raise ValueError("invalid measurements")
    return saved


def lookup(root, name, wanted, observed=()):
    """Return a current dependency stamp even on a cache miss."""
    try:
        root = Path(root).resolve()
        try:
            saved = _record(root, name)
        except _CACHE_ERRORS:
            saved = None
        files = saved["files"] if saved else []
        stamp = _stamp(root, name, files)
        token = _stamp(root, name, sorted(set(observed).union(files))) if observed else stamp
        if (saved and saved["wanted"] == wanted and 0 <= time.time() - saved["time"] < _CACHE_AGE
                and _payload_ok(saved["data"]) and saved["stamp"] == stamp):
            return token, saved["data"]
        return token, None
    except _CACHE_ERRORS:
        return "", None


def read_cache(root, name, wanted):
    return lookup(root, name, wanted)[1]


def write_cache(root, name, wanted, files, payload, started=None):
    """One atomic record per project page. Cache failures never affect the checks."""
    try:
        if not _payload_ok(payload):
            return
        root = Path(root).resolve()
        path = _cache_path(root, name)
        local = sorted({str(Path(f).relative_to(root)) for f in files} - {str(name)})
        record = dict(time=time.time(), wanted=wanted, files=local, stamp=_stamp(root, name, local), data=payload)
        if started is not None:
            for file in [name, store.FOLDER + "/print.json", *local]:
                item = root / file
                if item.exists() and item.stat().st_ctime_ns >= started:
                    return  # a save raced the measurements
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            fresh = Path(tmp) / "measure"
            fresh.write_text(json.dumps(record))
            os.replace(fresh, path)
    except _CACHE_ERRORS:
        pass
