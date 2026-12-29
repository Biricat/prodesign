"""Facts on a page that neither the user nor the project gave.

A tool cannot know whether a claim is true. It can know whether it appeared from
nowhere: not in the user's words, and not anywhere in the project before.
"""
import html
import os
import re

import parts
import store

READABLE = re.compile(r"\.(?:html?|tsx|jsx|ts|js|mjs|vue|svelte|astro|swift|dart|kt|xml|arb|md|mdx|txt|json|ya?ml|csv|toml|strings|xcstrings)$", re.I)
SHOWN = re.compile(r"\.(?:html?|tsx|jsx|ts|js|mjs|vue|svelte|astro|swift|dart|kt|arb|strings|xcstrings)$|(?:^|/)strings\.xml$", re.I)
MONEY = r"(?:[£$€¥₹]\s?\d[\d,]*(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s?(?:USD|EUR|GBP|INR|JPY)\b)"
MANY = r"(?:\d{1,3}(?:,\d{3})+|\d{3,}|[5-9]\d|\d+(?:\.\d+)?\s?(?:k|m|million|thousand)\b|\d{2,}(?=\+))"

# Proof persuades people to trust or hurry. Made up, it deceives them.
PROOF = {
    "customer quote": r"<blockquote\b.*?</blockquote>|[“\"](?:[^\s”\"<>{}=;]+\s+){6,40}[^\s”\"<>{}=;]+[”\"]\s*(?:[-–—,]\s*[A-Z][a-z]+)",
    "rating": r"\b[1-5](?:\.\d)?\s?(?:/\s?5\b|out of 5\b|-?\s?stars?\b)|★{3,}",
    "number of customers": rf"\b{MANY}\+?\]?\s+(?:(?:happy|active|satisfied|local|loyal)\s+)?(?:customers|users|people|teams|"
                           r"companies|businesses|reviews|ratings|downloads|orders|members|clients|students|families|neighbou?rs|"
                           r"repairs|countries|cities|projects)\b",
    "result": r"\b\d{1,3}(?:\.\d+)?%\]?\s+(?:of (?:our |all )?(?:customers|users|people)|(?:are |were )?still|say|said|report|recommend|satisf\w+|faster|more|less|fewer|better|success)"
              r"|\b\d+x (?:faster|more|better)\b",
    "history": r"\b(?:since|established(?: in)?|est\.|founded(?: in)?|over)\s+(?:(?:19|20)\d\d|\d+ years)\b|\b\d+\+? years of (?:experience|trust)",
    "award or trust": r"\b(?:trusted|loved|recommended) by\b|\baward[- ]winning\b|\bas (?:seen|featured) (?:in|on)\b|(?:#|\bno\. ?|\bnumber )1\b(?! of)|"
                      r"\bbest[- ]selling\b|\bmost popular\b|\baccredited\b|\b(?:fully )?certified\b|\bclinically\b|\bscientifically\b",
    "urgency": r"\bonly \d+ (?:left|remaining|spots?|places?|seats?)\b|\b\d+ (?:people|others)(?: are)? (?:viewing|looking|watching)\b|"
               r"\b(?:offer|sale|deal) ends\b|\blimited[- ]time\b|\blast chance\b|\bselling fast\b|\balmost gone\b|\bhurry,? (?:only|while|before|offer|these)\b",
}
# Details of the business. Useful as a sample, harmful when someone takes them as real.
DETAIL = {
    "price": MONEY + r"|\bprice[\"']?\s*:\s*[\"']?\d+(?:\.\d+)?",
    "email address": r"\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b",
    "phone number": r"(?<![\w.,/-])(?:\+\d{1,3}[ .-]?(?:\(\d{1,5}\)|\d{1,5})|\(\d{2,5}\)|0\d{2,4}|\d{3}(?=[.-]\d{3}[.-]\d{4}))"
                    r"(?:[ .-]?\d{2,5}){1,4}(?![\w,/-]|\.\d)",
    "street address": r"\b\d{1,4}[a-z]?\s+(?:[A-Z][\w']+\s){1,3}(?:Street|St|Road|Rd|Lane|Ln|Avenue|Ave|Drive|Dr|Way|Square|"
                      r"Place|Court|Boulevard|Blvd|Terrace)\b",
    "opening hours": r"\b\d{1,2}(?::\d\d)?\s?(?:am|pm)?\s?(?:to|–|-|—|until)\s?\d{1,2}(?::\d\d)?\s?(?:am|pm)\b|"
                     r"\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)\w*\b[^\n\d]{0,40}\d{1,2}(?::\d\d)?\s?(?:to|–|-|—|until)\s?\d{1,2}(?::\d\d)?",
    "promise": r"\bmoney[- ]back\b|\bguaranteed?\b|\bwarranty\b|\bfree (?:returns?|shipping|delivery|cancell?ation)\b|"
               r"\bsame[- ]day\b|\bwithin \d+ (?:minutes|hours|days)\b|\bno (?:hidden )?fees\b",
}
FLAGS = {"street address": 0, "customer quote": 0}


BIG = re.compile(r"(?<![\w.,£$€¥₹])(?:\d{1,3}(?:,\d{3})+\+?|\d+(?:\.\d+)?(?:(?-i:k|K|M)|\s?million)\b\+?|\d{2,}\+)\]?\s+[a-z][a-z-]+(?: [a-z-]+){0,3}", re.I)
STAT = re.compile(r"[\[(]?[\d.,]+\s?(?:k|m|million)?\+?%?[\])]?", re.I)
SPOKEN = re.compile(r"[“\"].{25,400}[”\"]")
PATTERNS = [(group, kind, re.compile(pattern, FLAGS.get(kind, re.I))) for group, kinds in (("proof", PROOF), ("detail", DETAIL))
            for kind, pattern in kinds.items()]


def visible(path, text):
    """What a person could read: page text, and quoted words in code. Not styles, comments or attributes."""
    text = re.sub(r"<!--.*?-->|/\*.*?\*/|(?m:^\s*//.*$)", " ", text, flags=re.S)
    if path.endswith(".swift"):
        text = re.sub(r"#Preview\b.*", " ", text, flags=re.S)
        return "\n".join(m for m in re.findall(r"\"((?:[^\"\\\n]|\\.)*)\"", text))
    if path.endswith((".dart", ".kt", ".arb", ".strings", ".xcstrings")):
        found = re.findall(r"\"((?:[^\"\\\n]|\\.)*)\"|'((?:[^'\\\n]|\\.)*)'", text)
        return "\n".join(" ".join((a or b).replace("\\$", "$").split()) for a, b in found if (a or b).strip())
    code = re.findall(r"<script\b[^>]*>(.*?)</script>", text, re.S)
    page = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S)
    if not path.lower().endswith((".html", ".htm")):
        code.append(page)
    quotes = re.findall(r"<blockquote\b.*?</blockquote>", page, re.S)
    page = re.sub(r"</?(?:b|i|em|strong|span|small|a|sup|sub|mark|time|data)\b[^<>]*>", " ", page)
    lines = [html.unescape(re.sub(r"\s+", " ", t)).strip() for t in re.split(r"<[^<>]*>|\{|\}", page)]
    for block in code:
        lines += [m[0] or m[1] or m[2] for m in re.findall(r"\"((?:[^\"\\\n]|\\.)*)\"|'((?:[^'\\\n]|\\.)*)'|`([^`$]*)`", block)
                  if not re.fullmatch(r"\$\d", m[0] or m[1] or m[2])]
        lines += re.findall(r"\bprice[\"']?\s*:\s*\d+(?:\.\d+)?", block)
        quotes += [m[0] or m[1] or m[2] for m in re.findall(
            r"\b(?:quote|testimonial|review)\w*[\"']?\s*[:=]\s*(?:\"([^\"]{25,})\"|'([^']{25,})'|`([^`]{25,})`)", block)]
    lines += ["<blockquote>" + re.sub(r"<[^<>]*>", " ", q) + "</blockquote>" for q in quotes]
    return "\n".join(" ".join(l.split()) for l in lines if l.strip())


def bare(kind, words):
    if kind in ("price", "phone number"):
        digits = re.sub(r"[^\d.]" if kind == "price" else r"\D", "", words)
        return f"{float(digits):g}" if kind == "price" and re.fullmatch(r"\d+(?:\.\d*)?", digits) else digits
    if "★" in words:
        return f"{words.count('★')}stars"
    if kind == "customer quote":
        words = " ".join(re.sub(r"</?blockquote>", "", words).split()[:6])
    return re.sub(r"[\W_]+", "", words.lower())


def find(path, text):
    """[(group, kind, the words, the line they are in)]"""
    found, lines = [], visible(path, text).split("\n")
    page = path.lower().endswith((".html", ".htm", ".astro"))
    for index, line in enumerate(lines):
        after = lines[index + 1] if index + 1 < len(lines) else ""
        if STAT.fullmatch(line) and re.match(r"[a-z]", after, re.I):
            line = f"{line} {after}"  # a number and its label often sit in separate boxes
        if page:
            found += [("proof", "big number", m.group(), line[:90]) for m in BIG.finditer(line)
                      if not re.search(PROOF["number of customers"], m.group(), re.I)]
            if SPOKEN.fullmatch(line) and re.match(r"(?:[A-Z]{1,3} )?[A-Z][\w.'-]+(?: [A-Z][\w.'-]*)*", after) and len(after.split()) <= 9:
                found.append(("proof", "customer quote", line[:90], line[:90]))
        for group, kind, pattern in PATTERNS:
            for match in pattern.finditer(line[:2000]):
                words = match.group().strip()
                if kind == "customer quote" and re.match(r"(?:<blockquote>)?\W*\[", words):
                    continue
                if kind == "price" and (bare(kind, words) in ("0", "") or re.fullmatch(r"\W*\$\d\W*", line)
                                        or re.fullmatch(r"\$\d", words) and ".replace(" in line):
                    continue  # free, or a $1 from code
                if kind == "phone number" and not 7 <= len(re.sub(r"\D", "", words)) <= 15:
                    continue
                if group == "detail" and (re.search(r"\bexample\b|\bplaceholder\b|\[[^\]]*$", words + line[:match.start()], re.I)
                                          or not re.search(r"[1-9]", words) and re.search(r"0{3}", words)):
                    continue  # plainly a stand-in: 000 000 0000, 123 Example Street, [your price
                if kind == "email address" and re.search(r"@(?:example|email|domain|mail)\.|^(?:you|name|your)", words, re.I):
                    continue
                found.append((group, kind, re.sub(r"</?blockquote>", "", words)[:90], re.sub(r"</?blockquote>", "", line)[:90]))
    return found


class Sources:
    """The user's words, and the project as it was before this session."""

    def __init__(self, root, before, said):
        texts = list(said)
        size = 0
        for folder, folders, names in os.walk(root):
            folders[:] = [f for f in folders if f not in parts.SKIP_DIRS and not f.startswith(".")]
            for name in names:
                path = os.path.relpath(os.path.join(folder, name), root)
                if not READABLE.search(name) or path in before or size > 20_000_000 or name in ("package-lock.json",):
                    continue
                try:
                    if os.path.getsize(os.path.join(root, path)) <= parts.MAX_BYTES:
                        with open(os.path.join(root, path), errors="replace") as f:
                            texts.append(f.read())
                        size += len(texts[-1])
                except OSError:
                    continue
        texts += [old for old in before.values() if old]
        everything = html.unescape("\n".join(texts))
        self.words = re.sub(r"[\W_]+", "", everything.lower())
        self.digits = re.sub(r"[\s().+-]", "", everything)
        self.numbers = {f"{float(n.replace(',', '')):g}" for n in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", everything)
                        if n.replace(",", "").replace(".", "", 1).isdigit()}
        self.money = {float(bare("price", m)) for m in re.findall(MONEY, everything) if bare("price", m)}
        self.numbers |= {f"{a + b:g}" for a in list(self.money)[:200] for b in list(self.money)[:200]}  # a total is not invented

    def know(self, kind, words):
        value = bare(kind, words)
        if kind == "price":
            return value in self.numbers
        if kind == "phone number":
            return value in self.digits
        return value in self.words


def unsourced(root, before, now, said):
    """Claims this session added that nobody gave. `before` and `now` map files to text."""
    added = []
    for path, text in now.items():
        if not SHOWN.search(path) or parts.SKIP_FILES.search(path):
            continue
        old = {(k, bare(k, w)) for _, k, w, _ in find(path, before.get(path) or "")}
        for group, kind, words, line in find(path, text):
            if (kind, bare(kind, words)) not in old:
                added.append({"group": group, "kind": kind, "words": words, "line": line, "path": path})
    if not added:
        return []
    sources, seen, found = Sources(root, before, said), set(), []
    for claim in added:
        key = (claim["kind"], bare(claim["kind"], claim["words"]))
        if key not in seen and not sources.know(claim["kind"], claim["words"]):
            seen.add(key)
            found.append(claim)
    return found


def say(found, limit=5):
    """What to tell the agent, grouped so a page with 30 prices stays short."""
    text = []
    for group, title in (
            ("proof", "Made-up proof. Remove it, or replace it with something true. Rewording it, or putting a made-up number "
                      "in brackets, leaves it made up:"),
            ("detail", "Made-up details. For each, put a placeholder anyone can see, such as [your price], or keep it as a sample. "
                       "Either way, list them in your reply so the user can give the real ones:")):
        kinds = {}
        for claim in found:
            if claim["group"] == group:
                kinds.setdefault(claim["kind"], []).append(claim)
        if kinds:
            text.append(title)
        for kind, claims in kinds.items():
            shown = "; ".join(f"\"{c['words'][:60]}\"" for c in claims[:limit])
            more = f" and {len(claims) - limit} more" if len(claims) > limit else ""
            text.append(f"  {kind} in {claims[0]['path']}: {shown}{more}")
    return "\n".join(text)
