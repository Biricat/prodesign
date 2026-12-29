"""Knows which components and shared values a project already has.

Reads the code itself, so the list cannot go stale. Understands React, React
Native, Vue, Svelte, Astro, SwiftUI, Flutter and Jetpack Compose. Reading is by pattern, not by a full
parser, so unusual code can be missed.
"""
import hashlib
import json
import os
import re
import tempfile
import time
from collections import Counter

import store

CODE = re.compile(r"\.(?:tsx|jsx|vue|svelte|astro|swift|dart|kt)$")
VALUES = re.compile(r"\.(?:css|scss)$|(?:theme|token|colou?r|palette|motion|animation|spacing)[^/]*\.(?:ts|js)$", re.I)
SKIP_DIRS = {"node_modules", "build", "dist", "out", "Pods", "DerivedData", "vendor", "coverage", "target",
             "__tests__", "__mocks__"}
SKIP_FILES = re.compile(r"\.(?:test|spec|stories|min|d|g|freezed)\.|Tests?\.(?:swift|kt)$|Previews?\.(?:swift|kt)$|_test\.dart$")
MANIFESTS = {"package.json", "Package.swift", "project.yml", "pubspec.yaml", "build.gradle", "build.gradle.kts"}
SHARED_FOLDER = re.compile(r"(?:^|/)(?:components?|ui|shared|common|design[\w-]*)/", re.I)
MAX_FILES, MAX_BYTES, MAX_SECONDS = 5000, 300_000, 4  # someone may open a folder that holds every project they have

CONTROLS = {
    "button": "button", "Pressable": "button", "TouchableOpacity": "button", "TouchableHighlight": "button",
    "Button": "button", "input": "field", "TextInput": "field", "TextField": "field", "SecureField": "field",
    "textarea": "field", "TextEditor": "field", "select": "select", "Picker": "select", "dialog": "dialog",
    "Modal": "dialog", "Switch": "switch", "Toggle": "switch",
}
# Flutter and Compose controls. A tap area counts as a button, like Pressable does.
APP_CONTROLS = {**CONTROLS, **{name: job for job, names in {
    "button": "IconButton ElevatedButton TextButton FilledButton OutlinedButton CupertinoButton FloatingActionButton "
              "GestureDetector InkWell FilledTonalButton FilledIconButton",
    "field": "TextFormField CupertinoTextField BasicTextField OutlinedTextField",
    "dialog": "AlertDialog SimpleDialog Dialog CupertinoAlertDialog BasicAlertDialog", "sheet": "ModalBottomSheet",
    "select": "DropdownButton DropdownMenu ExposedDropdownMenuBox", "switch": "CupertinoSwitch SwitchListTile",
    "card": "Card ElevatedCard OutlinedCard", "spinner": "CircularProgressIndicator CupertinoActivityIndicator",
}.items() for name in names.split()}}
# Words that name the same job. The last known word in a component's name says what it is.
JOBS = {word: job for job, words in {
    "button": "button btn cta", "field": "field input textfield textinput textbox textarea", "select": "select dropdown picker",
    "dialog": "dialog modal popup", "sheet": "sheet drawer", "switch": "switch toggle", "checkbox": "checkbox",
    "badge": "badge chip tag pill", "card": "card tile", "row": "row item cell", "avatar": "avatar",
    "spinner": "spinner loader", "toast": "toast snackbar", "tooltip": "tooltip", "tabs": "tabs tabbar segmented",
    "skeleton": "skeleton placeholder", "progress": "progress progressbar", "divider": "divider separator",
    "empty": "emptystate empty",
}.items() for word in words.split()}
PLAIN_WORDS = set("primary secondary tertiary custom base basic new my app ui common shared generic default main simple "
                  "small large big icon text outline ghost solid filled round rounded styled style view component "
                  "submit cancel action close save delete".split())
FIRM_JOBS = {"button", "field", "dialog", "spinner", "switch", "select", "toast"}
PAGE_NAMES = set("page layout app index root main home screen preview previews content contentview".split())


def family(path):
    """Code that can use each other's components."""
    return next((f for f in (".swift", ".dart", ".kt") if path.endswith(f)), "web")


UI_WORDS = {".swift": r"\bimport (?:SwiftUI|UIKit|AppKit|WidgetKit)\b|\bsome View\b|: View\b", ".kt": r"@Composable|androidx\.compose|android\.widget",
            ".dart": r"\bWidget\b|package:flutter/(?:material|cupertino|widgets)"}


def is_interface(path, text):
    """Swift, Kotlin and Dart files are often not UI at all. The code says so."""
    words = UI_WORDS.get(family(path))
    return not words or bool(re.search(words, text))


def words(name):
    return [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", name)]


def job_of(name, control=""):
    parts = words(name)
    if len(parts) > 1 and "".join(parts[-2:]) in JOBS:
        return JOBS["".join(parts[-2:])]
    for word in reversed(parts):
        if word in JOBS:
            return JOBS[word]
        if word not in PLAIN_WORDS:
            break
    return control


def is_plain(name):
    """PrimaryButton says nothing about the product. MusicButton and SelectRow say more."""
    parts = words(name)
    return all(w in PLAIN_WORDS or w.isdigit() for w in parts[:-1]) and (parts[-1] in PLAIN_WORDS or parts[-1] in JOBS)


def same_job(name, other):
    """Btn and Button are one job. Pill and Chip may not be."""
    last, other_last = words(name)[-1], words(other)[-1]
    return last == other_last or (JOBS.get(last) == JOBS.get(other_last) and JOBS.get(last) in FIRM_JOBS)


def colour(value):
    value = re.sub(r"\s+", "", value.lower())
    argb = re.fullmatch(r"(?:const)?color\(0x([0-9a-f]{2})([0-9a-f]{6})\)", value)  # Flutter and Compose
    if argb:
        return "#" + argb.group(2) + ("" if argb.group(1) == "ff" else argb.group(1))
    if re.fullmatch(r"#[0-9a-f]{3}", value):
        return "#" + "".join(c * 2 for c in value[1:])
    return value


COLOUR = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b|\bColor\((?:red|white|hex|\.sRGB)[^()]*\)|\bColor\(0x[0-9a-fA-F]{8}\)")
TIME = re.compile(r"\b(?:duration|milliseconds):\s*([\d.]+)|\b(?:tween\(|durationMillis\s*=)\s*(\d+)|(?<![\w.-])(\d*\.?\d+m?s)\b")


def times(text):
    found = []
    for swift_or_js, compose, css in TIME.findall(text):
        if compose:
            found.append(float(compose))
        elif css:
            number = float(re.match(r"[\d.]+", css).group())
            found.append(number if css.endswith("ms") else number * 1000)
        else:
            number = float(swift_or_js.rstrip(".") or 0)
            found.append(number * 1000 if number < 10 else number)
    return [int(round(t)) for t in found if t]


def shape(body, path=""):
    calls = set(re.findall(r"(?<!class )(?<!fun )(?<!extends )\b([A-Z]\w+)\s*[({]", body)) if family(path) != "web" else set()
    return calls | set(re.findall(r"<([A-Za-z][\w.]*)", body)) | set(re.findall(r"[\w:/\[\]-]{3,}", " ".join(
        re.findall(r"class(?:Name)?=[\"'{`]+([^\"'`]+)", body)))) | set(re.findall(r"^\s*\.(\w+)\(", body, re.M))


def shown(text, start):
    return " ".join(text[start:start + 160].split())


def jsx_parts(text):
    starts = [(m.start(), m.group(2) or m.group(3), bool(m.group(1))) for m in re.finditer(
        r"^(export\s+)?(?:default\s+)?(?:async\s+)?(?:function\s+([A-Z]\w*)|(?:const|let)\s+([A-Z]\w*)\s*(?::[^=\n]+)?=\s*"
        r"(?:\(|React\.|forwardRef|memo\(|styled|\w+\s*=>|function|async|<))", text, re.M)]
    listed = " ".join(re.findall(r"export\s*\{([^}]*)\}", text))
    for index, (start, name, exported) in enumerate(starts):
        body = text[start:starts[index + 1][0] if index + 1 < len(starts) else len(text)]
        if name.isupper() or not re.search(r"<[A-Za-z>]", body):
            continue
        returns = re.findall(r"^([ \t]*)return\s*\(?\s*<([A-Za-z][\w.]*)", body, re.M)
        if returns:
            root = min(reversed(returns), key=lambda r: len(r[0].expandtabs(4)))[1]
        else:
            arrow = re.search(r"=>\s*\(?\s*<([A-Za-z][\w.]*)", body)
            root = arrow.group(1) if arrow else ""
        control = CONTROLS.get(root, "") if root != "Button" else ""
        control = control or next((CONTROLS[c] for c in re.findall(r"\?\s*\w+\s*:\s*[\"'](\w+)[\"']", body) if c in CONTROLS), "")
        control = control or next((CONTROLS[t] for t, rest in re.findall(r"<([a-z]+|TextInput|Pressable)\b([^>]*)", body)
                                   if t in CONTROLS and re.search(r"\{\.\.\.(?:props|rest|others)", rest)), "")
        props = re.match(r"[^({]*\(\s*\{([^}]*)\}", body)
        names = re.findall(r"(?:^|,)\s*(?!\.\.\.)(\w+)", props.group(1)) if props else []
        yield name, exported or bool(re.search(rf"\b{name}\b", listed)), control, names, body, start


def file_part(path, text):
    name = re.sub(r"\W", "", os.path.splitext(os.path.basename(path))[0].title().replace("-", "")) \
        if "-" in os.path.basename(path) else os.path.splitext(os.path.basename(path))[0]
    if not name[:1].isupper():
        return
    markup = re.sub(r"(?s)<(script|style)\b.*?</\1>|^---.*?^---", "", text, flags=re.M)
    root = re.search(r"<(?!template|slot)([A-Za-z][\w.]*)", markup)
    props = re.findall(r"export let (\w+)", text) or re.findall(r"(\w+)\??\s*:", "".join(
        re.findall(r"(?:defineProps<|interface Props\s*)\{([^}]*)\}", text)))
    yield name, True, CONTROLS.get(root.group(1), "") if root else "", props, markup, 0


def swift_parts(text):
    starts = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(
        r"^\s*(?:(?:public|private|fileprivate|internal)\s+)?struct\s+(\w+)(?:<[^>]*>)?\s*:\s*[^{]*\b"
        r"(View|ButtonStyle|PrimitiveButtonStyle|ViewModifier|ToggleStyle|TextFieldStyle)\b", text, re.M)]
    for index, (start, name, kind) in enumerate(starts):
        body = text[start:starts[index + 1][0] if index + 1 < len(starts) else len(text)]
        control = {"ButtonStyle": "button", "PrimitiveButtonStyle": "button", "ToggleStyle": "switch",
                   "TextFieldStyle": "field"}.get(kind, "")
        if kind == "View":
            root = re.search(r"var body: some View\s*\{\s*([A-Z]\w*)", body)
            uses_style = re.search(r"\.(?:button|toggle|textField)Style\(\s*[A-Z]", body)
            control = CONTROLS.get(root.group(1), "") if root and not uses_style else ""
        props = re.findall(r"^\s*(?:let|var)\s+(\w+)\s*:(?![^\n]*\{)", body, re.M)
        yield name, "private struct" not in text[start:start + 60], control, props, body, text.find("struct", start)


def dart_parts(text):
    starts = [(m.start(), m.group(1)) for m in re.finditer(
        r"^class\s+(\w+)(?:<[^>{]*>)?\s+extends\s+(?:\w*(?:Stateless|Stateful|Consumer|Hook)\w*Widget)\b", text, re.M)]
    for index, (start, name) in enumerate(starts):
        body = text[start:starts[index + 1][0] if index + 1 < len(starts) else len(text)]
        build = re.search(r"Widget build\([^)]*\)\s*(?:=>\s*|\{)", body)
        inner = body[build.end():] if build else ""
        root = re.match(r"\s*(?:const\s+)?([A-Z]\w*)", inner) if build and "=>" in build.group() else (
            re.search(r"^ {4}return\s+(?:const\s+)?([A-Z]\w*)", inner, re.M) or re.search(r"\breturn\s+(?:const\s+)?([A-Z]\w*)", inner))
        props = re.findall(r"^\s+final\s+[\w<>?, .()]+?\s(\w+);", body.split("Widget build")[0], re.M)
        yield name.lstrip("_"), not name.startswith("_"), APP_CONTROLS.get(root.group(1), "") if root else "", props, body, start


def compose_parts(text):
    starts = list(re.finditer(r"^@Composable\b[^\n]*\n(?:@[^\n]*\n)*\s*((?:\w+ )*)fun\s+(?:<[^>]*>\s*)?(?:\w+\.)?([A-Z]\w*)\s*\(", text, re.M))
    for index, match in enumerate(starts):
        start = match.start()
        lead = text[max(0, start - 200):match.end()]
        if "@Preview" in lead[lead.rfind("}\n") + 1:] or "actual " in match.group(1):  # one per platform, on purpose
            continue
        body = text[start:starts[index + 1].start() if index + 1 < len(starts) else len(text)]
        end, _ = closing(body, match.end() - start - 1)
        props = re.findall(r"(?:^|[,(])\s*(?:\w+ )?(\w+)\s*:", re.sub(r"\([^()]*\)", "", body[match.end() - start:end]))
        root = re.search(r"\{\s*\n(?:\s{4}(?:val|var|if|//|remember|LaunchedEffect)[^\n]*\n)*\s+([A-Z]\w*)\s*[({]", body[end:])
        yield match.group(2), "private" not in match.group(1), APP_CONTROLS.get(root.group(1), "") if root else "", props, body, start


def closing(text, start):
    """The matching bracket for the one at start, stepping over quoted words. Returns (index, what is between)."""
    pairs, depth, quote, i = {"(": ")", "{": "}", "[": "]"}, 0, "", start
    while i < len(text):
        c = text[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == quote or c == "\n":
                quote = ""
        elif c in "\"'":
            quote = c
        elif c in pairs:
            depth += 1
        elif c in ")}]":
            depth -= 1
            if not depth:
                return i, text[start + 1:i]
        i += 1
    return len(text), text[start + 1:]


def shared_values(path, text):
    """Named colours, times and curves."""
    found = {}
    if path.endswith((".css", ".scss")):
        pairs = re.findall(r"(--[\w-]+|\$[\w-]+)\s*:\s*([^;{}]+);", text)
    elif path.endswith(".swift"):
        pairs = re.findall(r"static let (\w+)\s*(?::\s*[\w.]+)?\s*=\s*([^\n]+)", text)
    elif path.endswith(".dart"):
        pairs = re.findall(r"(?:static |^)\s*(?:const|final)\s+(?:[A-Z]\w*\s+)?(\w+)\s*=\s*([^;\n]+)", text, re.M)
        pairs = [(n, re.sub(r"^(?:const )?Duration\(milliseconds: (\d+)\)$", r"\1ms", v.strip())) for n, v in pairs]
    elif path.endswith(".kt"):
        pairs = re.findall(r"^\s*(?:(?:internal|private|const)\s+)*val\s+(\w+)\s*(?::\s*\w+)?\s*=\s*([^\n]+)", text, re.M)
    elif VALUES.search(path):
        pairs = re.findall(r"[\"']?([\w-]+)[\"']?\s*:\s*[\"'`]?(#[0-9a-fA-F]{3,8}|\d+m?s\b|cubic-bezier\([^)]*\)|\d+)", text)
        pairs = [(n, v + "ms" if v.isdigit() and re.search(r"duration|delay|(?:^|_)(?:fast|slow|quick)", n, re.I) else v) for n, v in pairs]
    else:
        return found
    for name, value in pairs:
        value = value.strip()
        if COLOUR.match(value) and COLOUR.match(value).end() >= len(value) - 2:
            found[name] = ["colour", colour(COLOUR.match(value).group())]
        elif re.fullmatch(r"\d*\.?\d+m?s", value):
            found[name] = ["time", times(value)[0] if times(value) else 0]
        elif re.search(r"cubic-bezier|\bAnimation\b|\.(?:easeOut|easeIn|easeInOut|spring|smooth|snappy|bouncy)\b|\bCurves\.|^Cubic\(|CubicBezierEasing|^spring\(|^tween\(", value):
            found[name] = ["motion", value[:80]]
    return found


def facts(path, text):
    parts = []
    if path.endswith((".tsx", ".jsx")):
        found = jsx_parts(text)
    elif path.endswith((".vue", ".svelte", ".astro")):
        found = file_part(path, text)
    elif path.endswith(".swift"):
        found = swift_parts(text)
    elif path.endswith(".dart"):
        found = dart_parts(text)
    elif path.endswith(".kt"):
        found = compose_parts(text)
    else:
        found = []
    for name, exported, control, props, body, start in found:
        parts.append({"name": name, "exported": exported, "control": control, "props": props[:12],
                      "line": text.count("\n", 0, start) + 1, "shape": sorted(shape(body, path))[:120]})
    uses, examples = Counter(), {}
    if CODE.search(path):
        pattern = r"(?<!class )(?<!fun )(?<!extends )\b([A-Z]\w+)\s*[({]" if path.endswith((".swift", ".dart", ".kt")) else r"<([A-Z][\w.]*)"
        for match in re.finditer(pattern, text):
            if path.endswith(".dart") and re.match(r"\s*\(\s*\{?\s*(?:super\.|Key\?|required |this\.)", text[match.end(1):match.end(1) + 40]):
                continue  # its own constructor
            uses[match.group(1)] += 1
            lead = re.search(r"\.\w+Style\($", text[max(0, match.start() - 30):match.start()])
            examples.setdefault(match.group(1), shown(text, match.start() - (len(lead.group()) if lead else 0)))
    raw = Counter(CONTROLS[t] for t in re.findall(r"<(\w+)", text) if t in CONTROLS and t != "Button") \
        if path.endswith((".tsx", ".jsx", ".vue", ".svelte", ".astro")) else Counter()
    values = shared_values(path, text)
    known = Counter(v for kind, v in values.values() if kind == "colour")
    typed = Counter(colour(c) for c in COLOUR.findall(text)) - known
    return {"parts": parts, "uses": uses, "examples": examples, "raw": raw, "values": values,
            "typed": typed, "times": [] if values and not CODE.search(path) else times(text),
            "imports": re.findall(r"from\s+[\"']([^\"']+)[\"']", text)}


project_root = store.project_root


class Project:
    def __init__(self, cwd):
        self.root = project_root(cwd)
        self.files, self.packages, self.limited = {}, {}, False
        cache_root = os.environ.get("PLUGIN_DATA") or os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(
            tempfile.gettempdir(), "prodesign")
        with open(os.path.realpath(__file__), "rb") as f:
            version = hashlib.sha256(f.read()).hexdigest()[:8]
        cache = os.path.join(cache_root, f"parts-{hashlib.sha256(self.root.encode()).hexdigest()[:16]}-{version}.json")
        try:
            with open(cache) as f:
                old = json.load(f)
        except (OSError, ValueError):
            old = {}
        until = time.time() + MAX_SECONDS
        for folder, folders, names in os.walk(self.root):
            if self.limited or time.time() > until:
                self.limited = True
                break
            shells = {"ios", "android"} if {"package.json", "pubspec.yaml"} & set(names) else set()  # generated around the app
            folders[:] = sorted(f for f in folders if f not in SKIP_DIRS and f not in shells and not f.startswith("."))
            here = os.path.relpath(folder, self.root)
            if MANIFESTS & set(names) or any(f.endswith(".xcodeproj") for f in folders):
                self.packages[here] = self.package(folder)
            for name in sorted(names):
                if not (CODE.search(name) or VALUES.search(name)) or SKIP_FILES.search(name):
                    continue
                if len(self.files) >= MAX_FILES:
                    self.limited = True
                    break
                full, path = os.path.join(folder, name), os.path.normpath(os.path.join(here, name))
                try:
                    stat = os.stat(full)
                    stamp = [stat.st_mtime, stat.st_size]
                    if stat.st_size > MAX_BYTES:
                        continue
                    if path in old and old[path][0] == stamp:
                        self.files[path] = old[path][1]
                        continue
                    with open(full, errors="replace") as f:
                        self.files[path] = facts(path, f.read())
                    old[path] = [stamp, self.files[path]]
                except OSError:
                    continue
        os.makedirs(cache_root, exist_ok=True)
        with open(cache + ".tmp", "w") as f:
            json.dump({p: v for p, v in old.items() if p in self.files}, f)
        os.replace(cache + ".tmp", cache)

    @staticmethod
    def package(folder):
        for gradle in ("build.gradle.kts", "build.gradle"):
            if os.path.exists(os.path.join(folder, gradle)):
                with open(os.path.join(folder, gradle), errors="replace") as f:
                    text = f.read()
                needs = re.findall(r"project\(\s*(?:path\s*[:=]\s*)?[\"']:?([\w:-]+)", text) + re.findall(r"\bprojects\.([\w.]+)", text)
                return {"name": os.path.basename(folder), "needs": [re.split(r"[:.]", n)[-1] for n in needs]}
        try:
            with open(os.path.join(folder, "package.json")) as f:
                found = json.load(f)
            return {"name": found.get("name", ""), "needs": [*found.get("dependencies", {}), *found.get("devDependencies", {})]}
        except (OSError, ValueError, AttributeError):
            return {"name": "", "needs": []}

    def home(self, path):
        """The nearest package a file belongs to."""
        here = os.path.dirname(path)
        while here:
            if here in self.packages:
                return here
            here = os.path.dirname(here)
        return "."

    def reach(self, path):
        """Files this file could use: its own package, and local packages that one depends on."""
        own = self.home(path)
        needs = set(self.packages.get(own, {}).get("needs", []))
        homes = {own} | {h for h, p in self.packages.items() if p["name"] and p["name"] in needs}
        return [p for p in self.files if self.home(p) in homes and family(p) == family(path)]

    def parts(self, paths=None):
        paths = list(self.files) if paths is None else paths
        uses, places, examples = Counter(), Counter(), {}
        for path in paths:
            own = {p["name"] for p in self.files[path]["parts"]}
            for name, count in self.files[path]["uses"].items():
                uses[name] += count
                places[name] += name not in own  # a file's private helper is not the shared one
                examples.setdefault(name, []).append((path, self.files[path]["examples"].get(name, "")))
        found = []
        for path in paths:
            for part in self.files[path]["parts"]:
                name = part["name"]
                example = next((e for p, e in examples.get(name, []) if p != path), "")
                elsewhere = places[name] if part["exported"] else 0
                found.append({**part, "path": path, "uses": uses[name], "example": example,
                              "job": job_of(name, part["control"]),
                              "shared": elsewhere >= 2 or (elsewhere >= 1 and bool(SHARED_FOLDER.search(path)))})
        return sorted(found, key=lambda p: (-p["shared"], -p["uses"], p["name"]))

    def values(self, paths=None):
        found = {}
        for path in list(self.files) if paths is None else paths:
            for name, (kind, value) in self.files[path]["values"].items():
                found.setdefault(name, {"kind": kind, "value": value, "path": path})
        return found


def describe(part, example=False):
    props = f"  takes {', '.join(part['props'][:6])}" if part["props"] else ""
    text = f"  {part['name']}  {part['path']}:{part['line']}  used {part['uses']}x{props}"
    return text + (f"\n      {part['example'][:110]}" if example and part["example"] else "")


def about_report(project, homes, about, limit=8):
    wanted = set(words(about)) | set(about.lower().split())
    jobs = {JOBS[w] for w in wanted if w in JOBS}
    found, values = [], []
    for home in homes:
        paths = [p for p in project.files if project.home(p) == home]
        found += [p for p in project.parts(paths) if p["job"] in jobs or wanted & set(words(p["name"]))]
        values += [f"  {n} = {v['value']}  {v['path']}" for n, v in project.values(paths).items()
                   if wanted & set(words(n)) or v["kind"] in wanted]
    found.sort(key=lambda p: (not p["shared"], not is_plain(p["name"]), -p["uses"]))
    lines = [describe(p, example=True) for p in found[:limit]] + values[:limit]
    if len(found) > limit:
        lines.append(f"  and {len(found) - limit} more components")
    return "\n".join(lines) or f"Nothing found for \"{about}\"."


def package_report(project, home, limit):
    paths = [p for p in project.files if project.home(p) == home]
    parts, values = project.parts(paths), project.values(paths)
    shared = [p for p in parts if p["shared"]]
    lines = [describe(p) for p in shared[:limit]]
    if len(shared) > limit:
        lines.append(f"  and {len(shared) - limit} more. Narrow it: {store.command()} parts \"button\"")
    if len(parts) > len(shared):
        lines.append(f"  {len(parts) - len(shared)} more are used in one place only")
    for kind, title in (("colour", "colours"), ("time", "times"), ("motion", "motion")):
        names = [n for n, v in values.items() if v["kind"] == kind]
        if names:
            lines.append(f"  Shared {title} ({len(names)}): {', '.join(names[:8])}{' ...' if len(names) > 8 else ''}")
    known = {v["value"] for v in values.values()}
    typed = {c for p in paths for c in project.files[p]["typed"]} - known
    spread = Counter(t for p in paths for t in project.files[p]["times"] if t not in known)
    if typed:
        lines.append(f"  Colours typed in by hand: {len(typed)} different ones")
    if spread:
        lines.append(f"  Times typed in by hand: {len(spread)} different ones, mostly "
                     + ", ".join(f"{t}ms" for t, _ in spread.most_common(4)))
    return len(shared), lines


def report(cwd, about="", inside=""):
    project = Project(cwd)
    homes = Counter(project.home(p) for p in project.files)
    here = os.path.normpath(os.path.join(os.path.relpath(os.path.realpath(cwd), project.root), inside or "."))
    chosen = [h for h in homes if here == "." or h == here or h.startswith(here + os.sep)
              or (h != "." and here.startswith(h + os.sep))] or list(homes)
    if about:
        return about_report(project, chosen, about)
    newest = {h: 0 for h in chosen}
    for path in project.files:
        home = project.home(path)
        if home in newest:
            newest[home] = max(newest[home], os.path.getmtime(os.path.join(project.root, path)))
    chosen.sort(key=lambda h: -newest[h])
    lines, more = [], []
    for home in chosen:
        count, found = package_report(project, home, 12 if len(chosen) == 1 else 6)
        if not found:
            continue
        if len(more) + len([l for l in lines if not l.startswith(" ")]) < 3:
            lines += [f"{home if home != '.' else 'This project'}: {count} shared components", *found]
        else:
            more.append(f"{home} ({count})")
    if more:
        lines.append("Also here, narrow with --in: " + ", ".join(more[:8]))
    if project.limited:
        lines.append("This folder is large, so only part of it was read. Run this inside one project.")
    return "\n".join(lines) or "No components or shared values found."
