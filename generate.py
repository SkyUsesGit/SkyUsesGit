#!/usr/bin/env python3
"""Builds the profile README: every card is an animated SVG made of contribution-style squares.

Run locally:   python generate.py            (demo numbers if no token)
In Actions:    GH_TOKEN and GH_USER are set by .github/workflows/update.yml (real numbers, daily)
"""
import datetime as dt
import hashlib
import json
import math
import os
import random
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets"
W = 880
PERIOD = 10  # seconds: build, hold, clear, repeat

THEMES = {
    "dark": dict(
        bg="#0d1117", border="#30363d", text="#e6edf3", dim="#7d8590", faint="#30363d",
        red="#ff3344", red_hi="#ff6b78", purple="#a371f7", blue="#4c8dff",
        heat=["#161b22", "#2d1650", "#5a1f8a", "#c01a4c", "#ff3344"],
        face=["#1e0b3a", "#3b1366", "#6a1b8a", "#a01a5e", "#d41f43", "#ff3344", "#ff8a95"],
        langs=["#ff3344", "#a371f7", "#4c8dff", "#c01a2c", "#6e40c9", "#484f58"],
        cool=["#120a2e", "#1f1452", "#2e2380", "#3b3fb0", "#4c6be0", "#6e9bff", "#b3ccff"],
    ),
    "light": dict(
        bg="#ffffff", border="#d0d7de", text="#1f2328", dim="#59636e", faint="#d0d7de",
        red="#cf222e", red_hi="#a40e26", purple="#8250df", blue="#0969da",
        heat=["#ebedf0", "#e2d4fb", "#b392f0", "#e5383f", "#b3121b"],
        face=["#3b1366", "#6a1b8a", "#8a1a6a", "#c0183a", "#e5383f", "#ff8a92", "#ffd6e0"],
        langs=["#cf222e", "#8250df", "#0969da", "#ff8a92", "#b392f0", "#8c959f"],
        cool=["#1f1452", "#2e2380", "#3b3fb0", "#4c6be0", "#6e9bff", "#a8c3ff", "#dbe6ff"],
    ),
}

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}

ICONS = {
    "instagram": ["#######", "#....##", "#.###.#", "#.#.#.#", "#.###.#", "#.....#", "#######"],
    "github": ["#.....#", "##...##", "#######", "##.#.##", "#######", ".#####.", "..#.#.."],
    "linkedin": ["#######", "#.#####", "#######", "#.#..##", "#.#.#.#", "#.#.#.#", "#######"],
    "email": ["#######", "##...##", "#.#.#.#", "#..#..#", "#.....#", "#######", "......."],
    "link": ["..###..", ".#...#.", ".#...#.", "..###..", ".#...#.", ".#...#.", "..###.."],
}


# ---------------------------------------------------------------- svg helpers
def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Svg:
    """Collects shapes; every shape gets a delay class so it builds, holds and clears in a wave."""

    def __init__(self, w, h, t):
        self.w, self.h, self.t = w, h, t
        self.parts = []
        self.delays = set()

    def _d(self, delay):
        k = max(0, min(int(round(delay * 20)), 120))  # 0.05 s steps
        self.delays.add(k)
        return f"d{k}"

    def sq(self, x, y, s, fill, delay, rx=None, h=None):
        rx = s * 0.18 if rx is None else rx
        self.parts.append(
            f'<rect class="p {self._d(delay)}" x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" '
            f'height="{(h if h is not None else s):.1f}" rx="{rx:.1f}" fill="{fill}"/>'
        )

    def text(self, x, y, spans, size=13, delay=0.0, anchor="start", weight=400):
        if isinstance(spans, str):
            spans = [(spans, self.t["text"], weight)]
        inner = "".join(
            f'<tspan fill="{c}"{f' font-weight="{w}"' if w != weight else ""}>{esc(s)}</tspan>'
            for s, c, w in ((sp + (weight,))[:3] if len(sp) == 2 else sp for sp in spans)
        )
        self.parts.append(
            f'<text class="t {self._d(delay)}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" xml:space="preserve">{inner}</text>'
        )

    def raw(self, s):
        self.parts.append(s)

    def header(self, x, y, title, cmd="", extra=None, delay=0.0):
        t = self.t
        self.sq(x, y - 10, 10, t["red"], delay, rx=1.5)
        spans = [(title, t["text"], 700), ("  " + cmd, t["dim"], 400)]
        if extra:
            spans.append(("  " + extra, t["blue"], 700))
        self.text(x + 18, y, spans, size=13, delay=delay)

    def render(self, frame=True):
        t = self.t
        css = "".join(f".d{k}{{animation-delay:{k / 20:.2f}s}}" for k in sorted(self.delays))
        style = (
            "text{font-family:'JetBrains Mono','SFMono-Regular',ui-monospace,Menlo,Consolas,'Liberation Mono',monospace}"
            f".p{{animation:build {PERIOD}s cubic-bezier(.2,.7,.2,1) infinite both;transform-box:fill-box;transform-origin:center}}"
            f".t{{animation:show {PERIOD}s ease-out infinite both}}"
            "@keyframes build{0%{opacity:0;transform:scale(.2)}6%{opacity:1;transform:scale(1)}80%{opacity:1;transform:scale(1)}88%,100%{opacity:0;transform:scale(.2)}}"
            "@keyframes show{0%{opacity:0}6%{opacity:1}82%{opacity:1}90%,100%{opacity:0}}"
            "@media (prefers-reduced-motion:reduce){.p,.t{animation:none}}" + css
        )
        bg = (
            f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="8" fill="{t["bg"]}" stroke="{t["border"]}"/>'
            if frame else ""
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
            f"<style>{style}</style>{bg}{''.join(self.parts)}</svg>"
        )


def mix(a, b, f):
    """Blend two #rrggbb colours, f=0 gives a, f=1 gives b."""
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * f):02x}" for x, y in zip(a, b))


def wrap(s, n):
    lines, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + (1 if cur else 0) > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur:
        lines.append(cur)
    return lines


def fmt(n):
    return f"{n:,}"


# ---------------------------------------------------------------- data
QUERY = """
query($login:String!){
 user(login:$login){
  name login
  followers{totalCount}
  pullRequests{totalCount}
  issues{totalCount}
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, orderBy:{field:UPDATED_AT,direction:DESC}){
    totalCount
    nodes{ name stargazerCount languages(first:8, orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}} }
  }
  pinnedItems(first:4, types:REPOSITORY){ nodes{ ... on Repository {
    name description url isPrivate primaryLanguage{name} repositoryTopics(first:3){nodes{topic{name}}} } } }
  contributionsCollection{
    totalCommitContributions
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount contributionLevel } } }
  }
 }
}"""

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch(user, token):
    body = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-squares"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if res.get("errors"):
        raise RuntimeError(res["errors"])
    u = res["data"]["user"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    cc = u["contributionsCollection"]
    days = [
        (d["date"], d["contributionCount"], LEVELS.get(d["contributionLevel"], 0))
        for wk in cc["contributionCalendar"]["weeks"] for d in wk["contributionDays"]
    ]
    pinned = [
        {"name": p["name"], "desc": p["description"] or "", "lang": (p["primaryLanguage"] or {}).get("name", ""),
         "tags": [n["topic"]["name"] for n in p["repositoryTopics"]["nodes"]], "url": p["url"]}
        for p in u["pinnedItems"]["nodes"] if p and not p.get("isPrivate")
    ]
    return dict(
        login=u["login"],
        total=cc["contributionCalendar"]["totalContributions"],
        commits=cc["totalCommitContributions"],
        prs=u["pullRequests"]["totalCount"],
        issues=u["issues"]["totalCount"],
        stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        repos=u["repositories"]["totalCount"],
        langs=sorted(langs.items(), key=lambda kv: -kv[1]),
        days=days,
        pinned=pinned,
    )


def snapshot(user):
    """Real numbers read from the public profile page, for building without a token.
    Values GitHub doesn't show publicly (commits, PRs, issues) are null and their bars are left out."""
    s = json.loads((ROOT / "snapshot.json").read_text(encoding="utf-8"))
    return dict(login=s.get("login", user), total=s["total"], commits=s.get("commits"), prs=s.get("prs"),
                issues=s.get("issues"), stars=s.get("stars"), repos=s.get("repos"),
                langs=[tuple(x) for x in s["langs"]], days=[tuple(x) for x in s["days"]], pinned=[])


def level_days(days):
    counts = sorted(c for _, c, _ in days if c)
    if not counts:
        return days
    q = [counts[int(len(counts) * f)] for f in (0.25, 0.5, 0.75)]
    return [(a, c, 0 if not c else 1 + sum(c > x for x in q)) for a, c, _ in days]


def streaks(days):
    today = dt.date.today().isoformat()
    days = [d for d in days if d[0] <= today]
    longest, cur, best = (0, None, None), 0, None
    run_start = None
    for date, c, _ in days:
        if c:
            run_start = run_start or date
            cur += 1
            if cur > longest[0]:
                longest = (cur, run_start, date)
        else:
            cur, run_start = 0, None
    # current streak counts back from today (or yesterday if today is still empty)
    i = len(days) - 1
    if i >= 0 and days[i][1] == 0:
        i -= 1
    n, end = 0, days[i][0] if i >= 0 else today
    while i >= 0 and days[i][1]:
        n += 1
        i -= 1
    start = days[i + 1][0] if n else end
    return (n, start, end), longest


def nice_date(s):
    if not s:
        return ""
    d = dt.date.fromisoformat(s)
    return f"{d.strftime('%b')} {d.day}"


# ---------------------------------------------------------------- face
def face_cells(cfg):
    n = cfg.get("photo_grid", 42)
    from PIL import Image

    from PIL import ImageDraw

    img = Image.open(ROOT / cfg["photo"]).convert("RGB")
    poly = cfg.get("photo_outline")
    mask = None
    if poly:  # keep only what is inside this outline (e.g. the trophies, not the people behind)
        mask = Image.new("L", img.size, 0)
        shapes = poly if isinstance(poly[0][0], list) else [poly]
        for shape in shapes:
            ImageDraw.Draw(mask).polygon([tuple(pt) for pt in shape], fill=255)

    def fit(im, resample):
        if cfg.get("photo_crop"):
            im = im.crop(tuple(cfg["photo_crop"]))
        w, h = im.size
        side = max(w, h) if poly else min(w, h)
        box = ((w - side) // 2, (h - side) // 2, (w - side) // 2 + side, (h - side) // 2 + side)
        return im.crop(box).resize((n, n), resample)

    img = fit(img, Image.LANCZOS)
    px = img.load()
    mpx = fit(mask, Image.BILINEAR).load() if mask else None
    cells = []
    for y in range(n):
        for x in range(n):
            r, g, b = px[x, y]
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            skin = r > 70 and r > g > b and r - b > 18
            dark = max(r, g, b) < 75 and not (g > r + 12 and g > b + 8)
            # soft oval keeps the background out
            ex, ey = (x - n / 2) / (n * 0.46), (y - n * 0.52) / (n * 0.52)
            # photo_mask "oval": keep everything inside the oval (for coloured or night lighting)
            if mpx is not None:
                if mpx[x, y] < 110:
                    continue
            else:
                keep = cfg.get("photo_mask") == "oval" or skin or dark
                if ex * ex + ey * ey > 1 or not keep:
                    continue
            cells.append((x, y, lum, b > r + 25 and b > g))  # blue parts get the cool palette
    # drop stray squares (background bits) that have few neighbours
    for _ in range(0 if poly else 2):
        have = {(c[0], c[1]) for c in cells}
        cells = [c for c in cells
                 if sum((c[0] + dx, c[1] + dy) in have for dx in (-1, 0, 1) for dy in (-1, 0, 1)) >= 5]
    if not cells:
        return []
    lums = sorted(c[2] for c in cells)
    lo, hi = lums[int(len(lums) * 0.03)], lums[int(len(lums) * 0.97)]
    out = []
    cut = cfg.get("photo_drop_dark", 0)  # 0..1: darkest squares to leave empty
    for x, y, lum, cool in cells:
        v = (lum - lo) / max(hi - lo, 1)
        if v < cut:
            continue
        out.append((x, y, max(0, min(6, int(round(v * 6)))), cool))
    return out


# ---------------------------------------------------------------- cards
def card_hero(cfg, d, t, face):
    s = Svg(W, 300, t)
    n = cfg.get("photo_grid", 42)
    cell = 252 / n
    fx, fy = 24, 24
    rnd = random.Random(3)
    for x, y, lv, cool in face:
        pal = t["cool"] if cool and cfg.get("photo_cool_blues", True) else t["face"]
        s.sq(fx + x * cell, fy + y * cell, cell * 0.84, pal[lv],
             (n - y) / n * 1.4 + x / n * 0.3 + rnd.random() * 0.3, rx=cell * 0.14)

    name = cfg["display_name"].upper()
    glyphs = [FONT.get(ch, FONT[" "]) for ch in name]
    cols = sum(len(g[0]) for g in glyphs) + len(glyphs) - 1
    area_x, area_w = 310, W - 310 - 28
    c = min(16, area_w / cols)
    y0 = 48
    cx = area_x
    col_i = 0
    for g in glyphs:
        for gx in range(len(g[0])):
            for gy in range(7):
                if g[gy][gx] == "#":
                    shade = mix(t["red"] if rnd.random() > 0.18 else t["red_hi"], t["purple"], gy / 6 * 0.55)
                    s.sq(cx + gx * c, y0 + gy * c, c - 2, shade, 0.5 + (col_i + gx) / cols * 1.4 + gy * 0.03, rx=1.5)
        cx += (len(g[0]) + 1) * c
        col_i += len(g[0]) + 1

    ty = y0 + 7 * c + 42
    s.text(area_x, ty, [(cfg["tagline"], t["text"], 700)], size=15, delay=2.0)
    s.sq(area_x, ty + 16, 8, t["blue"], 2.2, rx=1)
    s.text(area_x + 16, ty + 24, [(cfg["location"], t["dim"])], size=12, delay=2.2)
    s.text(area_x, ty + 52, [("@" + d["login"], t["red"], 700), ("  ·  ", t["dim"]),
                             (f"{fmt(d['total'])} contributions in the last year", t["dim"])], size=12, delay=2.4)
    return s.render()


def card_about(cfg, d, t):
    rows = cfg["about"]
    s = Svg(W, 74 + len(rows) * 32 + 8, t)
    s.header(24, 38, "about", "git log --graph")
    y0 = 76
    s.raw(f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["red"]}"/>'
          f'<stop offset="1" stop-color="{t["purple"]}"/></linearGradient></defs>')
    s.raw(f'<rect class="p {s._d(0.2)}" x="35" y="{y0}" width="2" height="{(len(rows) - 1) * 32}" fill="url(#g)"/>')
    for i, r in enumerate(rows):
        y = y0 + i * 32
        dl = 0.3 + i * 0.18
        if r.get("head"):
            s.raw(f'<circle class="p {s._d(dl)}" cx="36" cy="{y}" r="6" fill="{t["bg"]}" stroke="{t["red"]}" stroke-width="2.5"/>')
        else:
            s.sq(31, y - 5, 10, mix(t["red"], t["purple"], i / max(len(rows) - 1, 1)), dl, rx=2)
        h = hashlib.sha1(r["msg"].encode()).hexdigest()[:7]
        spans = [(h + " ", t["purple"])]
        if r.get("head"):
            spans.append(("(HEAD -> main) ", t["red"], 700))
        msg = r["msg"]
        if ":" in msg.split(" ")[0]:
            k, rest = msg.split(":", 1)
            spans += [(k + ":", t["text"], 700), (rest, t["text"])]
        else:
            first, _, rest = msg.partition(" ")
            spans += [(first + " ", t["text"], 700), (rest, t["text"])]
        s.text(58, y + 4, spans, size=13, delay=dl)
        s.text(W - 24, y + 4, [(r["when"], t["blue"])], size=11, delay=dl, anchor="end")
    return s.render()


def card_stack(cfg, t):
    items = cfg["stack"]
    per = 8
    rows = math.ceil(len(items) / per)
    s = Svg(W, 70 + rows * 92, t)
    s.header(24, 38, "stack", "ls ~/stack | wc -l", str(len(items)))
    pitch = (W - 48) / per
    for i, it in enumerate(items):
        cx = 24 + (i % per) * pitch + pitch / 2
        cy = 62 + (i // per) * 92
        dl = 0.2 + i * 0.09
        m = 7
        for gy in range(6):
            for gx in range(6):
                corner = (gx in (0, 5)) and (gy in (0, 5))
                if not corner:
                    s.sq(cx - 21 + gx * m, cy + gy * m, m - 1, it["color"], dl + (gx + gy) * 0.02, rx=1)
        s.text(cx, cy + 26, [(it["short"], it.get("fg", "#fff"), 800)], size=14, delay=dl + 0.25, anchor="middle")
        s.text(cx, cy + 62, [(it["name"], t["dim"])], size=11, delay=dl + 0.25, anchor="middle")
    return s.render()


def card_stats(d, t):
    s = Svg(W, 300, t)
    s.header(24, 38, "stats", "gh api user --stats")
    metrics = [("commits", d["commits"]), ("PRs", d["prs"]), ("issues", d["issues"]),
               ("stars", d["stars"]), ("repos", d["repos"])]
    metrics = [(k, v) for k, v in metrics if v is not None]
    top = max(v for _, v in metrics) or 1
    base = 250
    for i, (label, v) in enumerate(metrics):
        x = 34 + i * 80 + (5 - len(metrics)) * 40
        hgt = 14 + 150 * math.log10(v + 1) / math.log10(top + 1)
        strips = max(1, int(hgt // 7))
        for k in range(strips):
            shade = mix(t["purple"], t["red"], min(1, k / 12)) if k % 5 else t["red_hi"]
            s.sq(x, base - (k + 1) * 7, 46, shade, 0.2 + i * 0.12 + k * 0.035, rx=1, h=5)
        s.text(x + 23, base - strips * 7 - 8, [(fmt(v), t["text"], 700)], size=12, delay=0.4 + i * 0.12 + strips * 0.035, anchor="middle")
        s.text(x + 23, base + 20, [(label, t["dim"])], size=11, delay=0.3 + i * 0.12, anchor="middle")

    lx = 468
    s.header(lx, 38, "languages", "")
    langs = d["langs"][:5]
    total = sum(v for _, v in d["langs"]) or 1
    shares = [(n, v / total) for n, v in langs]
    other = 1 - sum(p for _, p in shares)
    if other > 0.005:
        shares.append(("other", other))
    cells, acc = [], 0.0
    for idx, (n, p) in enumerate(shares):
        acc += p
        while len(cells) < min(100, round(acc * 100)):
            cells.append(idx)
    while len(cells) < 100:
        cells.append(len(shares) - 1)
    g, gap = 17, 3
    for k, idx in enumerate(cells):
        cx, cy = k % 10, k // 10
        s.sq(lx + cx * (g + gap), 62 + cy * (g + gap), g, t["langs"][min(idx, 5)], 0.3 + (cx + cy) * 0.06, rx=2)
    ly = 72
    for idx, (n, p) in enumerate(shares):
        s.sq(lx + 214, ly + idx * 28 - 9, 10, t["langs"][min(idx, 5)], 0.8 + idx * 0.1, rx=1.5)
        s.text(lx + 232, ly + idx * 28, [(n, t["text"])], size=12, delay=0.8 + idx * 0.1)
        s.text(W - 24, ly + idx * 28, [(f"{p * 100:.1f}%", t["dim"])], size=11, delay=0.8 + idx * 0.1, anchor="end")
    return s.render()


def card_streak(d, t):
    s = Svg(W, 204, t)
    s.header(24, 38, "streak", "git log --since=1.year")
    days = d["days"]
    first = dt.date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7  # GitHub weeks start on Sunday
    pitch, sz = 11, 9
    gx, gy = 64, 78
    last_month = None
    weeks = (offset + len(days) + 6) // 7
    for i, (date, c, lv) in enumerate(days):
        k = i + offset
        col, row = k // 7, k % 7
        s.sq(gx + col * pitch, gy + row * pitch, sz, t["heat"][lv], 0.2 + col / weeks * 2.0 + row * 0.02, rx=1.5)
        m = date[5:7]
        if row == 0 or i == 0:
            if m != last_month and col < weeks - 2:
                s.text(gx + col * pitch, gy - 10, [(dt.date.fromisoformat(date).strftime("%b"), t["dim"])], size=10, delay=0.2 + col / weeks * 2.0)
                last_month = m
    for row, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        s.text(24, gy + row * pitch + 8, [(lab, t["dim"])], size=10, delay=0.1)
    (cn, cs, ce), (ln, ls, le) = streaks(days)
    rx = gx + weeks * pitch + 26
    s.text(rx, 92, [(fmt(d["total"]), t["red"], 800)], size=20, delay=2.2)
    s.text(rx, 108, [("contributions in the last year", t["dim"])], size=10, delay=2.2)
    s.text(rx, 134, [(f"{cn} day{'s' if cn != 1 else ''}", t["purple"], 800)], size=14, delay=2.4)
    s.text(rx, 148, [(f"current streak · {nice_date(cs)} - {nice_date(ce)}" if cn else "current streak", t["dim"])], size=10, delay=2.4)
    s.text(rx, 172, [(f"{ln} day{'s' if ln != 1 else ''}", t["blue"], 800)], size=14, delay=2.6)
    s.text(rx, 186, [(f"longest streak · {nice_date(ls)} - {nice_date(le)}" if ln else "longest streak", t["dim"])], size=10, delay=2.6)
    return s.render()


def card_projects(projects, t):
    rows = math.ceil(len(projects) / 2)
    s = Svg(W, 62 + rows * 142, t)
    s.header(24, 38, "projects", "gh repo list --pinned")
    cw = (W - 48 - 16) / 2
    for i, p in enumerate(projects):
        x = 24 + (i % 2) * (cw + 16)
        y = 58 + (i // 2) * 142
        dl = 0.3 + i * 0.2
        s.raw(f'<rect class="t {s._d(dl)}" x="{x}" y="{y}" width="{cw:.1f}" height="128" rx="6" fill="none" stroke="{t["border"]}"/>')
        for gy in range(3):  # tiny repo glyph
            for gx in range(2):
                s.sq(x + 16 + gx * 5, y + 16 + gy * 5, 4, t["dim"], dl, rx=0.5)
        fs = 14 if len(p["name"]) <= 24 else 12  # long repo names get a smaller font
        s.text(x + 34, y + 28, [(p["name"], t["red"], 700)], size=fs, delay=dl)
        tag_x = x + 34 + len(p["name"]) * fs * 0.6 + 10
        s.raw(f'<rect class="t {s._d(dl)}" x="{tag_x:.1f}" y="{y + 16}" width="44" height="17" rx="8.5" fill="none" stroke="{t["purple"]}"/>')
        s.text(tag_x + 22, y + 28, [("Public", t["purple"])], size=10, delay=dl, anchor="middle")
        for k in range(3):
            s.sq(x + cw - 40 + k * 9, y + 18, 6, (t["red"], t["purple"], t["blue"])[k], dl + 0.1 + k * 0.08, rx=1)
        for li, line in enumerate(wrap(p.get("desc", ""), 52)[:2]):
            s.text(x + 16, y + 58 + li * 18, [(line, t["text"])], size=12, delay=dl + 0.1)
        s.sq(x + 16, y + 100, 9, t["red"], dl + 0.2, rx=1.5)
        meta = [(p.get("lang", "") or "-", t["text"], 700)]
        for tag in p.get("tags", [])[:3]:
            meta.append(("   " + tag, t["blue"]))
        s.text(x + 32, y + 109, meta, size=11, delay=dl + 0.2)
    return s.render()


def badge(link, t):
    s = Svg(200, 48, t)
    icon = ICONS.get(link["type"], ICONS["link"])
    for gy, row in enumerate(icon):
        for gx, ch in enumerate(row):
            if ch == "#":
                s.sq(20 + gx * 3.4, 13 + gy * 3.4, 2.9, t["red"], 0.1 + (gx + gy) * 0.03, rx=0.4)
    s.text(52, 29, [(link["label"], t["text"], 700)], size=13, delay=0.4)
    n = max(4, int(len(link["label"]) * 7.8 / 6))
    for k in range(n):
        s.sq(52 + k * 6, 36, 4, t["red"] if k % 3 else t["purple"], 0.5 + k * 0.04, rx=0.5, h=2)
    return s.render(frame=False)


def card_push(d, t):
    s = Svg(W, 112, t)
    s.sq(24, 26, 10, t["red"], 0.1, rx=1.5)
    s.text(42, 36, [("$ ", t["red"], 800), ("git push origin main", t["text"], 700)], size=13, delay=0.1)
    n = d["total"]
    s.text(24, 62, [(f"Writing objects: 100% ({fmt(n)}/{fmt(n)}), done.", t["dim"])], size=11, delay=2.6)
    s.text(W - 24, 62, [("Everything up-to-date", t["blue"])], size=11, delay=2.8, anchor="end")
    count = 70
    pitch = (W - 48) / count
    for k in range(count):
        s.sq(24 + k * pitch, 76, pitch - 3, mix(t["purple"], t["red"], k / (count - 1)), 0.3 + k * 0.032, rx=1.5, h=14)
    return s.render()


# ---------------------------------------------------------------- readme
def picture(name, alt, width=None):
    w = f' width="{width}"' if width else ""
    return (
        f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">\n'
        f'  <img alt="{esc(alt)}" src="./assets/{name}-light.svg"{w}>\n</picture>'
    )


def readme(cfg, links):
    badges = "\n".join(
        f'<a href="{esc(l["url"])}">{picture("link-" + l["type"], l["label"], 160)}</a>' for l in links
    )
    return f"""<!-- Generated by generate.py. Edit config.json, not this file. -->
<div align="center">

{picture("hero", cfg["display_name"])}

{picture("about", "about")}

{picture("stack", "stack")}

{picture("stats", "stats")}

{picture("streak", "streak")}

{picture("projects", "projects")}

<p align="center">
{badges}
</p>

{picture("push", "git push origin main")}

</div>
"""


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    user = os.environ.get("GH_USER") or cfg["username"]
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and not user.startswith("YOUR_"):
        d = fetch(user, token)
        print(f"live data for {user}: {d['total']} contributions")
    else:
        d = snapshot(user)
        print("no token: using snapshot.json (real numbers from the public profile page)")

    src = cfg.get("projects_source", "auto")
    projects = d["pinned"] if (src == "pinned" or (src == "auto" and d["pinned"])) else cfg["projects"]
    links = []
    for l in cfg["links"]:
        l = dict(l)
        if l["type"] == "github" and not user.startswith("YOUR_"):
            l["url"] = f"https://github.com/{user}"
        links.append(l)

    face = face_cells(cfg)
    OUT.mkdir(exist_ok=True)
    for theme, t in THEMES.items():
        files = {
            "hero": card_hero(cfg, d, t, face),
            "about": card_about(cfg, d, t),
            "stack": card_stack(cfg, t),
            "stats": card_stats(d, t),
            "streak": card_streak(d, t),
            "projects": card_projects(projects[:4], t),
            "push": card_push(d, t),
        }
        for l in links:
            files["link-" + l["type"]] = badge(l, t)
        for name, svg in files.items():
            (OUT / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")
    (ROOT / "README.md").write_text(readme(cfg, links), encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} svgs and README.md")


if __name__ == "__main__":
    main()
