"""A private, evidence-based audit. Questions and kinds live in skills/audit."""
import base64
import contextlib
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

import store

SKILLS = Path(__file__).resolve().parents[1] / "skills"
AUDIT = SKILLS / "audit"


def add(commands):
    parser = commands.add_parser("audit", help="review a product one area at a time")
    parser.set_defaults(run=run)
    steps = parser.add_subparsers(dest="step", required=True)
    start = steps.add_parser("start", help="list kinds or start a private audit")
    start.add_argument("request", nargs="?")
    for name in ("kind", "about", "goal"):
        start.add_argument("--" + name)
    start.add_argument("--area", action="append", default=[], help="add another area")
    start.add_argument("--skip", action="append", default=[], metavar="'area: reason'")
    steps.add_parser("next", help="read one open area").add_argument("--area")
    finding = steps.add_parser("add", help="record a finding or recheck", description=(
        "Give area, title, where, seen (picture path, file:line, {command,result} or a list), "
        "happens, because {kind,ref}, weight (blocks, hurts or polish), weight_because, repair, "
        "repair_because, sure (tried, measured, seen, read or guess), check and effort (small, medium or large). "
        "Use rule (skill/file), decision (ID), measured (value and limit), platform (source) or judgement "
        "(include whose) for because.kind. Optional reach and frequency are integers. Name conflicting "
        "decision IDs in conflicts. Reuse the same reason and title to add a place. For a recheck give id, "
        "status (gone, still there or changed), fresh seen and any revised fields."))
    source = finding.add_mutually_exclusive_group(required=True)
    source.add_argument("finding", nargs="?", metavar="JSON")
    source.add_argument("--file", type=Path)
    done = steps.add_parser("done", help="record what was checked and what works")
    done.add_argument("area")
    done.add_argument("--looked", required=True)
    done.add_argument("--good", required=True)
    done.add_argument("--not", dest="missing", default="")
    join = steps.add_parser("join", help="combine findings with one cause under the first ID")
    join.add_argument("ids", nargs="+", metavar="ID")
    join.add_argument("--because", required=True, help="what makes these one problem")
    report = steps.add_parser("report", help="write the current report")
    report.add_argument("--html", action="store_true")
    report.add_argument("--summary", help="save the overall problem in one sentence for this round")
    report.add_argument("--keep", action="append", help="what works and why, repeat to list several")
    report.add_argument("--ask", action="append", help="a decision for the owner, repeat to list several")
    steps.add_parser("again", help="recheck the last audit in a new round")


def area_file(area):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", area):
        raise ValueError(f"Unknown area {area!r}.")
    path = AUDIT / "areas" / (area + ".md")
    if not path.is_file():
        raise ValueError(f"No questions found for {area}.")
    return path


def start(args):
    kinds = json.loads((AUDIT / "kinds.json").read_text(encoding="utf-8"))
    if not args.kind:
        for key, kind in kinds.items():
            print(f"{key}  {kind['title']} — {kind['for']}")
        return
    if args.kind not in kinds:
        raise ValueError("Choose --kind from " + ", ".join(kinds) + ".")
    if not all(s and s.strip() for s in (args.request, args.about, args.goal)):
        raise ValueError("Give the request, --about and --goal to start an audit.")
    kind = kinds[args.kind]
    areas = list(dict.fromkeys(kind["areas"] + args.area))
    skipped = {}
    for spec in args.skip:
        name, _, why = spec.partition(":")
        if name.strip() not in areas or not why.strip():
            raise ValueError("Give --skip as 'area: reason' for an area in this audit.")
        skipped[name.strip()] = why.strip()
    for name in areas:
        if name not in skipped:
            area_file(name)
    return dict(request=args.request, kind=args.kind, about=args.about, goal=args.goal,
                title=kind["title"], areas=areas, skipped=skipped, conditions=kind.get("if", {}),
                done={}, findings=[], round=1, serial=0)


def open_areas(data):
    return [a for a in data["areas"] if a not in data["done"] and a not in data["skipped"]]


def show_area(data, area):
    available = open_areas(data)
    if not area and not available:
        pending = [f for f in data["findings"] if f.get("status") == "pending"]
        for f in pending:
            print("Recheck", f["id"], f["title"], f["where"])
        if not pending:
            print(f"All areas closed. Run {store.command()} audit report.")
        return
    area = area or available[0]
    if area not in available:
        raise ValueError("Choose an open area in this audit.")
    path = area_file(area)
    print(path, data["about"], data["goal"], sep="\n")
    if area in data["conditions"]:
        print(data["conditions"][area])
    owners = data["owners"]
    print("Owner", owners["areas"].get(area) or owners["lead"] or "unspecified")
    for d in data["decisions"]:
        print(d["id"], d["text"])
    for item in data["findings"]:
        print(item["id"], item.get("status", ""), item["title"], "·", item["where"])
    print(path.read_text(encoding="utf-8"))


def save(path, content):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write(content)
    os.replace(tmp.name, path)


def private_dir(path):
    if path.is_symlink():
        raise ValueError(f"Use a local {path.name} directory without symbolic links.")
    path.mkdir(mode=0o700, exist_ok=True)
    return path


def image_type(raw):
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if raw.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if raw.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        return "webp"
    raise ValueError("Use a PNG, JPEG, GIF or WebP picture.")


def evidence(seen, directory):
    items = seen if isinstance(seen, list) else [seen]
    if not items:
        raise ValueError("Give evidence in seen.")
    result, pictures = [], {}
    root = directory.parents[2]
    for item in items:
        if isinstance(item, dict) and all(isinstance(item.get(k), str) and item[k].strip()
                                          for k in ("command", "result")):
            result.append(dict(command=item["command"], result=item["result"]))
            continue
        if not isinstance(item, str) or not item.strip():
            raise ValueError("Give seen as a picture, file:line or an object with command and result.")
        match = re.fullmatch(r"(.+):(\d+)", item)
        path = Path(match[1] if match else item)
        if not path.is_absolute() and not path.is_file():
            path = root / path
        if not path.is_file():
            raise ValueError(f"Evidence not found at {item!r}.")
        if match:
            if root not in path.resolve().parents:
                raise ValueError("Point to a line in this project.")
            with path.open("rb") as source:
                if not any(n == int(match[2]) for n, _ in enumerate(source, 1)):
                    raise ValueError(f"No such line at {item!r}.")
            result.append(item)
        else:
            raw = path.read_bytes()
            key = "images/" + hashlib.sha256(raw).hexdigest()[:20] + "." + image_type(raw)
            pictures[key] = raw
            result.append(key)
    if pictures:
        private_dir(directory / "images")
        for key, raw in pictures.items():
            save(directory / key, raw)
    return result


def thumbnail(path):
    """Embed a bounded JPEG on macOS, or the original when conversion is unavailable."""
    import struct
    import subprocess

    raw = path.read_bytes()
    kind = image_type(raw)
    if sys.platform == "darwin":
        def sips(*options):
            return subprocess.run(["/usr/bin/sips", *options], check=True, capture_output=True, timeout=8).stdout

        try:
            if kind == "png" and len(raw) >= 24:
                width, height = struct.unpack(">II", raw[16:24])
            else:
                info = sips("-g", "pixelWidth", "-g", "pixelHeight", path)
                width, height = map(int, re.findall(rb"pixel(?:Width|Height):\s*([1-9]\d*)", info))
            if not width or not height:
                raise ValueError("Invalid image dimensions.")
            longest = max(width, height)
            size = min(longest, 520 * longest // width, 1130)
            with tempfile.TemporaryDirectory() as tmp:
                for edge, quality in ((size, 72), (min(size, 800), 60), (min(size, 500), 45)):
                    target = Path(tmp) / f"preview-{quality}.jpg"
                    sips("-Z", str(edge), "-s", "format", "jpeg", "-s", "formatOptions",
                         str(quality), path, "--out", target)
                    jpeg = target.read_bytes()
                    if not (len(jpeg) > 128 and jpeg.startswith(b"\xff\xd8\xff") and jpeg.endswith(b"\xff\xd9")):
                        break
                    if len(jpeg) <= 120_000:
                        if len(jpeg) < len(raw):
                            raw, kind = jpeg, "jpeg"
                        break
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    return "data:image/" + kind + ";base64," + base64.b64encode(raw).decode("ascii")


def picture(directory, key, html):
    if not re.fullmatch(r"images/[0-9a-f]{20}\.(png|jpeg|gif|webp)", key):
        return ""
    path = directory / key
    if path.resolve() != path or not path.is_file():
        raise ValueError("Restore the missing local picture before exporting this report.")
    if not html:
        return key
    return thumbnail(path)


def audit_rule_exists(ref):
    path = Path(ref)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        return False
    try:
        root = SKILLS.resolve()
        skill = root / path.parts[0]
        choices = [root / path] if len(path.parts) > 1 else [skill / "SKILL.md"]
        if len(path.parts) == 2:
            choices.append(skill / "references" / path.name)
        choices += [p.with_suffix(".md") for p in choices if not p.suffix]
        return any(root in p.resolve().parents and p.is_file() for p in choices)
    except (OSError, RuntimeError, ValueError):
        return False


def opposes_choice(decision, repair):
    """Catch direct recommendations only. Removing a banned thing is fine."""
    if decision.get("by") != "user":
        return False
    ban = re.match(r"(?:please )?(?:(?:do not|don['’]t|never) (?:use|add|show|include)|no|avoid) (.+)",
                   decision["text"].strip().casefold())
    for clause in re.split(r"[;!\n]|[.,] +|\band then\b", repair.casefold()):
        proposal = re.match(r"(?:use|add|apply|enable|show|include|introduce|install|switch to|replace .+? with) (.+)",
                            clause.strip())
        if not proposal:
            continue
        target = re.split(r"\b(?:without|instead of|rather than|except|to avoid|to remove)\b", proposal[1])[0]
        if ban:
            phrase = re.sub(r"^(?:a|an|the) ", "", ban[1].strip(" .!'\"‘’“”`"))
            if phrase and re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", target):
                return True
        if decision.get("never"):
            try:
                if re.search(decision["never"], target, re.I):
                    return True
            except re.error:
                raise ValueError(f"Correct the invalid pattern in decision {decision['id']}.") from None
    return False


def validate_finding(item, decisions):
    def filled(value):
        return isinstance(value, str) and bool(value.strip())

    def words(text):
        return re.findall(r"\w+", text.casefold())

    if not isinstance(item, dict):
        raise ValueError("Give the finding as one JSON object.")
    for key in ("area", "title", "where", "happens", "weight_because", "repair", "repair_because", "check"):
        if not filled(item.get(key)):
            raise ValueError(f"Give {key} as nonempty text.")
    because = item.get("because")
    if not isinstance(because, dict) or not filled(because.get("ref")):
        raise ValueError("Give because as an object with kind and a written ref.")
    kind, ref = because.get("kind"), because["ref"]
    for name, value, options in (
        ("because.kind", kind, "rule decision measured platform judgement"),
        ("weight", item.get("weight"), "blocks hurts polish"),
        ("sure", item.get("sure"), "tried measured seen read guess"),
        ("effort", item.get("effort"), "small medium large"),
    ):
        if value not in options.split():
            raise ValueError(f"Choose {name} from {', '.join(options.split())}.")
    for key in ("reach", "frequency"):
        if key in item and (type(item[key]) is not int or item[key] < 0):
            raise ValueError(f"Give {key} as a nonnegative integer or leave it out.")
    if "reason" in because and (not filled(because["reason"]) or
                                 words(because["reason"]) == words(item["title"])):
        raise ValueError("Explain the reason without repeating the title.")
    for key, reason in (("happens", item["happens"]), ("because.ref", ref),
                        ("weight_because", item["weight_because"]), ("repair_because", item["repair_because"])):
        if words(re.sub(r"^because\s+", "", reason.strip(), flags=re.I)) == words(item["title"]):
            raise ValueError(f"Explain {key} in your own words instead of repeating the title.")
    if words(item["repair_because"]) == words(item["repair"]):
        raise ValueError("Explain why the repair helps instead of repeating it.")
    if item["weight"] == "blocks" and (kind == "judgement" or item["sure"] == "guess"):
        raise ValueError("A guess or judgement cannot have weight blocks.")
    if kind == "judgement" and not filled(because.get("whose")):
        raise ValueError("Name whose judgement this is in because.whose.")
    if kind != "judgement" and re.search(r"\b(?:i prefer|my taste|looks ugly|looks prettier|more stylish)\b", ref, re.I):
        raise ValueError("Use judgement for taste and name whose judgement it is.")
    if kind == "rule" and not audit_rule_exists(ref):
        raise ValueError("Point because.ref to an existing skill or file within a skill.")
    if kind == "measured" and len(re.findall(r"\d+(?:[.,:]\d+)*", ref)) < 2:
        raise ValueError("Give both the measured value and its limit in because.ref.")
    ids = {d["id"] for d in decisions}
    if kind == "decision" and ref not in ids:
        raise ValueError("Use a current decision ID in because.ref.")
    conflicts = item.get("conflicts", [])
    if not isinstance(conflicts, list) or any(not filled(c) or c not in ids for c in conflicts):
        raise ValueError("Give conflicts as a list of current decision IDs.")
    for decision in decisions:
        if decision["id"] not in conflicts and opposes_choice(decision, item["repair"]):
            raise ValueError(f"Respect decision {decision['id']} or name it in conflicts.")


def overlaps(findings):
    """Report shared source lines, without deciding which findings have the same cause."""
    lines = r":([1-9][0-9]{0,9})(?:[-–]([1-9][0-9]{0,9}))?(?![\w–-])"
    location = re.compile(r"""(?:^|[\s(`"',;])((?!\()[\w./@+\[\]()-]+\.[\w-]+)""" + lines)
    events = {}
    for f in findings:
        if f.get("status") in ("pending", "gone"):
            continue
        for place in [f] + f.get("places", []):
            if place.get("seen") == []:  # A previous location without evidence in this round.
                continue
            refs = location.findall(place.get("where", ""))
            seen = place.get("seen", [])
            for value in seen if isinstance(seen, list) else [seen]:
                if isinstance(value, str):
                    match = re.fullmatch(r"(.+)" + lines, value)
                    if match:
                        refs.append(match.groups())
            for path, start, end in refs:
                lo, hi = int(start), int(end or start)
                if hi >= lo:
                    changes = events.setdefault(path.removeprefix("./"), {})
                    changes.setdefault(lo, []).append((f["id"], 1))
                    changes.setdefault(hi + 1, []).append((f["id"], -1))

    # Count overlapping references within one finding once, even for very long ranges.
    result = []
    for path, changes in sorted(events.items()):
        counts, group, start = {}, [], 0
        for line, changes_here in sorted(changes.items()):
            for fid, delta in changes_here:
                counts[fid] = counts.get(fid, 0) + delta
                if not counts[fid]:
                    del counts[fid]
            current = sorted(counts, key=lambda fid: (len(fid), fid))
            if current != group:
                if len(group) > 1:
                    end = f"-{line - 1}" if line > start + 1 else ""
                    result.append((f"{path}:{start}{end}", group))
                group, start = current, line
    return result


def report_text(data, directory, html=False):
    """Use the same reading order and evidence in both report formats."""
    from html import escape

    out = []
    emit = out.append

    def text(value):
        value = str(value).replace("\r\n", "\n").replace("\r", "\n")
        if html:
            return escape(value).replace("\n", "<br>")
        value = re.sub(r"([\\`*_\[\]#|~!])", r"\\\1", escape(value, quote=False))
        return "  \n".join(re.sub(r"^(\s*\d*)([-+=.)])(?=\s|$)", r"\1\\\2", s) for s in value.split("\n"))

    def heading(n, title):
        emit(f"<h{n}>{text(title)}</h{n}>" if html else "#" * n + " " + text(title))

    def line(label, value):
        if value is not None and value != "":
            emit(f"<p><strong>{text(label)}</strong> {text(value)}</p>" if html else f"**{text(label)}** {text(value)}")

    images = {}

    def evidence(seen, where, preview=False):
        for item in seen:
            if isinstance(item, dict):
                code = "$ " + item["command"] + "\n" + str(item["result"])
                if html:
                    emit(f"<pre>{escape(code)}</pre>")
                else:
                    fence = "`" * (1 + max([2] + [len(m) for m in re.findall("`+", code)]))
                    emit(f"{fence}\n{code}\n{fence}")
                continue
            if html and item in images and not preview:
                emit(f'<p><a href="#{images[item][0]}">See picture · {text(where)}</a></p>')
                continue
            src = images[item][1] if item in images else picture(directory, item, html)
            if src:
                if html:
                    anchor = f'pic-{len(images) + 1}'
                    attr = '' if item in images else f' id="{anchor}"'
                    target, _ = images.setdefault(item, (anchor, src))
                    emit(f'<figure{attr}><a href="#{target}" aria-label="Enlarge picture · {escape(where)}">'
                         f'<img src="{src}" alt="{escape(where)}"></a>'
                         f'<figcaption>{text(where)}</figcaption></figure>')
                else:
                    emit(f"![{text(where)}](<{src}>)")
            else:
                line("Evidence", item)

    if html:
        emit('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">')
        emit(f'<title>{escape(data["title"])} · Audit</title>')
        emit("""<style>
*{box-sizing:border-box}body{background:#f8f8f4;color:#172e2c;font:1rem/1.55 system-ui,sans-serif;margin:0;overflow-wrap:anywhere}
main{max-width:52rem;margin:auto;padding:clamp(1rem,5vw,3rem) 5vw 5rem;border-top:6px solid #006453}
h1,h2,h3{line-height:1.16;letter-spacing:-.025em;text-wrap:pretty}
h1{font:normal clamp(2.2rem,6vw,3.8rem)/1.04 Georgia,serif;margin:.3em 0 .6em}
h2{margin:2em 0 .6em;padding-top:.65em;border-top:2px solid;font-size:1.55rem}
h3{margin:.35rem 0 1rem;font-size:1.26rem}p{margin:.55rem 0}strong{color:#00594c;margin-right:.35em}
aside{color:#92350e;font-weight:bold}small{letter-spacing:.06em;text-transform:uppercase;color:#345e56;font-weight:650}
article{display:flow-root;padding:.65rem 0 1.3rem}article+article{border-top:1px solid #b9cbc4;padding-top:1.5rem}
pre{white-space:pre-wrap;background:#e7eeea;padding:.8rem;font-size:.91rem;overflow:auto}
figure{margin:.25rem 0 1rem 1.3rem;float:right;clear:right;width:32%}img{display:block;max-width:100%;max-height:19rem}
figcaption{font-size:.8rem;color:#46635d;margin-top:.25rem}
a{color:#00594c;text-underline-offset:.2em}a:focus-visible{outline:3px solid #92350e}
section{display:flow-root;border-bottom:1px solid #b9cbc4;padding:1rem 0}
section figure{width:23%}section img{max-height:13rem}
figure:target{float:none;width:100%;margin:1rem 0}figure:target img{max-height:none}
article:target{border-left:3px solid #006453;padding-left:1rem}
@media(max-width:36rem){figure,section figure{float:none;width:100%;margin:.75rem 0}img,section img{max-height:16rem}}
@media print{body{background:white}main{padding:0}figure,pre,h3{break-inside:avoid}h2,h3{break-after:avoid}}
</style><body><main>""")
    if data["incomplete"]:
        emit("<aside>INCOMPLETE</aside>" if html else "**INCOMPLETE**")
    heading(1, data["title"])
    meta = f'{data["kind"]} · Round {data["round"]}'
    emit(f"<small>{text(meta)}</small>" if html else text(meta))
    done, skipped = data["done"], data["skipped"]
    untested = [a for a in data["areas"] if a not in done and a not in skipped]
    active, pending, gone = [], [], []
    for finding in data["findings"]:
        group = {"pending": pending, "gone": gone}.get(finding.get("status"), active)
        group.append(finding)
    brief = data.get("brief", {})
    if active:
        areas = list(dict.fromkeys(f["area"].replace("-", " ") for f in active[:5]))
        summary = f'The leading issue across {", ".join(areas)} is “{active[0]["title"].rstrip(".")}”.'
    else:
        summary = "No current findings confirmed." if pending or untested else "No active findings recorded."
    line("Overall", brief.get("summary", summary))
    if active:
        heading(2, "What matters most")
    for f in active[:5]:
        if html:
            emit("<section>")
        photos = [(s, p["where"]) for p in f["places"] for s in p["seen"]
                  if isinstance(s, str) and s.startswith("images/")]
        if photos:
            image, where = photos[0]
            evidence([image], where, preview=True)
        heading(3, f'{f["id"]} · {f["title"]}')
        line(f'{f["weight"].capitalize()} · {f["sure"]}', f["happens"])
        if not photos:
            first = f["seen"][0]
            line("Evidence", first["command"] + " · " + first["result"] if isinstance(first, dict) else first)
        if html:
            emit(f'<a href="#detail-{escape(f["id"])}">Evidence and repair for {text(f["id"])}</a></section>')

    heading(2, "What to keep")
    if "keep" in brief:
        for value in brief["keep"]:
            line("Keep", value)
    elif done:
        for area, details in list(done.items())[:3]:
            line(area, details["good"])
    else:
        line("Pending", "No strengths recorded yet.")
    heading(2, "Decisions for " + (data.get("owners", {}).get("lead") or "the owner"))
    if "ask" in brief:
        for question in brief["ask"]:
            line("Decision", question)
    else:
        choices = [f for f in active if f.get("conflicts") or f["because"]["kind"] == "judgement"]
        choices.sort(key=lambda f: not f.get("conflicts"))
        if not choices:
            line("Decisions", "None flagged.")
        decisions = {d["id"]: d["text"] for d in data.get("decisions", [])}
        for f in choices[:3]:
            if f.get("conflicts"):
                current = " ".join(f'{key} · {decisions.get(key, "")}' for key in f["conflicts"])
                line(f["id"] + " · Keep this decision?", current)
            else:
                line(f["id"] + " · Judgement by " + f["because"]["whose"], f["title"])
            line("Make this change?", f["repair"])
        if len(choices) > 3:
            line("Also review", ", ".join(f["id"] for f in choices[3:]))

    line("Request", data["request"])
    line("Scope", data["about"])
    line("Goal", data["goal"])
    line("Coverage", f'{len(done)} reviewed · {len(untested)} open · {len(skipped)} skipped')
    hints = overlaps(active)
    if hints:
        heading(2, "Possible joins")
        line("Shared lines", f'Check the cause before joining with {store.command()} audit join ID ID --because "reason".')
        for location, ids in hints:
            line(location, ", ".join(ids))

    for group, label in ((active, "All findings"), (pending, "Pending recheck"), (gone, "Gone")):
        if not group:
            continue
        heading(2, label)
        for f in group:
            if html:
                emit(f'<article id="detail-{escape(f["id"])}">')
            meta = " · ".join(filter(None, [f["id"], f["area"], f["weight"], f.get("status")]))
            emit(f"<small>{text(meta)}</small>" if html else text(meta))
            heading(3, f["title"])
            line("Impact", f["happens"])
            for join in f.get("joins", []):
                line("Joined " + ", ".join(join["ids"]), join["because"])
            for place in f["places"]:
                label = "Previous location" if f.get("status") == "pending" or not place["seen"] else "Where"
                if place["area"] != f["area"]:
                    label += " · " + place["area"]
                line(label, place["where"])
                evidence(place["seen"], place["where"])
            reason = f["because"]
            line("Basis", f'{reason["kind"]} · {reason["ref"]}')
            line("Judgement by", reason.get("whose"))
            line("Reason", reason.get("reason"))
            if f.get("conflicts"):
                line("Conflicting decisions", ", ".join(f["conflicts"]))
            line("Why this priority", f["weight_because"])
            line("Reach", f.get("reach"))
            line("Frequency", f.get("frequency"))
            line("Confidence", f["sure"])
            line("Original repair" if group is gone else "Repair", f["repair"])
            line("Why this repair", f["repair_because"])
            line("Effort", f["effort"])
            line("How to verify", f["check"])
            if html:
                emit("</article>")

    if done:
        heading(2, "What was checked")
        for area, details in done.items():
            line(area, details["looked"])
            line("Keep", details["good"])
    if skipped:
        heading(2, "Skipped on purpose")
        for area, why in skipped.items():
            line(area, why)
    if untested:
        heading(2, "Areas still open")
        emit(", ".join(map(text, untested)))
    if any(d.get("not") for d in done.values()):
        heading(2, "What still needs testing")
        for area, details in done.items():
            line(area, details.get("not"))
    if html:
        emit("</main></body></html>")
    return ("\n" if html else "\n\n").join(out) + "\n"


def rank(f):
    return (("blocks", "hurts", "polish").index(f["weight"]), -f.get("reach", 0),
            -f.get("frequency", 0), ("tried", "measured", "seen", "read", "guess").index(f["sure"]),
            ("small", "medium", "large").index(f["effort"]))


def same_cause(item, other):
    def cause(f):
        reason = f["because"]
        parts = (reason["kind"], reason["ref"], reason.get("whose"), reason.get("reason") or f["title"])
        return [" ".join(str(part).casefold().split()) for part in parts]
    return cause(item) == cause(other)


def join_findings(data, ids, because):
    """Keep the strongest finding intact, plus the original records for later review."""
    if len(set(ids)) != len(ids) or len(ids) < 2 or not because.strip():
        raise ValueError("Give at least two different finding IDs and explain their shared cause with --because.")
    findings = data["findings"]
    by_id = {f["id"]: f for f in findings}
    for fid in ids:
        if fid not in by_id or by_id[fid].get("status") in ("pending", "gone"):
            raise ValueError(f"Choose an active finding instead of {fid}.")
    members = [by_id[fid] for fid in ids]
    primary = min(members, key=rank)
    # Keep the primary location first so that a subsequent recheck updates its evidence.
    places = [p for f in [primary] + [m for m in members if m is not primary] for p in f["places"]]
    conflicts = sorted({key for f in members for key in f.get("conflicts", [])})
    history = [entry for f in members for entry in f.get("joins", [])]
    history.append({"ids": ids, "because": because.strip()})
    combined = dict(primary, id=ids[0], places=places, conflicts=conflicts, joins=history)
    data.setdefault("join_history", []).append([{k: v for k, v in f.items() if k != "joins"} for f in members])
    data["findings"] = [combined if f["id"] == ids[0] else f
                        for f in findings if f["id"] not in ids[1:]]
    return f"Joined under {ids[0]} · {primary['title']}"


def record(data, directory, item):
    if not isinstance(item, dict) or "places" in item or "joins" in item:
        raise ValueError("Give one finding with where and seen.")
    findings = data["findings"]
    if "id" in item:
        old = next((f for f in findings if f["id"] == item["id"]), None)
        if not old or old.get("status") != "pending":
            raise ValueError("Give the ID of a finding awaiting recheck.")
        if item.get("status") not in ("gone", "still there", "changed"):
            raise ValueError("Choose gone, still there or changed.")
        merged = {**old, **item}
        if item["status"] == "changed" and not any(
                k in old and merged[k] != old[k] for k in item if k not in ("seen", "status")):
            raise ValueError("Give the revised fields for a changed finding.")
        if merged["area"] != old["area"]:
            raise ValueError("Keep the original area for a recheck.")
        if item["status"] != "gone":
            validate_finding(merged, data["decisions"])
        elif set(item) - {"id", "status", "seen"}:
            raise ValueError("For a gone finding give only id, status and seen.")
        merged["seen"] = evidence(item.get("seen"), directory)
        # The previous round retains its evidence. Never show it as a new observation.
        merged["places"][0].update(where=merged["where"], seen=merged["seen"])
        for place in merged["places"][1:]:
            place["seen"] = []
        old.update(merged)
        return old["id"]
    if "status" in item:
        raise ValueError("Give the finding ID for a recheck.")
    validate_finding(item, data["decisions"])
    if item["area"] not in open_areas(data):
        raise ValueError("Give an open area from this audit.")
    group = next((f for f in findings if f.get("status") != "gone" and same_cause(item, f)), None)
    if group:
        if group.get("status") == "pending":
            raise ValueError(f"Recheck {group['id']} with id, status and seen first.")
        if any(p["where"].strip().casefold() == item["where"].strip().casefold() for p in group["places"]):
            raise ValueError(f"Already in {group['id']}, give another where and seen to add a place.")
    item["seen"] = evidence(item.get("seen"), directory)
    place = {k: item[k] for k in ("area", "where", "seen")}
    if group:
        group["places"].append(place)
        group["conflicts"] = sorted(set(group.get("conflicts", [])) | set(item.get("conflicts", [])))
        if rank(item) < rank(group):
            for key in ("weight", "weight_because", "reach", "frequency", "effort", "sure", "happens"):
                if key in item:
                    group[key] = item[key]
        return group["id"]
    data["serial"] += 1
    item.update(id=f"F{data['serial']}", places=[place])
    findings.append(item)
    return item["id"]


def latest(audits):
    candidates = [p for p in audits.iterdir() if re.fullmatch(r"\d{4}-\d\d-\d\d-\d+", p.name)
                  and not p.is_symlink() and (p / "audit.json").is_file()]
    if not candidates:
        raise ValueError(f"Run {store.command()} audit start first.")
    return max(candidates, key=lambda p: (p.name[:10], int(p.name[11:])))


def begin(audits, data):
    folder = str(audits.parent)
    data["decisions"] = store.decisions(folder) + store.decisions(store.personal())
    data["owners"] = store.owners(folder)
    day = datetime.date.today().isoformat()
    n = 1 + max((int(p.name[11:]) for p in audits.glob(day + "-*") if p.name[11:].isdigit()), default=0)
    directory = audits / f"{day}-{n}"
    directory.mkdir(mode=0o700)
    return directory


def execute(args, audits, data):
    if args.step == "start":
        directory = begin(audits, data)
    else:
        directory = latest(audits)
        data = json.loads((directory / "audit.json").read_text(encoding="utf-8"))
    if args.step == "again":
        previous = directory
        directory = begin(audits, data)
        data["round"] += 1
        data["done"] = {}
        data.pop("brief", None)
        data.pop("join_history", None)
        data["findings"] = [f for f in data["findings"] if f.get("status") != "gone"]
        for f in data["findings"]:
            f["status"] = "pending"
            for value in (s for p in f["places"] for s in p["seen"]):
                if isinstance(value, str) and picture(previous, value, False):
                    private_dir(directory / "images")
                    save(directory / value, (previous / value).read_bytes())
    if args.step in ("start", "again"):
        message = [str(directory)]
        for a in data["areas"]:
            note = "Skipped — " + data["skipped"][a] if a in data["skipped"] else data["conditions"].get(a, "")
            message.append(f"{a}  {note}".strip())
        message.extend(f"Recheck {f['id']}  {f['title']}" for f in data["findings"])
        message = "\n".join(message)
    elif args.step == "next":
        return show_area(data, args.area)
    elif args.step == "add":
        raw = args.file.read_text(encoding="utf-8") if args.file else args.finding
        message = record(data, directory, json.loads(raw))
    elif args.step == "join":
        message = join_findings(data, args.ids, args.because)
    elif args.step == "done":
        if args.area not in open_areas(data):
            raise ValueError("Choose an open area in this audit.")
        if not args.looked.strip() or not args.good.strip():
            raise ValueError("Give what you looked at and what should stay with its reason.")
        data["done"][args.area] = {"looked": args.looked, "good": args.good, "not": args.missing}
        message = f"Closed {args.area}."
    elif args.step == "report":
        edits = {k: getattr(args, k) for k in ("summary", "keep", "ask") if getattr(args, k) is not None}
        for key, value in edits.items():
            if not all(v.strip() for v in (value if isinstance(value, list) else [value])):
                raise ValueError(f"Give nonempty text for --{key}.")
        if edits:
            data.setdefault("brief", {}).update(edits)
            save(directory / "audit.json", (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
        data["incomplete"] = bool(open_areas(data)) or any(f.get("status") == "pending" for f in data["findings"])
        data["findings"].sort(key=rank)
        path = directory / ("report.html" if args.html else "report.md")
        report = report_text(data, directory, args.html)
        save(path, report.encode())
        print(path if args.html else report, end="\n" if args.html else "")
        return
    save(directory / "audit.json", (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())
    print(message)


@contextlib.contextmanager
def locked(folder, name):
    """A private folder that git ignores. Concurrent agents wait for each other."""
    if Path(folder).is_symlink():
        raise ValueError("Use a local .prodesign directory.")
    place = private_dir(Path(folder) / name)
    ignore = place / ".gitignore"
    if ignore.is_symlink():
        raise ValueError(f"Use a local ignore file in {name}.")
    with ignore.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        lock.seek(0)
        if b"*" not in lock.read().splitlines():
            lock.write(b"\n*\n")
            lock.flush()
        yield place


def run(args):
    try:
        data = None
        if args.step == "start":
            data = start(args)
            if not data:
                return
            folder = store.create(os.getcwd())
        else:
            folder = store.find(os.getcwd())
            if not folder or not (Path(folder) / "audits").is_dir():
                raise ValueError(f"Run {store.command()} audit start first.")
        with locked(folder, "audits") as audits:
            execute(args, audits, data)
    except (ValueError, OSError, KeyError, TypeError) as err:
        sys.exit(str(err))
