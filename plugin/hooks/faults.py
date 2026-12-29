"""Faults that can be shown, in source code and on a rendered page.

proven     measured, or certain from the code
look       suspicious, for a person or agent to judge
unchecked  what could not be looked at, said out loud
"""
import contextlib
import functools
import http.server
import os
import re
import tempfile
import threading
import time
import urllib.parse

import parts
import render

PRESSABLE = r"button|Pressable|TouchableOpacity|TouchableHighlight|TouchableWithoutFeedback"
ICON_ONLY = re.compile(r"(?i)^(?:svg|img|image|.*(?:icon|glyph|symbol)\w*)$")
HAS_NAME = re.compile(r"aria-label|accessibilityLabel|aria-labelledby|\btitle=|\{\.\.\.|aria-hidden|accessible=\{false\}|"
                      r"accessibilityElementsHidden|importantForAccessibility")


def tag_end(text, start):
    """End of an opening tag, stepping over quotes and {braces}. Returns (end, closes itself)."""
    depth, quote, i = 0, "", start
    while i < len(text):
        c = text[i]
        if quote:
            quote = "" if c == quote and text[i - 1] != "\\" else quote
        elif c in "\"'`":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        elif c == ">" and depth == 0 and text[i - 1] != "=":
            return i + 1, text[i - 1] == "/"
        i += 1
    return -1, False


def inside(text, name, start):
    """What is between an opening tag and its own closing tag, or None if it cannot be told."""
    depth = 1
    for match in re.compile(rf"<(/?){name}\b").finditer(text, start):
        if match.group(1):
            depth -= 1
            if not depth:
                return text[start:match.start()]
        else:
            end, alone = tag_end(text, match.end())
            if end < 0:
                return None
            depth += not alone
    return None


def jsx_faults(text):
    text = re.sub(r"\{/\*.*?\*/\}|/\*.*?\*/|(?<!:)//[^\n]*", lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)
    line = lambda at: text.count("\n", 0, at) + 1
    for match in re.finditer(rf"<({PRESSABLE})\b", text):
        end, alone = tag_end(text, match.end())
        attributes = text[match.end():end]
        if end < 0 or HAS_NAME.search(attributes):
            continue
        body = "" if alone else inside(text, match.group(1), end)
        if body is None or alone or HAS_NAME.search(body):
            continue
        tags = re.findall(r"<([A-Za-z][\w.]*)", body)
        words = body
        for tag in re.finditer(r"<[A-Za-z/]", body):  # what is left after removing tags is text or {code}
            stop, _ = tag_end(body, tag.end())
            words = words.replace(body[tag.start():stop], " ", 1) if stop > 0 else words
        alt = re.search(r"alt=(?:[\"'][^\"']+[\"']|\{)", body)
        icons = [t for t in tags if ICON_ONLY.match(t.split(".")[-1])]
        drawing = {"path", "circle", "rect", "line", "g", "polyline", "polygon", "Path", "Circle", "Rect", "G", "View", "span"}
        if icons and not alt and not words.strip() and all(t in drawing or t in icons for t in tags):
            yield "proven", "button without a name", f"<{match.group(1)}> with only {icons[0]}", line(match.start()), (
                "a screen reader cannot say what it does. Add " +
                ("aria-label" if match.group(1) == "button" else "accessibilityLabel"))
    for match in re.finditer(r"<img\b", text):
        end, _ = tag_end(text, match.end())
        if end > 0 and not re.search(r"\balt\b|\{\.\.\.|aria-hidden|role=\"presentation\"", text[match.end():end]):
            yield "proven", "image without a description", "<img>", line(match.start()), "add alt text, or alt=\"\" if it is decoration"
    for match in re.finditer(r"<(?:div|span|li|p)\b", text):
        end, _ = tag_end(text, match.end())
        attributes = text[match.end():end] if end > 0 else ""
        if re.search(r"\bonClick=", attributes) and not re.search(r"\brole=|tabIndex|onKey|\{\.\.\.|aria-hidden|stopPropagation", attributes):
            yield "look", "click only works with a mouse", text[match.start():match.start() + 24].split("\n")[0], line(match.start()), (
                "a keyboard cannot reach it. Use a button, or say what else does the same")


def swift_faults(text):
    line = lambda at: text.count("\n", 0, at) + 1
    for match in re.finditer(r"\.onTapGesture\b", text):
        around = text[match.start():match.start() + 500].split("\n\n")[0]
        if not re.search(r"isButton|accessibilityAction|accessibilityHidden|count:\s*2", around):
            yield "look", "tap that VoiceOver may miss", ".onTapGesture", line(match.start()), (
                "VoiceOver does not know it can be pressed. Use a Button, or add the button trait")
    fixed = [m for m in re.finditer(r"\.system\(size:\s*\d", text)]
    if fixed and not re.search(r"ScaledMetric|relativeTo:|UIFontMetrics", text):
        yield "look", "text that stays small", ".system(size:)", line(fixed[0].start()), (
            f"{len(fixed)} fixed text sizes do not grow when people ask for larger text")
    if re.search(r"repeatForever", text) and not re.search(r"(?i)reduce", text):
        at = text.index("repeatForever")
        yield "look", "may ignore reduced motion", ".repeatForever", line(at), "nothing in this file looks at reduced motion"


def spans(text, name):
    """(where, what is in its brackets, the block after them) for each use of a control."""
    for match in re.finditer(rf"(?<![\w.]){name}\(", text):
        end, inside_ = parts.closing(text, match.end() - 1)
        block = ""
        after = re.match(r"\s*\{", text[end + 1:end + 40])
        if after:
            _, block = parts.closing(text, end + after.end())
        yield match.start(), inside_, block


def quiet(text):
    """Without comments, keeping every line where it was."""
    return re.sub(r"/\*.*?\*/|(?<!:)//[^\n]*", lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)


PICTURE = r"\b(?:Icon|Image|ImageIcon|SvgPicture|FaIcon|CachedNetworkImage)\b"
PLAIN_BOX = set("Icon Image ImageIcon SvgPicture FaIcon Container Padding SizedBox Center Align DecoratedBox EdgeInsets Color BoxDecoration "
                "BorderRadius Radius Border BoxShape Size ColorFilter BlendMode Alignment BoxFit Icons CupertinoIcons Colors "
                "AssetImage NetworkImage HitTestBehavior Opacity Circle Navigator Get".split())


def dart_faults(text):
    text = quiet(text)
    line = lambda at: text.count("\n", 0, at) + 1
    for name in ("IconButton", "GestureDetector", "InkWell", "CupertinoButton"):
        for start, inside_, _ in spans(text, name):
            if re.search(r"\btooltip:|semanticLabel|semanticsLabel|Semantics|Tooltip|\bText\(|RichText|\btitle:|\blabel:", inside_):
                continue
            if re.search(r"(?:Semantics|Tooltip|ExcludeSemantics|MergeSemantics)\(", text[max(0, start - 500):start]):
                continue  # probably named from outside
            child = re.search(r"\b(?:icon|child):\s*(?:const\s+)?", inside_)
            shown_ = inside_[child.end():] if child else ""
            if not re.search(r"\bon(?:Pressed|Tap)\b", inside_) or not re.match(r"[A-Z]", shown_):
                continue
            end, _ = parts.closing(shown_, shown_.find("(")) if "(" in shown_ else (0, "")
            used = set(re.findall(r"\b([A-Z]\w+)(?=[(.])", shown_[:end + 1]))
            if re.search(PICTURE, shown_[:end + 1]) and used <= PLAIN_BOX:
                yield "proven", "button without a name", f"{name} with only a picture", line(start), (
                    "a screen reader cannot say what it does. Add " + ("tooltip" if name == "IconButton" else "a Semantics label"))
    if re.search(r"\.repeat\(", text) and not re.search(r"disableAnimations|(?i:reduce)", text):
        yield "look", "may ignore reduced motion", ".repeat()", line(text.index(".repeat(")), "nothing in this file looks at reduced motion"
    fixed = re.search(r"textScaleFactor:\s*1(?:\.0)?\b|TextScaler\.noScaling", text)
    if fixed:
        yield "proven", "text cannot grow", fixed.group(), line(fixed.start()), "people who ask for larger text do not get it"


def compose_faults(text):
    text = quiet(text)
    line = lambda at: text.count("\n", 0, at) + 1
    for name in ("IconButton", "FilledIconButton", "FloatingActionButton"):
        for start, inside_, block in spans(text, name):
            if re.search(r"semantics|contentDescription\s*=(?!\s*null)|onClickLabel|\bText\(", inside_ + block):
                continue
            pictures = [p for kind in ("Icon", "Image", "AsyncImage") for p in spans(block, kind)]
            others = set(re.findall(r"(?<![\w.])([A-Z]\w+)\s*[({]", block)) - {"Icon", "Image", "AsyncImage", "Box", "Modifier", "Color"}
            if pictures and not others and all(second(inner) == "null" for _, inner, _ in pictures):
                yield "proven", "button without a name", f"{name} with only an icon", line(start), (
                    "TalkBack cannot say what it does. Give the icon a contentDescription")
    if "infiniteRepeatable" in text and not re.search(r"(?i)reduce|ANIMATOR_DURATION_SCALE", text):
        yield "look", "may ignore reduced motion", "infiniteRepeatable", line(text.index("infiniteRepeatable")), (
            "nothing in this file looks at reduced motion")


def second(arguments):
    """An icon's description: by name, or the second value."""
    named = re.search(r"\bcontentDescription\s*=\s*(\w+)", arguments)
    if named:
        return named.group(1)
    depth, pieces, piece = 0, [], ""
    for c in arguments:
        depth += (c in "({[") - (c in ")}]")
        if c == "," and not depth:
            pieces.append(piece)
            piece = ""
        else:
            piece += c
    pieces.append(piece)
    return pieces[1].strip() if len(pieces) > 1 else ""


def in_source(path, text):
    if path.endswith((".tsx", ".jsx")):
        return list(jsx_faults(text))
    if path.endswith(".swift"):
        return list(swift_faults(text))
    if path.endswith(".dart"):
        return list(dart_faults(text))
    if path.endswith(".kt"):
        return list(compose_faults(text))
    return []


def new_in_source(path, old, new):
    """Only faults this change brought in, counted by kind and place."""
    before = [f[:3] for f in in_source(path, old)]
    found = []
    for fault in in_source(path, new):
        if fault[:3] in before:
            before.remove(fault[:3])
        else:
            found.append({"kind": fault[0], "rule": fault[1], "where": f"{path}:{fault[3]} {fault[2]}", "text": "",
                          "detail": fault[4]})
    return found


def say(fault):
    text = f" \"{fault['text']}\"" if fault.get("text") else ""
    view = f" ({fault['view']})" if fault.get("view") else ""
    return f"  {fault['rule']}: {fault['where']}{text}. {fault['detail']}{view}"


def address(page):
    if re.match(r"(?:https?|file)://", page):
        return page
    return "file://" + os.path.realpath(page) if os.path.exists(page) else "http://" + page


class Quietly(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


@contextlib.contextmanager
def served(page):
    """The address to open. An HTML file is served for a moment, to this computer only, because a page opened as a file
    cannot ask for data or send anything."""
    url = address(page)
    if not url.startswith("file://"):
        yield url
        return
    path = os.path.realpath(urllib.parse.unquote(url[7:].split("#")[0].split("?")[0]))
    root = parts.project_root(os.path.dirname(path))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quietly, directory=root))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/{urllib.parse.quote(os.path.relpath(path, root))}"
    finally:
        server.shutdown()
        server.server_close()


def report(url, limit=12, size=None):
    """The answer to `prodesign check`. Never a score, never the word passed."""
    url = address(url)
    pictures = os.path.join(tempfile.gettempdir(), "prodesign", "pictures", time.strftime("%H%M%S"))
    try:
        found = render.measure(url, pictures, size=size)
    except (render.CannotOpen, OSError) as error:
        return f"NOT CHECKED. The page could not be measured: {error}\nSay this to the user instead of calling it checked.", 2
    lines = []
    for kind, title in (("proven", "PROVEN"), ("look", "LOOK")):
        lines.append(f"{title} {len(found[kind])}" + (", worth a look, not certain" if kind == "look" and found[kind] else ""))
        lines += [say(f) for f in found[kind][:limit]]
        if len(found[kind]) > limit:
            lines.append(f"  and {len(found[kind]) - limit} more")
    lines.append("NOT CHECKED")
    lines += [f"  {why}: {count}" for why, count in found["unchecked"].items()]
    lines += ["  states you did not open, such as errors, empty lists, menus and signed-in pages",
              "  whether it is clear, useful or good-looking. Open the pictures and judge",
              "Measured at " + ", ".join(found["views"]) + ".",
              "Pictures: " + " ".join(found["pictures"])]
    return "\n".join(lines), 1 if found["proven"] else 0


def is_web(project, path):
    """A web app that has to be running before it can be measured."""
    needs = set(project.packages.get(project.home(path), {}).get("needs", []))
    return bool(needs & {"react-dom", "next", "astro", "vue", "nuxt", "svelte", "@sveltejs/kit", "solid-js", "preact"}) \
        and "react-native" not in needs and bool(parts.CODE.search(path) or path.endswith((".css", ".scss")))
