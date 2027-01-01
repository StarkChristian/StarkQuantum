#!/usr/bin/env python3
"""Stark Quantum static site generator.

Reads Markdown with YAML front matter from content/, renders it through the
Jinja2 templates in templates/, and writes a plain static site to public/.

The build is deliberately strict. It refuses to produce a site when an essay
is missing its four-part footer, when a brief has no primary source, or when
forbidden marketing vocabulary appears in body copy. A quiet failure would
let the doctrine erode one file at a time.

    .venv/bin/python build.py            build into public/
    .venv/bin/python build.py --serve    build, then serve public/ on :8000
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

import figures
from enhance import (article_ld, bibtex, build_term_matcher, first_sentence, llms_txt,
                     markdown_copy, protect_math, reading_minutes, restore_math,
                     write_og_image)

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUTPUT = ROOT / "public"

SITE = {
    "name": "Stark Quantum",
    "domain": "www.starkquantum.com",
    "base_url": "https://www.starkquantum.com",
    "tagline": "Quantum, without the press release.",
    "description": (
        "Independent notes on quantum hardware, error correction, software, "
        "and the gap between a demo and a machine."
    ),
    "author": "Christian Stark",
    "email": "info@starkquantum.com",
    "telegram": "",
    "doctrine_version": "1.2",
    # Visitor statistics. Self-hosted Umami; no cookies. Remove both keys to
    # drop the script from every page. The privacy notice describes it.
    "umami_src": "https://umami.christianstark.net/script.js",
    "umami_website_id": "7f739503-4725-4be1-ac3c-37e1fdfe0c6f",
}

# Doctrine section 2. These must not appear in published body copy.
FORBIDDEN = [
    r"\brevolution",
    r"\bchange the world\b",
    r"\bcomputer of the future\b",
    r"\bdefinitive supremacy\b",
    r"#breakthrough",
]

# "Essential essays" is a reading order, not a publication order. These three
# foundation essays build on each other and are listed in that sequence.
START_HERE = [
    "physical-qubit-is-not-a-computer",
    "what-a-logical-qubit-actually-is",
    "how-to-read-a-quantum-claim",
]

ESSAY_CATEGORIES = [
    ("foundations", "Foundations"),
    ("hardware-and-error", "Hardware & error"),
    ("tooling", "Tooling"),
    ("applications-and-limits", "Applications & limits"),
]
CATEGORY_LABELS = dict(ESSAY_CATEGORIES)
DIFFICULTIES = ["Intro", "Intermediate", "Advanced"]

MD = markdown.Markdown(
    extensions=["extra", "sane_lists", "smarty", "toc"],
    extension_configs={"toc": {"toc_depth": "2", "permalink": False}},
    output_format="html5",
)

errors: list[str] = []


def fail(where: str, message: str) -> None:
    errors.append(f"{where}: {message}")


def render_markdown_toc(text: str, where: str = "") -> tuple[str, list[dict]]:
    """Render Markdown to HTML, with formulas as MathML, plus its h2 outline."""
    text, formulas = protect_math(text, where, fail)
    MD.reset()
    rendered = MD.convert(text)
    # A wide table scrolls inside its own box on a phone. The box takes focus so
    # that it also scrolls from the keyboard, and the table stays a real table.
    rendered = rendered.replace(
        "<table>", '<div class="table-scroll" role="group" aria-label="Table" tabindex="0"><table>'
    ).replace("</table>", "</table></div>")
    toc = [{"id": t["id"], "name": t["name"]} for t in MD.toc_tokens]
    return restore_math(rendered, formulas), toc


def render_markdown(text: str, where: str = "") -> str:
    return render_markdown_toc(text, where)[0]


def read_doc(path: Path) -> tuple[dict, str]:
    """Split a Markdown file into its YAML front matter and its body."""
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        fail(path.name, "missing YAML front matter")
        return {}, raw
    parts = raw.split("---", 2)
    if len(parts) < 3:
        fail(path.name, "malformed YAML front matter")
        return {}, raw
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        fail(path.name, f"unreadable YAML front matter: {exc}")
        return {}, parts[2]
    if not isinstance(meta, dict):
        fail(path.name, "front matter must be a mapping")
        meta = {}
    return meta, parts[2].strip()


# Arabic, Arabic Supplement/Extended, and Arabic Presentation Forms blocks.
# Written as codepoints so this file stays pure ASCII: a detector should not
# be the one place in the project that contains the script it rejects.
NON_LATIN_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF),
                    (0xFB50, 0xFDFF), (0xFE70, 0xFEFF))


def check_language(path: Path, body: str) -> None:
    """English only. Flag any Arabic-script character, Persian included."""
    for ch in body:
        code = ord(ch)
        if any(low <= code <= high for low, high in NON_LATIN_RANGES):
            fail(path.name, "non-English (Arabic-script) characters found")
            return


def check_forbidden(path: Path, body: str) -> None:
    lowered = body.lower()
    for pattern in FORBIDDEN:
        if re.search(pattern, lowered):
            fail(path.name, f"forbidden vocabulary matches /{pattern}/")


def as_date(value, path: Path, field: str):
    if value is None:
        return None
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value))
    except ValueError:
        fail(path.name, f"{field} is not an ISO date (YYYY-MM-DD)")
        return None


def word_count(body: str) -> int:
    return len(re.findall(r"[A-Za-z0-9-]+", body))


# ---------------------------------------------------------------------------
# Loaders
# ---------------------------------------------------------------------------

def load_essays() -> list[dict]:
    essays = []
    for path in sorted((CONTENT / "essays").glob("*.md")):
        meta, body = read_doc(path)
        if not meta:
            continue
        check_language(path, body)
        check_forbidden(path, body)
        slug = meta.get("slug") or path.stem

        for field in ("title", "summary", "category", "published"):
            if not meta.get(field):
                fail(path.name, f"missing required field '{field}'")

        category = meta.get("category", "")
        if category and category not in CATEGORY_LABELS:
            fail(path.name, f"unknown category '{category}'")

        difficulty = meta.get("difficulty", "Intermediate")
        if difficulty not in DIFFICULTIES:
            fail(path.name, f"unknown difficulty '{difficulty}'")

        footer = meta.get("footer") or {}
        for key in ("claim", "evidence", "missing_piece", "so_what"):
            if not footer.get(key):
                fail(path.name, f"footer box is missing '{key}'")

        words = word_count(body)
        if not 700 <= words <= 1400:
            fail(path.name, f"{words} words, outside the 700-1400 range")

        body_html, toc = render_markdown_toc(body, path.name)
        essays.append({
            "kind": "essay",
            "slug": slug,
            "url": f"/articles/{slug}/",
            "title": meta.get("title", slug),
            "summary": meta.get("summary", ""),
            "category": category,
            "category_label": CATEGORY_LABELS.get(category, category),
            "difficulty": difficulty,
            "published": as_date(meta.get("published"), path, "published"),
            "reviewed": as_date(meta.get("reviewed"), path, "reviewed"),
            "living": bool(meta.get("living", True)),
            "sources": meta.get("sources") or [],
            "revisions": meta.get("revisions") or [],
            "footer": footer,
            "body_html": body_html,
            "toc": toc,
            "minutes": reading_minutes(words),
            "body_text": body,
        })
    essays.sort(key=lambda e: (e["published"] or dt.date.min), reverse=True)
    return essays


def load_briefs() -> list[dict]:
    briefs = []
    for path in sorted((CONTENT / "news").glob("*.md")):
        meta, body = read_doc(path)
        if not meta:
            continue
        check_language(path, body)
        check_forbidden(path, body)
        slug = meta.get("slug") or path.stem

        for field in ("title", "published", "source_url", "source_name"):
            if not meta.get(field):
                fail(path.name, f"missing required field '{field}'")

        is_example = bool(meta.get("example", False))
        if not is_example and not str(meta.get("source_url", "")).startswith("http"):
            fail(path.name, "source_url must be a real primary-source link")

        briefs.append({
            "kind": "brief",
            "slug": slug,
            "url": f"/news/{slug}/",
            "title": meta.get("title", slug),
            "published": as_date(meta.get("published"), path, "published"),
            "source_url": meta.get("source_url", ""),
            "source_name": meta.get("source_name", ""),
            "source_type": meta.get("source_type", ""),
            "entity": meta.get("entity", ""),
            "numbers": meta.get("numbers") or [],
            "limits": meta.get("limits") or [],
            "example": is_example,
            "corrections": meta.get("corrections") or [],
            "body_html": render_markdown(body, path.name),
            "body_text": body,
        })
    briefs.sort(key=lambda b: (b["published"] or dt.date.min), reverse=True)
    return briefs


def load_glossary() -> list[dict]:
    terms = []
    for path in sorted((CONTENT / "glossary").glob("*.md")):
        meta, body = read_doc(path)
        if not meta:
            continue
        check_language(path, body)
        if not meta.get("term"):
            fail(path.name, "missing required field 'term'")
        slug = meta.get("slug") or path.stem
        terms.append({
            "kind": "glossary",
            "slug": slug,
            "url": f"/glossary/#{slug}",
            "term": meta.get("term", path.stem),
            "aka": meta.get("aka") or [],
            "title": meta.get("term", path.stem),
            "definition": first_sentence(body),
            "body_html": render_markdown(body, path.name),
            "body_text": body,
        })
    terms.sort(key=lambda t: t["term"].lower())
    return terms


FIGURE_MARKER = re.compile(r"<p>\[figure:([a-z0-9-]+)\]</p>")
FIGURES = {
    "surface-code": figures.surface_code_figure,
    "playground": figures.playground_placeholder,
    "bloch": figures.bloch_placeholder,
    "bell": figures.bell_placeholder,
}


def place_figures(html: str, where: str) -> str:
    """Swap a paragraph reading [figure:name] for the figure drawn at build time."""
    def swap(match: re.Match) -> str:
        name = match.group(1)
        if name not in FIGURES:
            fail(where, f"unknown figure '{name}'")
            return ""
        return FIGURES[name]()
    return FIGURE_MARKER.sub(swap, html)


def load_claims() -> dict:
    path = ROOT / "data" / "claims.yml"
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        fail("data/claims.yml", f"cannot read: {exc}")
        return {"claims": [], "checked_on": dt.date.today()}
    allowed = {"checked", "vendor", "derived", "standard"}
    seen = set()
    for i, c in enumerate(data.get("claims", []), 1):
        for field in ("id", "claim", "where", "source", "status", "note"):
            if not c.get(field):
                fail("data/claims.yml", f"claim {i} is missing '{field}'")
        if c.get("id") in seen:
            fail("data/claims.yml", f"claim id '{c['id']}' is used twice")
        seen.add(c.get("id"))
        if c.get("status") not in allowed:
            fail("data/claims.yml", f"claim {i} has unknown status '{c.get('status')}'")
    return data


DEADLINES_URL = "/pqc/deadlines/"
DEADLINES_SUMMARY = ("When eleven countries and the European Union want post-quantum cryptography in place, "
                     "who each date covers, and whether it is a rule or advice.")


def load_deadlines() -> dict:
    """Government dates for the post-quantum transition, from data/deadlines.yml."""
    name = "data/deadlines.yml"
    try:
        data = yaml.safe_load((ROOT / name).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        fail(name, f"cannot read: {exc}")
        return {"entries": [], "years": [], "checked_on": dt.date.today(), "changes": []}
    for e in data["entries"]:
        label = e.get("id", "?")
        for optional in ("short", "note", "force_note"):
            e.setdefault(optional, "")
        for field in ("id", "place", "body", "applies_to", "force", "dates", "sources"):
            if not e.get(field):
                fail(name, f"{label} is missing '{field}'")
        if e.get("force") not in {"required", "target", "standard", "recommended", "proposed"}:
            fail(name, f"{label} has unknown force '{e.get('force')}'")
        for d in e.get("dates", []):
            if d.get("mark") not in {"step", "priority", "all"}:
                fail(name, f"{label} has unknown mark '{d.get('mark')}'")
            if d.get("year") not in data["years"]:
                fail(name, f"{label} has a year outside the table: {d.get('year')}")
    return data


def deadline_claims(deadlines: dict) -> list[dict]:
    """One entry per authority for the claims register, so the dates live once."""
    return [{
        "id": f"deadline-{e['id']}",
        "claim": f"{e['place']}: " + " ".join(f"{d['when']}: {d['text']}" for d in e["dates"]),
        "where": [DEADLINES_URL],
        "source": "; ".join(s["name"] for s in e["sources"]),
        "url": e["sources"][0]["url"],
        "status": "checked",
        "checked_on": e.get("checked_on", deadlines["checked_on"]),
        "note": e.get("claim_note", "Passages with the dates read."),
    } for e in deadlines["entries"]]


EXPERIMENTS_URL = "/experiments/"
EXPERIMENTS_SUMMARY = ("Seventeen experiments that kept encoded information alive with repeated error correction: "
                       "the code, its size, the error it reached, and under which conditions.")
EXPERIMENT_FACTS = ("code", "distance", "physical", "logical", "cycles", "result",
                    "decoding_note", "discards_note", "size_effect")


def load_experiments() -> dict:
    """Error-correction memory experiments, from data/experiments.yml.

    Every fact is a pair of text and place in the paper. Only a fact the paper
    does not state may go without a place.
    """
    name = "data/experiments.yml"
    try:
        data = yaml.safe_load((ROOT / name).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        fail(name, f"cannot read: {exc}")
        return {"entries": [], "checked_on": dt.date.today(), "changes": []}
    seen = set()
    for e in data["entries"]:
        label = e.get("id", "?")
        for field in ("id", "short", "platform", "machine", "group", "title", "read",
                      "released", "kind", "limits"):
            if not e.get(field):
                fail(name, f"{label} is missing '{field}'")
        if label in seen:
            fail(name, f"{label} is used twice")
        seen.add(label)
        if e.get("kind") not in EVIDENCE_KINDS:
            fail(name, f"{label} has unknown kind '{e.get('kind')}'")
        if e.get("kind") == "peer-reviewed" and not e.get("journal"):
            fail(name, f"{label} is peer-reviewed but names no journal")
        if e.get("decoding") not in {"live", "after", "both", "none-needed", "not-stated"}:
            fail(name, f"{label} has unknown decoding '{e.get('decoding')}'")
        if e.get("discards") not in {"none", "start", "some", "not-stated"}:
            fail(name, f"{label} has unknown discards '{e.get('discards')}'")
        for field in EXPERIMENT_FACTS:
            fact = e.get(field)
            if not isinstance(fact, list) or len(fact) != 2 or not fact[0]:
                fail(name, f"{label}: '{field}' must be a text and its place")
            elif not fact[1] and fact[0] != "not stated":
                fail(name, f"{label}: '{field}' has no place in the paper")
        e["url"] = f"https://arxiv.org/abs/{e['read']}"
    if [e["released"] for e in data["entries"]] != sorted(e["released"] for e in data["entries"]):
        fail(name, "entries must be in order of first release")
    return data


def experiment_claims(experiments: dict) -> list[dict]:
    """One entry per experiment for the claims register."""
    return [{
        "id": f"experiment-{e['id']}",
        "claim": f"{e['short']}, {e['machine']}: {e['result'][0]}.",
        "where": [EXPERIMENTS_URL],
        "source": f"{e['title']}, arXiv:{e['read']}" + (f", {e['journal']}" if e["journal"] else ""),
        "url": e["url"],
        "status": "checked",
        "checked_on": experiments["checked_on"],
        "note": f"Taken from the full text, {e['result'][1]}. "
                + ("Peer reviewed." if e["kind"] == "peer-reviewed" else "A preprint."),
    } for e in experiments["entries"]]


# Listed on /tools/, and the first three on the home page.
TOOLS = [
    {"url": "/overhead/", "title": "Overhead calculator",
     "topic": "error-correction",
     "summary": "How many physical qubits one surface-code logical qubit needs, for a given physical error rate and target."},
    {"url": "/threshold/", "title": "The threshold, measured",
     "topic": "error-correction",
     "summary": "Simulated surface codes of distance 3 to 9, and the error rate at which a bigger code stops helping."},
    {"url": "/decoder/", "title": "The decoder's deadline",
     "topic": "error-correction",
     "summary": "Set the clock and the decoder, and see whether the queue of unread checks grows."},
    {"url": "/learn/error-correction-in-one-page/#qec-playground", "title": "Surface-code playground",
     "topic": "error-correction",
     "summary": "Flip qubits, see which checks fire, and run 2,000 random trials at a rate you choose."},
    {"url": "/learn/what-a-qubit-is/#bloch", "title": "Bloch sphere",
     "topic": "foundations",
     "summary": "Turn the state of one qubit and watch the measurement probabilities change."},
    {"url": "/learn/entanglement/#bell", "title": "Bell pair",
     "topic": "foundations",
     "summary": "Measure 2,000 entangled pairs at angles you choose, or run the four-setting test."},
    {"url": "/practice/", "title": "Practice questions",
     "topic": "foundations",
     "summary": "The check questions from every lesson, one at a time."},
]

TOPICS = [
    ("foundations", "Qubits and foundations"),
    ("error-correction", "Error correction"),
    ("reading-claims", "Reading hardware claims"),
    ("applications", "Applications and their limits"),
    ("cryptography", "Cryptography"),
    ("other", "Everything else"),
]

# The subject of each page. Post-quantum lessons are always cryptography. A new
# page that is missing here appears under "Everything else" until it is added.
TOPIC_OF = {
    "what-a-qubit-is": "foundations",
    "why-qubits-go-wrong": "foundations",
    "gates-circuits-and-the-expensive-gate": "foundations",
    "entanglement": "foundations",
    "error-correction-in-one-page": "error-correction",
    "reading-a-hardware-spec-sheet": "reading-claims",
    "what-quantum-computers-are-for": "applications",
    "reading-a-resource-estimate": "reading-claims",
    "physical-qubit-is-not-a-computer": "reading-claims",
    "what-a-logical-qubit-actually-is": "error-correction",
    "how-to-read-a-quantum-claim": "reading-claims",
    "the-decoder-has-to-keep-up": "error-correction",
    "when-a-release-is-actually-news": "reading-claims",
    "why-advantage-demos-keep-disappearing": "applications",
    "a-deadline-in-cryptography-is-not-a-deadline-in-hardware": "cryptography",
    "what-was-broken-at-the-end-of-2026": "cryptography",
    "anthropic-quantum-algorithm-module-lattices": "cryptography",
    "shor-on-cat-qubits-rsa-2048": "cryptography",
    "undisclosed-weaknesses-in-deployed-cryptography": "cryptography",
    "matrix-product-states-simulate-qec-circuits": "error-correction",
}


def connect_pages(essays, briefs, lessons, terms) -> None:
    """Link pages to each other through the glossary terms they share.

    Runs after the first mention of each term has been linked, and reads those
    links. A term used on few pages counts for more than one used on most.
    """
    import math
    items = lessons + essays + briefs
    by_slug = {t["slug"]: t for t in terms}
    for t in terms:
        t["used_in"] = []
    for item in items:
        item["kind_label"] = item["kind"].capitalize()
        slugs = re.findall(r'class="term" href="/glossary/#([^"]+)"', item["body_html"])
        item["terms"] = sorted((by_slug[s] for s in set(slugs)), key=lambda t: t["term"].lower())
        for t in item["terms"]:
            t["used_in"].append(item)
    for item in items:
        scores = {}
        for t in item["terms"]:
            for other in t["used_in"]:
                if other is not item:
                    scores.setdefault(other["url"], [0.0, other])[0] += math.log(len(items) / len(t["used_in"]))
        ranked = sorted(scores.values(), key=lambda s: (-s[0], s[1]["title"]))
        item["related"] = [other for score, other in ranked[:3] if score > 0]


def group_topics(essays, briefs, lessons) -> list[dict]:
    groups = {key: [] for key, _ in TOPICS}
    for item in lessons + essays + briefs:
        key = ("cryptography" if item.get("track") == "pqc"
               else TOPIC_OF.get(item["slug"], "other"))
        groups[key].append({
            "url": item["url"], "title": item["title"], "kind_label": item["kind_label"],
            "level": item.get("level") or item.get("difficulty") or "",
            "summary": item.get("summary") or item.get("source_name", "")})
    for tool in TOOLS:
        groups[tool["topic"]].append({**tool, "kind_label": "Tool", "level": ""})
    groups["error-correction"].append({
        "url": EXPERIMENTS_URL, "title": "Error-correction experiments",
        "kind_label": "Table", "level": "", "summary": EXPERIMENTS_SUMMARY})
    groups["cryptography"].append({
        "url": DEADLINES_URL, "title": "Post-quantum deadlines by country",
        "kind_label": "Table", "level": "", "summary": DEADLINES_SUMMARY})
    return [{"slug": key, "title": title, "items": groups[key]}
            for key, title in TOPICS if groups[key]]


def load_threshold() -> dict:
    path = ROOT / "data" / "threshold.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        fail("data/threshold.json", f"cannot read simulation data: {exc}")
        return {}


def check_internal_links() -> list[str]:
    """Every local link and anchor in the built HTML must point at something."""
    html_files = sorted(OUTPUT.rglob("*.html"))
    ids = {f: set(re.findall(r'\sid="([^"]+)"', f.read_text(encoding="utf-8")))
           for f in html_files}

    def resolve(path: str) -> Path | None:
        target = OUTPUT / path.lstrip("/")
        if path.endswith("/"):
            target = target / "index.html"
        return target if target.is_file() else None

    problems = []
    for f in html_files:
        text = f.read_text(encoding="utf-8")
        where = "/" + str(f.relative_to(OUTPUT))
        for m in re.finditer(r'(?:href|src)="(/[^"?#]*)(?:\?[^"#]*)?(#[^"]*)?"', text):
            path, frag = m.group(1), m.group(2)
            target = resolve(path)
            if target is None:
                problems.append(f"{where}: {path} does not exist")
            elif frag and len(frag) > 1 and target in ids and frag[1:] not in ids[target]:
                problems.append(f"{where}: {path}{frag} has no such anchor")
    return problems


PAGE_WEIGHT_MARK = "<!--PAGE_WEIGHT-->"
BUDGET_KB = 150  # compressed transfer per page, fonts included


def compute_weights() -> dict:
    """Compressed transfer size of each page and the local files it loads.

    HTML, CSS and scripts are measured gzip-compressed; fonts and images as
    they are. Search files are loaded only when someone searches, and are left
    out. Remote scripts are counted, not measured.
    """
    import zlib

    def gz(data: bytes) -> int:
        return len(zlib.compress(data, 9))

    cache: dict[str, int] = {}

    def asset(path: str) -> int:
        if path not in cache:
            f = OUTPUT / path.split("?")[0].lstrip("/")
            data = f.read_bytes() if f.is_file() else b""
            cache[path] = len(data) if f.suffix in (".woff2", ".png", ".jpg") else gz(data)
        return cache[path]

    weights = {}
    for f in sorted(OUTPUT.rglob("*.html")):
        text = f.read_text(encoding="utf-8")
        refs = set(re.findall(r'<link rel="stylesheet" href="(/[^"]+)"', text))
        refs |= set(re.findall(r'<link rel="preload" href="(/[^"]+)"', text))
        refs |= set(re.findall(r'<script src="(/[^"]+)"', text))
        local_scripts = len(re.findall(r'<script src="/', text))
        remote = len(re.findall(r'<script[^>]*\ssrc="https?://', text))
        weights["/" + str(f.relative_to(OUTPUT))] = {
            "bytes": gz(text.encode("utf-8")) + sum(asset(r) for r in refs),
            "html": gz(text.encode("utf-8")),
            "scripts": local_scripts + remote,
            "remote": remote,
        }
    return weights


def kb(n: int) -> str:
    return f"{n / 1024:.0f} KB" if n >= 10240 else f"{n / 1024:.1f} KB"


TRACKS = {
    "learn": ("/learn/", "Learn"),
    "pqc": ("/pqc/", "Post-quantum cryptography"),
}


def load_lessons(track: str = "learn") -> list[dict]:
    """A short ordered path of lessons. Doctrine section 7.

    Two tracks share one format: Learn (quantum computing) and the
    post-quantum cryptography section.
    """
    prefix, track_title = TRACKS[track]
    lessons = []
    for path in sorted((CONTENT / track).glob("[0-9]*.md")):
        meta, body = read_doc(path)
        if not meta:
            continue
        check_language(path, body)
        check_forbidden(path, body)
        slug = meta.get("slug") or path.stem

        for field in ("title", "summary", "order", "published"):
            if not meta.get(field):
                fail(path.name, f"missing required field '{field}'")

        level = meta.get("level", "Intro")
        if level not in DIFFICULTIES:
            fail(path.name, f"unknown level '{level}'")

        check = meta.get("check") or []
        if len(check) < 2 or any(not (c.get("q") and c.get("a")) for c in check):
            fail(path.name, "needs at least two check questions, each with q and a")

        words = word_count(body)
        if not 450 <= words <= 900:
            fail(path.name, f"{words} words, outside the 450-900 range")

        body_html, toc = render_markdown_toc(body, path.name)
        body_html = place_figures(body_html, path.name)
        lessons.append({
            "kind": "lesson",
            "slug": slug,
            "url": f"{prefix}{slug}/",
            "track": track,
            "track_url": prefix,
            "track_title": track_title,
            "order": meta.get("order", 99),
            "title": meta.get("title", slug),
            "summary": meta.get("summary", ""),
            "level": level,
            "published": as_date(meta.get("published"), path, "published"),
            "reviewed": as_date(meta.get("reviewed"), path, "reviewed"),
            "check": [{"q_html": render_markdown(c["q"], path.name),
                       "a_html": render_markdown(c["a"], path.name),
                       "q_text": " ".join(str(c["q"]).split()),
                       "a_text": " ".join(str(c["a"]).split())} for c in check],
            "further": meta.get("further") or [],
            "script": meta.get("script"),
            "revisions": meta.get("revisions") or [],
            "sources": meta.get("sources") or [],
            "body_html": body_html,
            "toc": toc,
            "minutes": reading_minutes(words),
            "body_text": body,
        })
    lessons.sort(key=lambda l: l["order"])
    for number, lesson in enumerate(lessons, 1):
        lesson["number"] = number
        lesson["category_label"] = f"Lesson {number}"
    return lessons


# How a source on the board was published. The label is shown to the reader.
EVIDENCE_KINDS = {"peer-reviewed": "Peer-reviewed paper", "preprint": "Preprint, not peer reviewed",
                  "vendor": "Vendor report"}


def load_reality() -> list[dict]:
    cells = []
    allowed = {"not-yet", "early", "partial", "yes"}
    for path in sorted((CONTENT / "reality").glob("*.md")):
        meta, body = read_doc(path)
        if not meta:
            continue
        check_language(path, body)
        # YAML reads a bare 'yes' or 'no' as a boolean, so normalise before
        # comparing. Without this, the guard below never sees the word 'yes'.
        status = meta.get("status", "not-yet")
        if isinstance(status, bool):
            status = "yes" if status else "no"
        status = str(status)
        if status not in allowed:
            fail(path.name, f"status '{status}' is not one of {sorted(allowed)}")
        if status == "yes":
            fail(path.name, "a cell may not be set to 'yes' without a doctrine review")
        evidence = meta.get("evidence") or []
        for item in evidence:
            for field in ("name", "url", "kind", "shows"):
                if not item.get(field):
                    fail(path.name, f"an evidence entry is missing '{field}'")
            if item.get("kind") not in EVIDENCE_KINDS:
                fail(path.name, f"unknown evidence kind '{item.get('kind')}'")
        if not meta.get("plain"):
            fail(path.name, "missing 'plain', the one-sentence summary")
        cells.append({
            "plain": meta.get("plain", ""),
            "evidence": evidence,
            "order": meta.get("order", 99),
            # A stable anchor for linking to one cell: the file name without
            # its number, e.g. 'error-correction-below-threshold'.
            "anchor": path.stem.split("-", 1)[-1],
            "question": meta.get("question", path.stem),
            "status": status,
            "status_label": meta.get("status_label", "Not yet"),
            "reviewed": as_date(meta.get("reviewed"), path, "reviewed"),
            "would_change_it": meta.get("would_change_it") or [],
            # Dated record of every change to this answer, newest first.
            "changes": sorted(meta.get("changes") or [],
                              key=lambda c: str(c.get("date", "")), reverse=True),
            "body_html": render_markdown(body),
        })
    if len(cells) != 4:
        fail("content/reality", f"the board has {len(cells)} cells; it must have exactly 4")
    cells.sort(key=lambda c: c["order"])
    return cells


def write_data(cells: list[dict], claims: dict, deadlines: dict, experiments: dict) -> None:
    """The registers as files, written from the same records as the pages.

    Dates are those of the records, never of the build, so a rebuild without a
    change gives the same bytes.
    """
    base = SITE["base_url"]
    out = OUTPUT / "data"
    out.mkdir(parents=True, exist_ok=True)

    def text(value) -> str:
        return " ".join(str(value or "").split())

    def absolute(url) -> str:
        return base + url if str(url or "").startswith("/") else str(url or "")

    def save(name: str, page: str, about: str, updated, key: str, rows: list[dict]) -> None:
        doc = {"schema_version": 1, "name": about, "page": base + page,
               "updated": str(updated), "methodology": base + "/methodology/",
               "license": "https://creativecommons.org/licenses/by/4.0/",
               "credit": f"{SITE['name']}, {base + page}, CC BY 4.0", key: rows}
        (out / f"{name}.json").write_text(
            json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def save_csv(name: str, rows: list[dict]) -> None:
        with (out / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            sheet = csv.DictWriter(handle, fieldnames=list(rows[0]))
            sheet.writeheader()
            sheet.writerows(rows)

    board = [{
        "id": c["anchor"], "url": f"{base}/reality/#{c['anchor']}",
        "question": c["question"], "status": c["status"], "status_label": c["status_label"],
        "summary": text(c["plain"]), "reviewed": str(c["reviewed"]),
        "evidence": [{"name": e["name"], "url": e["url"], "kind": e["kind"],
                      "shows": text(e["shows"])} for e in c["evidence"]],
        "editorial_criteria_for_change": [text(w) for w in c["would_change_it"]],
        "history": [{"date": str(h["date"]), "note": text(h["note"])} for h in c["changes"]],
    } for c in cells]
    changed = [h["date"] for c in board for h in c["history"]] + [c["reviewed"] for c in board]
    save("reality", "/reality/", "Stark Quantum Reality Board", max(changed), "questions", board)

    rows = [{
        "id": c["id"], "url": f"{base}/claims/#claim-{c['id']}", "claim": text(c["claim"]),
        "status": c["status"], "checked_on": str(c.get("checked_on") or claims["checked_on"])
        if c["status"] == "checked" else "",
        "source": text(c["source"]), "source_url": absolute(c.get("url")),
        "note": text(c["note"]), "used_on": [base + w for w in c["where"]],
    } for c in claims["claims"]]
    save("claims", "/claims/", "Stark Quantum claims register",
         claims_date(claims), "claims", rows)
    save_csv("claims", [{**r, "used_on": " ".join(r["used_on"])} for r in rows])

    entries = [{
        "id": e["id"], "url": f"{base}{DEADLINES_URL}#{e['id']}", "place": e["place"],
        "authority": text(e["body"]), "applies_to": text(e["applies_to"]),
        "force": e["force"], "force_note": text(e["force_note"]), "note": text(e["note"]),
        "checked_on": str(e.get("checked_on", deadlines["checked_on"])),
        "dates": [{"year": d["year"], "when": str(d["when"]), "mark": d["mark"],
                   "text": text(d["text"])} for d in e["dates"]],
        "sources": [{"name": s["name"], "url": s["url"]} for s in e["sources"]],
    } for e in deadlines["entries"]]
    save("deadlines", DEADLINES_URL, "Post-quantum deadlines by country",
         deadlines["checked_on"], "authorities", entries)
    save_csv("deadlines", [{
        "id": e["id"], "place": e["place"], "authority": e["authority"],
        "applies_to": e["applies_to"], "force": e["force"], "year": d["year"],
        "when": d["when"], "mark": d["mark"], "text": d["text"],
        "checked_on": e["checked_on"], "sources": " ".join(s["url"] for s in e["sources"]),
    } for e in entries for d in e["dates"]])

    runs = [{
        "id": e["id"], "url": f"{base}{EXPERIMENTS_URL}#{e['id']}", "name": e["short"],
        "platform": e["platform"], "machine": e["machine"], "group": e["group"],
        "paper": text(e["title"]), "paper_url": e["url"], "version_read": e["read"],
        "journal": e["journal"], "first_released": str(e["released"]), "kind": e["kind"],
        "decoding": e["decoding"], "discards": e["discards"],
        **{f: {"text": text(e[f][0]), "place": text(e[f][1])} for f in EXPERIMENT_FACTS},
        "limits": text(e["limits"]), "checked_on": str(experiments["checked_on"]),
    } for e in experiments["entries"]]
    save("experiments", EXPERIMENTS_URL, "Error-correction experiments",
         experiments["checked_on"], "experiments", runs)
    save_csv("experiments", [
        {k: v for key, value in r.items() for k, v in (
            ((key, value["text"]), (f"{key}_place", value["place"]))
            if isinstance(value, dict) else ((key, value),))}
        for r in runs])


def claims_date(claims: dict):
    """The newest date on which a claim in the register was checked."""
    return max([claims["checked_on"]] + [c["checked_on"] for c in claims["claims"]
                                         if c.get("checked_on")])


def load_page_changes() -> list[dict]:
    """Dated changes to pages that have no record of their own."""
    name = "data/page_changes.yml"
    try:
        changes = yaml.safe_load((ROOT / name).read_text(encoding="utf-8")) or []
    except (OSError, yaml.YAMLError) as exc:
        fail(name, f"cannot read: {exc}")
        return []
    for c in changes:
        for field in ("date", "title", "url", "note"):
            if not c.get(field):
                fail(name, f"an entry is missing '{field}'")
    return changes


def collect_corrections(essays, briefs, lessons, cells, deadlines, experiments, page_changes) -> list[dict]:
    """Every dated change after publication, newest first.

    Entries whose note only records first publication are left out. Each source
    keeps its own record in its front matter; this page only gathers them.
    """
    def entry(date, kind, title, url, note, editorial=False, summary=None):
        return {"date": as_date(date, Path(url), "date") if not isinstance(date, dt.date) else date,
                "kind": kind, "title": title, "url": url, "note": " ".join(str(note).split()),
                # An entry marked 'editorial: true' in front matter changed only
                # wording or typography. It stays on /corrections/, but the
                # home page's list of updates leaves it out.
                "editorial": bool(editorial),
                # One line for the home page: an optional 'summary' in front
                # matter, else the first sentence of the note.
                "summary": " ".join(str(summary).split()) if summary else first_sentence(note)}

    out = []
    for kind, items in (("Essay", essays), ("Lesson", lessons)):
        for it in items:
            for r in it["revisions"]:
                if str(r.get("note", "")).strip().rstrip(".").lower() == "published":
                    continue
                out.append(entry(r["date"], kind, it["title"], it["url"], r["note"],
                                 r.get("editorial"), r.get("summary")))
    for b in briefs:
        for c in b["corrections"]:
            out.append(entry(c["date"], "Brief correction", b["title"], b["url"], c["note"],
                             c.get("editorial"), c.get("summary")))
    for c in deadlines.get("changes") or []:
        out.append(entry(c["date"], "Table", "Post-quantum deadlines by country",
                         DEADLINES_URL, c["note"], c.get("editorial"), c.get("summary")))
    for c in experiments.get("changes") or []:
        out.append(entry(c["date"], "Table", "Error-correction experiments",
                         EXPERIMENTS_URL, c["note"], c.get("editorial"), c.get("summary")))
    for c in page_changes:
        out.append(entry(c["date"], "Page", c["title"], c["url"], c["note"],
                         c.get("editorial"), c.get("summary")))
    for cell in cells:
        for c in cell["changes"]:
            out.append(entry(c["date"], "Reality Board", cell["question"],
                             f"/reality/#{cell['anchor']}", c["note"], c.get("editorial"),
                             c.get("summary")))
    out.sort(key=lambda e: (e["date"], e["title"]), reverse=True)
    return out


def first_sentence(text: str, limit: int = 220) -> str:
    """The first sentence of a change note, for a one-line summary.

    A full stop counts as the end of a sentence only when a space and a capital
    letter follow, so 'arXiv:2610.24077' or 'e.g. this' do not cut it short.
    """
    text = " ".join(str(text).split())
    match = re.search(r"(?<=[.!?])\s+(?=[A-Z])", text)
    sentence = text[:match.start()] if match else text
    if len(sentence) > limit:
        sentence = sentence[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return sentence


def load_pqc_index() -> dict:
    """The landing page of the post-quantum cryptography section."""
    path = CONTENT / "pqc" / "index.md"
    meta, body = read_doc(path)
    check_language(path, body)
    check_forbidden(path, body)
    for field in ("title", "summary", "updated", "status", "resources"):
        if not meta.get(field):
            fail(path.name, f"missing required field '{field}'")
    return {
        "title": meta["title"],
        "summary": meta["summary"],
        "updated": as_date(meta.get("updated"), path, "updated"),
        "status": meta["status"],
        "resources": meta["resources"],
        "body_html": render_markdown(body, path.name),
        "body_text": body,
    }


def load_page(name: str) -> dict:
    path = CONTENT / "pages" / f"{name}.md"
    meta, body = read_doc(path)
    check_language(path, body)
    # No check_forbidden here on purpose. The forbidden-vocabulary list is a
    # voice rule for drafts (doctrine section 2) and applies to essays and
    # briefs. Legal pages must be free to use the wording the law requires.
    return {
        "title": meta.get("title", name.title()),
        "summary": meta.get("summary", ""),
        "updated": as_date(meta.get("updated"), path, "updated"),
        "body_html": render_markdown(body),
        "body_text": body,
    }


def load_sources() -> dict:
    path = CONTENT / "sources.yml"
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


# ---------------------------------------------------------------------------
# Writing
# ---------------------------------------------------------------------------

def write(env: Environment, out_path: str, template: str, **ctx) -> None:
    clean = out_path.strip("/")
    if clean.endswith(".html"):
        target = OUTPUT / clean
    elif clean == "":
        target = OUTPUT / "index.html"
    else:
        target = OUTPUT / clean / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    ctx.setdefault("og_image", "/og/default.png")
    html = env.get_template(template).render(site=SITE, current=out_path, **ctx)
    target.write_text(html, encoding="utf-8")


def write_og_images(essays, briefs, lessons) -> None:
    """One link-preview card per essay and brief, plus a default for the rest."""
    write_og_image(OUTPUT / "og" / "default.png", SITE["description"],
                   SITE["name"])
    for item in essays:
        item["og_image"] = f"/og/essay-{item['slug']}.png"
        write_og_image(OUTPUT / item["og_image"].lstrip("/"), item["title"],
                       f"Essay / {item['category_label']}")
    for item in briefs:
        item["og_image"] = f"/og/brief-{item['slug']}.png"
        write_og_image(OUTPUT / item["og_image"].lstrip("/"), item["title"],
                       "Brief")
    for item in lessons:
        item["og_image"] = f"/og/lesson-{item['slug']}.png"
        write_og_image(OUTPUT / item["og_image"].lstrip("/"), item["title"],
                       f"Learn / Lesson {item['number']}")


def build_pagefind() -> None:
    """Index public/ for in-browser search. The site still works without it:
    site.js falls back to search-index.json when /pagefind/ is missing."""
    try:
        subprocess.run([sys.executable, "-m", "pagefind", "--site", str(OUTPUT)],
                       check=True, capture_output=True, text=True)
    except (OSError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", "") or exc
        print(f"warning: pagefind index not built ({detail})", file=sys.stderr)


def build_search_index(essays, briefs, terms, lessons=()) -> list[dict]:
    index = []
    for item in lessons:
        index.append({
            "title": item["title"],
            "url": item["url"],
            "type": "Lesson",
            "meta": item["level"],
            "text": item["summary"],
        })
    for item in essays:
        index.append({
            "title": item["title"],
            "url": item["url"],
            "type": "Essay",
            "meta": f"{item['category_label']} / {item['difficulty']}",
            "text": item["summary"],
        })
    for item in briefs:
        index.append({
            "title": item["title"],
            "url": item["url"],
            "type": "Brief",
            "meta": item["source_name"],
            "text": item["body_text"][:280],
        })
    for item in terms:
        index.append({
            "title": item["term"],
            "url": item["url"],
            "type": "Glossary",
            # The type label already says Glossary; repeating it in the meta
            # line renders as "Glossary / Glossary" in the search panel.
            "meta": "",
            "text": item["body_text"][:280],
        })
    return index


def escape(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def build_feed(essays, briefs, lessons=()) -> str:
    entries = sorted(list(essays) + list(briefs) + list(lessons),
                     key=lambda e: (e["published"] or dt.date.min),
                     reverse=True)[:40]
    items = []
    for entry in entries:
        link = SITE["base_url"] + entry["url"]
        summary = entry.get("summary") or entry["body_text"][:280]
        pub = entry["published"] or dt.date.today()
        stamp = pub.strftime("%a, %d %b %Y") + " 00:00:00 +0000"
        items.append(
            "    <item>\n"
            f"      <title>{escape(entry['title'])}</title>\n"
            f"      <link>{link}</link>\n"
            f'      <guid isPermaLink="true">{link}</guid>\n'
            f"      <pubDate>{stamp}</pubDate>\n"
            f"      <description>{escape(summary)}</description>\n"
            "    </item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n  <channel>\n'
        f"    <title>{SITE['name']}</title>\n"
        f"    <link>{SITE['base_url']}/</link>\n"
        f"    <description>{escape(SITE['description'])}</description>\n"
        "    <language>en</language>\n"
        + "\n".join(items)
        + "\n  </channel>\n</rss>\n"
    )


def build_json_feed(essays, briefs, lessons) -> str:
    """JSON Feed 1.1, with the same entries as the RSS feed."""
    entries = sorted(list(essays) + list(briefs) + list(lessons),
                     key=lambda e: (e["published"] or dt.date.min), reverse=True)[:40]
    items = []
    for e in entries:
        url = SITE["base_url"] + e["url"]
        pub = (e["published"] or dt.date.today()).isoformat() + "T00:00:00Z"
        item = {"id": url, "url": url, "title": e["title"],
                "summary": e.get("summary") or e["body_text"][:280],
                "content_text": e["body_text"], "date_published": pub,
                "tags": [e["kind"]]}
        if e.get("reviewed"):
            item["date_modified"] = e["reviewed"].isoformat() + "T00:00:00Z"
        items.append(item)
    return json.dumps({
        "version": "https://jsonfeed.org/version/1.1",
        "title": SITE["name"], "home_page_url": SITE["base_url"] + "/",
        "feed_url": SITE["base_url"] + "/feed.json",
        "description": SITE["description"], "language": "en",
        "authors": [{"name": SITE["author"]}], "items": items}, indent=1) + "\n"


def asset_url(name: str) -> str:
    """Return /static/<name> with a content hash appended.

    The edge caches /static/ for an hour. Without a hash in the URL an edited
    stylesheet stays invisible to readers until that expires, which makes a
    rebuild a half-truth. A content hash makes a changed file a new URL.
    """
    digest = hashlib.md5((STATIC / name).read_bytes()).hexdigest()[:10]
    return f"/static/{name}?v={digest}"


def long_date(value) -> str:
    if not value:
        return ""
    return f"{value.day} {value.strftime('%B %Y')}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the Stark Quantum site.")
    parser.add_argument("--serve", action="store_true",
                        help="serve public/ after building")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    essays = load_essays()
    briefs = load_briefs()
    terms = load_glossary()
    learn_lessons = load_lessons("learn")
    pqc_lessons = load_lessons("pqc")
    pqc_page = load_pqc_index()
    lessons = learn_lessons + pqc_lessons
    threshold = load_threshold()
    claims = load_claims()
    deadlines = load_deadlines()
    claims["claims"] += deadline_claims(deadlines)
    experiments = load_experiments()
    claims["claims"] += experiment_claims(experiments)
    cells = load_reality()
    sources = load_sources()
    page_changes = load_page_changes()
    about = load_page("about")
    privacy = load_page("privacy")
    impressum = load_page("impressum")
    disclaimer = load_page("disclaimer")
    methodology = load_page("methodology")

    if errors:
        print("Build refused. Fix these first:\n", file=sys.stderr)
        for line in errors:
            print(f"  - {line}", file=sys.stderr)
        return 1

    # Clear the contents of public/ but never the directory itself. The
    # production container bind-mounts this directory, and replacing it would
    # leave that mount pointing at a deleted inode: the site would keep
    # serving stale files until someone recreated the container.
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for child in OUTPUT.iterdir():
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()
    shutil.copytree(STATIC, OUTPUT / "static")
    # Cloudflare Pages reads _headers (and _redirects) from the output root.
    pages_config = ROOT / "pages-config"
    if pages_config.is_dir():
        for extra in pages_config.iterdir():
            shutil.copy2(extra, OUTPUT / extra.name)

    env = Environment(
        loader=FileSystemLoader(TEMPLATES),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["longdate"] = long_date
    env.filters["longdate_iso"] = lambda v: long_date(dt.date.fromisoformat(str(v)))
    env.globals["asset"] = asset_url

    by_slug = {e["slug"]: e for e in essays}
    start_here = [by_slug[slug] for slug in START_HERE if slug in by_slug]

    # First mention of each glossary term in an essay or brief links to its
    # definition. Glossary entries and legal pages are left alone.
    link_terms = build_term_matcher(terms)
    for item in essays + briefs + lessons:
        item["body_html"] = link_terms(item["body_html"])

    connect_pages(essays, briefs, lessons, terms)
    topics = group_topics(essays, briefs, lessons)

    write_og_images(essays, briefs, lessons)

    corrections = collect_corrections(essays, briefs, lessons, cells, deadlines, experiments, page_changes)
    updates = [u for u in corrections if not u["editorial"]][:3]
    latest = sorted(essays + briefs, key=lambda i: i["published"], reverse=True)[:7]
    write(env, "/", "home.html", latest=latest, cells=cells, start_here=start_here,
          lessons=learn_lessons, pqc_lessons=pqc_lessons, pqc_page=pqc_page,
          updates=updates, tools=TOOLS, hero_patch=figures.hero_patch())
    write(env, "/tools/", "tools.html", tools=TOOLS)
    write(env, "/topics/", "topics.html", topics=topics)
    write(env, "/practice/", "practice.html", lessons=lessons,
          total=sum(len(l["check"]) for l in lessons))
    write(env, "/about/", "page.html", page=about)
    write(env, "/privacy/", "page.html", page=privacy)
    write(env, "/impressum/", "page.html", page=impressum)
    write(env, "/disclaimer/", "page.html", page=disclaimer)
    write(env, "/articles/", "essay_index.html", essays=essays,
          categories=ESSAY_CATEGORIES)
    # essays is newest first, so the older neighbour is the next index.
    for i, essay in enumerate(essays):
        write(env, essay["url"], "essay.html", essay=essay,
              og_image=essay["og_image"], ld=article_ld(SITE, essay),
              cite=bibtex(SITE, essay),
              newer=essays[i - 1] if i > 0 else None,
              older=essays[i + 1] if i + 1 < len(essays) else None)
    write(env, "/news/", "brief_index.html", briefs=briefs)
    for brief in briefs:
        write(env, brief["url"], "brief.html", brief=brief,
              og_image=brief["og_image"], ld=article_ld(SITE, brief))
    history = sorted(
        ({"date": str(c["date"]), "question": cell["question"], "note": c["note"]}
         for cell in cells for c in cell["changes"]),
        key=lambda h: h["date"], reverse=True)
    write(env, "/reality/", "reality.html", cells=cells, history=history,
          evidence_kinds=EVIDENCE_KINDS)
    write(env, "/methodology/", "page.html", page=methodology)
    write(env, "/corrections/", "corrections.html", entries=corrections)
    write(env, "/glossary/", "glossary.html", terms=terms)
    write(env, "/sources/", "sources.html", sources=sources)
    tview = figures.threshold_view(threshold)
    write(env, "/overhead/", "overhead.html", t=tview)
    write(env, "/threshold/", "threshold.html", t=tview, data=threshold)
    write(env, "/decoder/", "decoder.html")
    write(env, "/claims/", "claims.html", claims=claims["claims"],
          checked_on=claims["checked_on"])
    write_data(cells, claims, deadlines, experiments)
    write(env, EXPERIMENTS_URL, "experiments.html", summary=EXPERIMENTS_SUMMARY, **experiments)
    write(env, "/data/", "data.html", counts={
        "questions": len(cells), "claims": len(claims["claims"]),
        "authorities": len(deadlines["entries"]), "experiments": len(experiments["entries"])})
    write(env, "/learn/", "learn_index.html", lessons=learn_lessons)
    write(env, "/pqc/", "pqc_index.html", page=pqc_page, lessons=pqc_lessons,
          deadlines_summary=DEADLINES_SUMMARY)
    write(env, DEADLINES_URL, "deadlines.html", summary=DEADLINES_SUMMARY, **deadlines)
    for track_lessons in (learn_lessons, pqc_lessons):
        for i, lesson in enumerate(track_lessons):
            write(env, lesson["url"], "lesson.html", lesson=lesson, track=track_lessons,
                  og_image=lesson["og_image"], ld=article_ld(SITE, lesson),
                  cite=bibtex(SITE, lesson),
                  previous=track_lessons[i - 1] if i > 0 else None,
                  following=track_lessons[i + 1] if i + 1 < len(track_lessons) else None)
    write(env, "/404.html", "page.html", page={
        "title": "Not here",
        "summary": "",
        "updated": None,
        "body_html": ('<p>That page does not exist. Try the '
                      '<a href="/articles/">essays</a> or the '
                      '<a href="/news/">briefs</a>.</p>'),
    })

    (OUTPUT / "search-index.json").write_text(
        json.dumps(build_search_index(essays, briefs, terms, lessons)), encoding="utf-8")
    (OUTPUT / "feed.xml").write_text(build_feed(essays, briefs, lessons), encoding="utf-8")
    (OUTPUT / "feed.json").write_text(build_json_feed(essays, briefs, lessons), encoding="utf-8")
    well_known = OUTPUT / ".well-known"
    well_known.mkdir(exist_ok=True)
    expires = (dt.date.today() + dt.timedelta(days=300)).isoformat()
    (well_known / "security.txt").write_text(
        f"Contact: mailto:{SITE['email']}\n"
        f"Expires: {expires}T00:00:00Z\n"
        "Preferred-Languages: en\n"
        f"Canonical: {SITE['base_url']}/.well-known/security.txt\n", encoding="utf-8")
    (OUTPUT / "manifest.webmanifest").write_text(json.dumps({
        "name": SITE["name"], "short_name": "Stark Quantum",
        "description": SITE["description"], "start_url": "/", "display": "browser",
        "background_color": "#ffffff", "theme_color": "#0c3b36",
        "icons": [{"src": "/static/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/static/icon-512.png", "sizes": "512x512", "type": "image/png"}]},
        indent=1) + "\n", encoding="utf-8")
    (OUTPUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE['base_url']}/sitemap.xml\n",
        encoding="utf-8")

    # Every URL carries a lastmod taken from the page's own date: an essay's
    # reviewed or published date, a brief's publication date, a legal page's
    # updated date. Index pages take the newest date of what they list. The
    # glossary and sources pages carry no date of their own, so they use the
    # last git commit date of the files they are built from (file mtime outside git). No changefreq and
    # no priority: both are ignored and neither is a fact about the page.
    def newest(dates):
        real = [d for d in dates if d]
        return max(real) if real else dt.date.today()

    def content_hash(paths):
        digest = hashlib.sha256()
        for path in sorted(paths):
            digest.update(path.name.encode())
            digest.update(path.read_bytes())
        return digest.hexdigest()[:16]

    lastmod_file = ROOT / "lastmod.yml"
    lastmod_map = (yaml.safe_load(lastmod_file.read_text(encoding="utf-8"))
                   if lastmod_file.exists() else None) or {}

    def file_date(paths, key):
        existing = [p for p in paths if p.exists()]
        # A committed date wins while the source files are unchanged since it
        # was recorded (see lastmod.yml). A fresh checkout (CI, Cloudflare
        # Pages) gives every file the checkout time as its mtime, so mtime is
        # no use here.
        entry = lastmod_map.get(key)
        if entry and existing and entry.get("hash") == content_hash(existing):
            return dt.date.fromisoformat(str(entry["date"]))
        # Files changed since the map was written: use the last git commit
        # that touched them. In a shallow clone this is the newest commit.
        if existing:
            try:
                out = subprocess.run(
                    ["git", "log", "-1", "--format=%cs", "--", *map(str, existing)],
                    cwd=ROOT, capture_output=True, text=True, check=True,
                ).stdout.strip()
                if out:
                    return dt.date.fromisoformat(out)
            except (OSError, subprocess.CalledProcessError, ValueError):
                pass
        stamps = [p.stat().st_mtime for p in existing]
        if not stamps:
            return dt.date.today()
        return dt.date.fromtimestamp(max(stamps))

    essay_dates = [e["reviewed"] or e["published"] for e in essays]
    brief_dates = [b["published"] for b in briefs]
    cell_dates = [c["reviewed"] for c in cells]
    glossary_date = file_date(sorted((CONTENT / "glossary").glob("*.md")), "glossary")
    sources_date = file_date([CONTENT / "sources.yml"], "sources")

    pages = [
        ("/about/", about["updated"]),
        ("/methodology/", methodology["updated"]),
        ("/corrections/", newest([e["date"] for e in corrections])),
        ("/articles/", newest(essay_dates)),
        ("/news/", newest(brief_dates)),
        ("/reality/", newest(cell_dates + [as_date(h["date"], ROOT, "date") for c in cells for h in c["changes"]])),
        ("/glossary/", glossary_date),
        ("/sources/", sources_date),
        ("/overhead/", dt.date(2026, 10, 22)),
        ("/threshold/", dt.date.fromisoformat(threshold["generated"])),
        ("/claims/", claims_date(claims)),
        ("/data/", dt.date(2027, 1, 1)),
        ("/decoder/", dt.date(2026, 10, 22)),
        ("/colophon/", dt.date(2027, 1, 1)),
        ("/learn/", newest([l["reviewed"] or l["published"] for l in learn_lessons])),
        ("/pqc/", newest([l["reviewed"] or l["published"] for l in pqc_lessons] + [pqc_page["updated"]])),
        (DEADLINES_URL, newest([deadlines["checked_on"]])),
        (EXPERIMENTS_URL, newest([experiments["checked_on"]])),
        ("/tools/", dt.date(2026, 12, 31)),
        ("/practice/", newest([l["reviewed"] or l["published"] for l in lessons])),
        ("/topics/", newest(essay_dates + brief_dates + [l["reviewed"] or l["published"] for l in lessons])),
        ("/privacy/", privacy["updated"]),
        ("/impressum/", impressum["updated"]),
        ("/disclaimer/", disclaimer["updated"]),
    ]
    pages += [(e["url"], e["reviewed"] or e["published"]) for e in essays]
    pages += [(b["url"], b["published"]) for b in briefs]
    pages += [(l["url"], l["reviewed"] or l["published"]) for l in lessons]
    pages.insert(0, ("/", newest([d for _, d in pages])))

    sitemap = "\n".join(
        f"  <url><loc>{SITE['base_url']}{url}</loc>"
        f"<lastmod>{date.isoformat()}</lastmod></url>"
        for url, date in pages
    )
    (OUTPUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{sitemap}\n</urlset>\n", encoding="utf-8")
    urls = [url for url, _ in pages]

    for item in essays + briefs + lessons:
        (OUTPUT / item["url"].strip("/") / "index.md").write_text(
            markdown_copy(SITE, item), encoding="utf-8")
    (OUTPUT / "llms.txt").write_text(llms_txt(SITE, essays, briefs, lessons), encoding="utf-8")

    shutil.copy2(ROOT / "data" / "threshold.json", OUTPUT / "threshold.json")

    weights = compute_weights()
    samples = [("Home", "/index.html"), ("An essay", essays[0]["url"] + "index.html"),
               ("A lesson", lessons[0]["url"] + "index.html"),
               ("The threshold chart", "/threshold/index.html"),
               ("The overhead calculator", "/overhead/index.html")]
    sample_rows = [{"name": n, "path": p.replace("index.html", ""), **weights[p]}
                   for n, p in samples if p in weights]
    write(env, "/colophon/", "colophon.html", rows=sample_rows, kb=kb,
          budget=BUDGET_KB, pages=len(weights))
    weights = compute_weights()
    over = [f"{u}: {kb(w['bytes'])}" for u, w in weights.items() if w["bytes"] > BUDGET_KB * 1024]
    if over:
        print("Build refused. Pages over the transfer budget:\n", file=sys.stderr)
        for line in over:
            print(f"  - {line}", file=sys.stderr)
        return 1
    for f in OUTPUT.rglob("*.html"):
        text = f.read_text(encoding="utf-8")
        if PAGE_WEIGHT_MARK in text:
            w = weights["/" + str(f.relative_to(OUTPUT))]
            f.write_text(text.replace(
                PAGE_WEIGHT_MARK,
                f"This page: {kb(w['bytes'])} transferred, compressed."), encoding="utf-8")

    problems = check_internal_links()
    if problems:
        print("Build refused. Broken internal links:\n", file=sys.stderr)
        for line in problems:
            print(f"  - {line}", file=sys.stderr)
        return 1

    build_pagefind()

    print(f"Built {len(urls)} pages:{len(essays)} essays, {len(briefs)} briefs, "
          f"{len(terms)} glossary terms, {len(cells)} board cells.")

    if args.serve:
        import functools
        import http.server
        import socketserver
        handler = functools.partial(http.server.SimpleHTTPRequestHandler,
                                    directory=str(OUTPUT))
        with socketserver.TCPServer(("0.0.0.0", args.port), handler) as httpd:
            print(f"Serving public/ on http://0.0.0.0:{args.port} — Ctrl-C to stop.")
            httpd.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
