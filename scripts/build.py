"""Build the animated SVG cards for the profile README.

Usage:
    python scripts/build.py            # static cards only
    GITHUB_TOKEN=... python scripts/build.py   # also refresh the stats card

Every card uses the same dark crimson HUD palette so it reads well on both
GitHub themes.
"""

import datetime as dt
import json
import math
import os
import random
import urllib.request
from pathlib import Path

USER = "josephfentpais"
OUT = Path(__file__).resolve().parent.parent / "assets"

BG = "#120A0B"
PANEL = "#1A0F11"
LINE = "#3D1D21"
RED = "#C62F34"
EMBER = "#E8613C"
CREAM = "#F2E3D5"
MUTED = "#A08480"
HEAT = ["#2A1517", "#5E1A1F", "#8E2228", "#C62F34", "#E8613C"]

COND = "Bahnschrift, 'Barlow Condensed', 'Roboto Condensed', 'Arial Narrow', 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', Consolas, 'SFMono-Regular', Menlo, monospace"

BASE_CSS = f"""
.cond{{font-family:{COND};font-weight:700}}
.mono{{font-family:{MONO}}}
.up{{animation:up .9s cubic-bezier(.2,.7,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
.fade{{animation:fade .6s ease-out both}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
.scan{{animation:scan 5s linear infinite}}
@keyframes scan{{from{{transform:translateY(-20px)}}to{{transform:translateY(420px)}}}}
.petal{{animation:fall linear infinite}}
@keyframes fall{{0%{{transform:translate(0,-40px) rotate(0);opacity:0}}10%{{opacity:.9}}90%{{opacity:.8}}100%{{transform:translate(-120px,420px) rotate(540deg);opacity:0}}}}
.pulse{{animation:pulse 1.8s ease-in-out infinite}}
@keyframes pulse{{50%{{opacity:.25}}}}
.blink{{animation:blink 1.1s steps(2) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""

PETAL = "M0,0 C5,-9 16,-10 24,-2 C16,3 6,4 0,0Z"


def svg(w, h, label, body, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}">'
        f"<style>{BASE_CSS}{css}</style>"
        f'<defs><clipPath id="clip"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
        f'<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
        f'<path d="M28 0H0V28" fill="none" stroke="{LINE}" stroke-width=".6" opacity=".55"/></pattern>'
        f'<radialGradient id="glow" cx="80%" cy="40%" r="60%"><stop offset="0" stop-color="{RED}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient></defs>'
        f'<g clip-path="url(#clip)"><rect width="{w}" height="{h}" fill="{BG}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#grid)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#glow)"/>'
        f"{body}"
        f'<rect class="scan" width="{w}" height="2" fill="{RED}" opacity=".18"/>'
        f'</g><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{LINE}"/></svg>'
    )


def brackets(w, h, m=14, s=22, color=RED):
    p = []
    for x, y, dx, dy in ((m, m, 1, 1), (w - m, m, -1, 1), (m, h - m, 1, -1), (w - m, h - m, -1, -1)):
        p.append(f"M{x},{y + dy * s}V{y}H{x + dx * s}")
    return f'<path d="{"".join(p)}" fill="none" stroke="{color}" stroke-width="2"/>'


def petals(w, n, seed, h=340):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x = rnd.uniform(0.15, 1.05) * w
        dur = rnd.uniform(7, 13)
        delay = -rnd.uniform(0, dur)
        s = rnd.uniform(0.6, 1.3)
        color = rnd.choice([RED, RED, EMBER, "#8E2228"])
        out.append(
            f'<g transform="translate({x:.0f},0) scale({s:.2f})"><path class="petal" d="{PETAL}" '
            f'fill="{color}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s;'
            f'transform-box:fill-box;transform-origin:center"/></g>'
        )
    return "".join(out)


def cut(x, y, w, h, c=10):
    return f"{x + c},{y} {x + w},{y} {x + w},{y + h - c} {x + w - c},{y + h} {x},{y + h} {x},{y + c}"


# ---------------------------------------------------------------- header
def header():
    w, h = 1000, 340
    cx, cy, r = 810, 170, 115
    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r * k:.0f}" fill="none" stroke="{RED}" stroke-opacity="{0.55 - k * 0.3:.2f}"/>'
        for k in (0.33, 0.66, 1)
    )
    ticks = "".join(
        f'<line x1="{cx + (r + 4) * math.cos(a):.1f}" y1="{cy + (r + 4) * math.sin(a):.1f}" '
        f'x2="{cx + (r + (12 if i % 6 == 0 else 8)) * math.cos(a):.1f}" '
        f'y2="{cy + (r + (12 if i % 6 == 0 else 8)) * math.sin(a):.1f}" stroke="{MUTED}" stroke-width="1.2"/>'
        for i, a in ((i, i * math.pi / 18) for i in range(36))
    )
    sweep = (
        f'<g class="sweep" style="transform-origin:{cx}px {cy}px">'
        f'<path d="M{cx},{cy} L{cx + r},{cy} A{r},{r} 0 0,0 {cx + r * math.cos(-0.7):.1f},{cy + r * math.sin(-0.7):.1f}Z" fill="url(#sw)"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{EMBER}" stroke-width="2"/></g>'
    )
    blips = "".join(
        f'<circle class="pulse" cx="{cx + bx}" cy="{cy + by}" r="4" fill="{EMBER}" style="animation-delay:{d}s"/>'
        for bx, by, d in ((-48, -40, 0), (62, 28, 0.6), (-20, 70, 1.2), (30, -78, 0.3))
    )
    css = (
        ".sweep{animation:spin 4s linear infinite}@keyframes spin{to{transform:rotate(-360deg)}}"
        ".wipe{animation:wipe 1s .2s cubic-bezier(.7,0,.2,1) both}"
        "@keyframes wipe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}"
        ".ghost{animation:ghost 4s 1.4s infinite}"
        "@keyframes ghost{0%,92%,100%{opacity:0;transform:none}93%{opacity:.8;transform:translate(4px,-2px)}"
        "95%{opacity:.6;transform:translate(-5px,1px)}97%{opacity:0}}"
    )
    body = f"""
<defs><linearGradient id="sw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{EMBER}" stop-opacity="0"/><stop offset="1" stop-color="{EMBER}" stop-opacity=".45"/></linearGradient></defs>
{petals(w, 14, 86, h)}
{brackets(w, h)}
<g>{rings}{ticks}
<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{RED}" stroke-opacity=".35"/>
<line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="{cy + r}" stroke="{RED}" stroke-opacity=".35"/>
{sweep}{blips}
<circle cx="{cx}" cy="{cy}" r="4" fill="{CREAM}"/></g>
<text class="mono fade" x="60" y="72" font-size="14" fill="{MUTED}" letter-spacing="3">// PERSONNEL FILE · No. 086</text>
<g class="wipe">
<text class="cond ghost" x="56" y="150" font-size="76" fill="{EMBER}" letter-spacing="1">JOSEPH FUENTES</text>
<text class="cond" x="56" y="150" font-size="76" fill="{CREAM}" letter-spacing="1">JOSEPH FUENTES</text>
</g>
<g class="up" style="animation-delay:.9s">
<rect x="60" y="172" width="6" height="30" fill="{RED}"/>
<text class="cond" x="78" y="196" font-size="28" fill="{RED}" letter-spacing="4">FULL-STACK DEVELOPER</text>
<text x="80" y="228" font-size="17" fill="{MUTED}" letter-spacing="6" font-family="'Noto Sans JP','Hiragino Sans','Yu Gothic',sans-serif">フルスタック開発者</text>
</g>
<g class="up mono" style="animation-delay:1.3s" font-size="14">
<rect x="60" y="256" width="148" height="28" rx="4" fill="{PANEL}" stroke="{LINE}"/>
<circle class="pulse" cx="76" cy="270" r="4.5" fill="{EMBER}"/>
<text x="90" y="275" fill="{CREAM}">STATUS: ONLINE</text>
<text x="224" y="275" fill="{MUTED}">41.7286°N 1.8264°E — MANRESA, BCN<tspan class="blink" fill="{EMBER}"> ▍</tspan></text>
</g>
<text class="mono fade" x="{cx}" y="{cy + r + 36}" font-size="12" fill="{MUTED}" text-anchor="middle" letter-spacing="3" style="animation-delay:1.6s">SCANNING · REPOSITORIES</text>
"""
    return svg(w, h, "Joseph Fuentes — full-stack developer", body, css)


# ---------------------------------------------------------------- loadout
LOADOUT = [
    ("PYTHON", "primary"), ("DJANGO", "framework"), ("GRAPHQL", "api"), ("POSTGRESQL", "storage"),
    ("CELERY", "async"), ("TYPESCRIPT", "primary"), ("NEXT.JS", "framework"), ("REACT", "ui"),
    ("DOCKER", "deploy"), ("LINUX", "ops"),
]


def loadout():
    w, h = 1000, 250
    sw, sh, gap, x0, y0 = 172, 64, 12, 40, 76
    slots = []
    for i, (name, kind) in enumerate(LOADOUT):
        col, row = i % 5, i // 5
        x, y = x0 + col * (sw + gap), y0 + row * (sh + gap)
        accent = RED if kind == "primary" else LINE
        slots.append(
            f'<g class="up" style="animation-delay:{0.25 + i * 0.07:.2f}s">'
            f'<polygon points="{cut(x, y, sw, sh, 12)}" fill="{PANEL}" stroke="{accent}" stroke-width="1.5"/>'
            f'<rect x="{x}" y="{y + 12}" width="3" height="{sh - 24}" fill="{RED}"/>'
            f'<text class="mono" x="{x + 16}" y="{y + 22}" font-size="10" fill="{MUTED}" letter-spacing="2">'
            f"{i + 1:02d} · {kind.upper()}</text>"
            f'<text class="cond" x="{x + 16}" y="{y + 49}" font-size="21" fill="{CREAM}" letter-spacing=".5">{name}</text>'
            f"</g>"
        )
    css = (
        ".shine{animation:shine 6s 2s ease-in-out infinite both}"
        "@keyframes shine{0%{transform:translateX(-200px)}40%,100%{transform:translateX(1200px)}}"
    )
    body = f"""
{brackets(w, h, 10, 16)}
<text class="cond fade" x="40" y="50" font-size="24" fill="{CREAM}" letter-spacing="3">LOADOUT</text>
<text class="mono fade" x="960" y="50" font-size="12" fill="{MUTED}" letter-spacing="2" text-anchor="end">// EQUIPPED TECHNOLOGIES</text>
<line x1="40" y1="60" x2="960" y2="60" stroke="{LINE}"/>
{"".join(slots)}
<g class="shine"><polygon points="0,60 60,60 20,250 -40,250" fill="{CREAM}" opacity=".05"/></g>
"""
    return svg(w, h, "Loadout: " + ", ".join(n for n, _ in LOADOUT), body, css)


# ---------------------------------------------------------------- stats
QUERY = """query($login:String!){user(login:$login){createdAt
contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-build"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)["data"]["user"]


def streaks(days):
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    tail = counts[:-1] if counts and counts[-1] == 0 else counts  # today may still be empty
    for c in reversed(tail):
        if not c:
            break
        current += 1
    return current, longest


def stats(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for wk in weeks for d in wk["contributionDays"]]
    current, longest = streaks(days)
    active = sum(1 for d in days if d["contributionCount"])
    best = max(days, key=lambda d: d["contributionCount"])
    since = user["createdAt"][:7].replace("-", ".")
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")

    w, h = 1000, 300
    blocks = [
        ("CONTRIBUTIONS", str(cal["totalContributions"]), "last 12 months"),
        ("CURRENT STREAK", f"{current}d", "consecutive days"),
        ("LONGEST STREAK", f"{longest}d", "personal best"),
        ("ACTIVE DAYS", str(active), f"best day · {best['contributionCount']}"),
    ]
    tiles = []
    for i, (label, value, sub) in enumerate(blocks):
        x, y = 40 + (i % 2) * 230, 80 + (i // 2) * 100
        tiles.append(
            f'<g class="up" style="animation-delay:{0.2 + i * 0.12:.2f}s">'
            f'<polygon points="{cut(x, y, 214, 86, 12)}" fill="{PANEL}" stroke="{LINE}"/>'
            f'<text class="mono" x="{x + 16}" y="{y + 22}" font-size="10" fill="{MUTED}" letter-spacing="2">{label}</text>'
            f'<text class="cond" x="{x + 16}" y="{y + 62}" font-size="38" fill="{CREAM}">{value}</text>'
            f'<text class="mono" x="{x + 198}" y="{y + 72}" font-size="10" fill="{RED}" text-anchor="end">{sub}</text>'
            f"</g>"
        )

    recent = weeks[-27:]
    peak = max((d["contributionCount"] for wk in recent for d in wk["contributionDays"]), default=0) or 1
    cells, cs, cg, hx, hy = [], 13, 3, 532, 92
    for wi, wk in enumerate(recent):
        for d in wk["contributionDays"]:
            wd = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            c = d["contributionCount"]
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / peak))
            cells.append(
                f'<rect class="cell" x="{hx + wi * (cs + cg)}" y="{hy + wd * (cs + cg)}" width="{cs}" height="{cs}" '
                f'rx="2.5" fill="{HEAT[lvl]}" style="animation-delay:{0.4 + wi * 0.03:.2f}s"><title>{d["date"]}: {c}</title></rect>'
            )
    legend = "".join(
        f'<rect x="{850 + i * 17}" y="222" width="13" height="13" rx="2.5" fill="{c}"/>' for i, c in enumerate(HEAT)
    )
    css = (
        ".cell{animation:cell .5s ease-out both}"
        "@keyframes cell{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}"
    )
    body = f"""
{brackets(w, h, 10, 16)}
<text class="cond fade" x="40" y="50" font-size="24" fill="{CREAM}" letter-spacing="3">SORTIE RECORD</text>
<text class="mono fade" x="960" y="50" font-size="12" fill="{MUTED}" letter-spacing="2" text-anchor="end">// GITHUB ACTIVITY · INCLUDES PRIVATE WORK</text>
<line x1="40" y1="60" x2="960" y2="60" stroke="{LINE}"/>
{"".join(tiles)}
<text class="mono fade" x="{hx}" y="80" font-size="10" fill="{MUTED}" letter-spacing="2">LAST 6 MONTHS</text>
{"".join(cells)}
<text class="mono" x="842" y="233" font-size="10" fill="{MUTED}" text-anchor="end">less</text>{legend}
<text class="mono" x="940" y="233" font-size="10" fill="{MUTED}">more</text>
<text class="mono fade" x="{hx}" y="270" font-size="10" fill="{MUTED}" letter-spacing="1">ENLISTED {since} · UPDATED {today} UTC</text>
"""
    return svg(w, h, f"GitHub activity: {cal['totalContributions']} contributions in the last year", body, css)


# ---------------------------------------------------------------- footer
def footer():
    w, h = 1000, 120
    body = f"""
{petals(w, 8, 7, h)}
<line x1="40" y1="60" x2="380" y2="60" stroke="{LINE}"/><line x1="620" y1="60" x2="960" y2="60" stroke="{LINE}"/>
<text class="mono" x="500" y="65" font-size="14" fill="{MUTED}" text-anchor="middle" letter-spacing="4">END OF TRANSMISSION<tspan class="blink" fill="{EMBER}"> ▍</tspan></text>
"""
    return svg(w, h, "End of transmission", body, ".petal{animation-name:fall2}@keyframes fall2{0%{transform:translate(0,-30px) rotate(0);opacity:0}15%{opacity:.9}100%{transform:translate(-80px,150px) rotate(360deg);opacity:0}}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "header.svg").write_text(header())
    (OUT / "loadout.svg").write_text(loadout())
    (OUT / "footer.svg").write_text(footer())
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        (OUT / "stats.svg").write_text(stats(fetch(token)))
    print("built", sorted(p.name for p in OUT.glob("*.svg")))


if __name__ == "__main__":
    main()
