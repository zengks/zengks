"""Generate the animated New Year 2027 SVGs (banner, divider, Beyond code card).

Run from the repo root: python3 scripts/new_year_2027.py
Animation is plain CSS inside each SVG, so it plays in <img> tags on GitHub and
stops (showing the final frame) when the viewer prefers reduced motion.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "new-year-2027"
FONT = "Arial,Helvetica,sans-serif"

THEMES = {
    "dark": {
        "sky": ("#10172a", "#242245"),
        "glass": ("#1c2540", "#10172a"),
        "stroke": "#384368",
        "accent_stroke": "#afaaff",
        "text": "#f2f4ff",
        "muted": "#aebbd8",
        "gold": "#f9cf89",
        "year": ("#f9cf89", "#f2f4ff", "#ff68c8"),
        "fire": ["#ffd275", "#ff68c8", "#aa90ff", "#59e1f4", "#fff3c4"],
        "grid": "#7f93c4",
        "card": "#1a2238",
        "card_stroke": "#3a4467",
        "line": "#384368",
        "line_accent": "#afaaff",
        "glow": ".55",
    },
    "light": {
        "sky": ("#fbfaff", "#e5e4f6"),
        "glass": ("#fffffd", "#fbfaff"),
        "stroke": "#c4c7e0",
        "accent_stroke": "#6155aa",
        "text": "#222a47",
        "muted": "#4e5a7a",
        "gold": "#8a5619",
        "year": ("#8a5619", "#222a47", "#ad3f88"),
        "fire": ["#b7680e", "#ad3f88", "#5343c6", "#087d9c", "#c4502c"],
        "grid": "#627c9e",
        "card": "#f5f3fc",
        "card_stroke": "#d9d1eb",
        "line": "#c4c7e0",
        "line_accent": "#6155aa",
        "glow": ".3",
    },
}

# Shared keyframes. One firework cycle: rocket rises (0-28%), bursts (28-80%), rests.
BASE_CSS = """
.rk{animation:rk var(--p) cubic-bezier(.25,.6,.4,1) var(--d) infinite both}
.bu{animation:bu var(--p) ease-out var(--d) infinite both}
.gl{opacity:.3;animation:gl var(--p) ease-out var(--d) infinite both}
.cf{animation:cf var(--p) linear var(--d) infinite both}
.tw{animation:tw var(--p) ease-in-out var(--d) infinite both}
@keyframes rk{0%{transform:translateY(var(--h));opacity:0}4%{opacity:1}26%{opacity:1}28%,100%{transform:translateY(0);opacity:0}}
@keyframes bu{0%,27%{transform:scale(.1);opacity:0}31%{opacity:1}55%{opacity:.9}80%,100%{transform:translateY(8px) scale(1.06);opacity:0}}
@keyframes gl{0%,27%{opacity:0}32%{opacity:var(--g)}75%,100%{opacity:0}}
@keyframes cf{0%{transform:translate(0,-30px) rotate(0)}100%{transform:translate(var(--x),var(--h)) rotate(720deg)}}
@keyframes tw{0%,100%{opacity:.25;transform:scale(.6)}50%{opacity:1;transform:scale(1)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.rk{display:none}}
"""


def burst(rng: random.Random, x: float, y: float, r: float, color: str, period: float,
          delay: float, rise: float, glow: str, uid: str, inner: str = "") -> str:
    """A rocket rising `rise` px to (x, y), then a ring of rays with sparks at the tips.

    `inner` adds a shorter second ring in another colour (peony-style shell).
    """
    n = rng.randint(22, 30)
    rays, tips = [], []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-.08, .08)
        rr = r * rng.uniform(.75, 1.0)
        x0, y0 = math.cos(a) * rr * .28, math.sin(a) * rr * .28
        x1, y1 = math.cos(a) * rr, math.sin(a) * rr
        rays.append(f"M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}")
        tips.append(f'<circle cx="{x1 * 1.08:.1f}" cy="{y1 * 1.08:.1f}" r="{rng.uniform(1.2, 2.1):.1f}"/>')
    style = f"--p:{period}s;--d:{delay}s"
    return (
        f'<g transform="translate({x:.0f} {y:.0f})">'
        f'<circle class="gl" style="{style};--g:{glow}" r="{r * 1.5:.0f}" fill="url(#glow-{uid})"/>'
        f'<g class="rk" style="{style};--h:{rise:.0f}px"><path d="M0 0v16" stroke="{color}" stroke-width="2.2" '
        f'stroke-linecap="round" opacity=".9"/><circle r="2.6" fill="{color}"/></g>'
        f'<g class="bu" style="{style}"><path d="{"".join(rays)}" stroke="{color}" stroke-width="1.9" '
        f'stroke-linecap="round" fill="none"/><g fill="{color}">{"".join(tips)}</g>'
        f'{ring(rng, r * .5, inner) if inner else ""}'
        f'<circle r="3" fill="{color}"/></g></g>'
    )


def ring(rng: random.Random, r: float, color: str) -> str:
    n = rng.randint(12, 16)
    d = "".join(
        f"M{math.cos(a) * r * .3:.1f} {math.sin(a) * r * .3:.1f}L{math.cos(a) * r:.1f} {math.sin(a) * r:.1f}"
        for a in (2 * math.pi * (i + .5) / n for i in range(n))
    )
    return f'<path d="{d}" stroke="{color}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity=".9"/>'



def glows(t: dict, uid_prefix: str) -> str:
    return "".join(
        f'<radialGradient id="glow-{uid_prefix}{i}"><stop stop-color="{c}" stop-opacity=".5"/>'
        f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
        for i, c in enumerate(t["fire"])
    )


def confetti(rng: random.Random, t: dict, n: int, x0: float, x1: float, height: float) -> str:
    out = []
    for _ in range(n):
        p = rng.uniform(5, 9)
        style = f"--p:{p:.1f}s;--d:{-rng.uniform(0, p):.1f}s;--x:{rng.uniform(-30, 30):.0f}px;--h:{height + 40:.0f}px"
        out.append(
            f'<g transform="translate({rng.uniform(x0, x1):.0f} 0)"><rect class="cf" style="{style}" '
            f'x="-1.5" y="-3" width="3" height="6" rx="1" fill="{rng.choice(t["fire"])}" '
            f'opacity="{rng.uniform(.45, .85):.2f}"/></g>'
        )
    return "".join(out)


def sparkles(rng: random.Random, t: dict, pts: list[tuple[float, float, float]]) -> str:
    star = "M0 -1Q.18 -.18 1 0Q.18 .18 0 1Q-.18 .18 -1 0Q-.18 -.18 0 -1Z"
    return "".join(
        f'<g transform="translate({x} {y}) scale({s})"><path class="tw" '
        f'style="--p:{rng.uniform(1.6, 3):.1f}s;--d:{-rng.uniform(0, 3):.1f}s" d="{star}" '
        f'fill="{rng.choice(t["fire"])}"/></g>'
        for x, y, s in pts
    )


def banner(mode: str) -> str:
    t = THEMES[mode]
    rng = random.Random(2027)
    y0, y1, y2 = t["year"]
    # Countdown runs once: 3 → 2 → 1 → "2026" → last digit rolls to "2027".
    css = BASE_CSS + """
.cd,.d6,.flash{opacity:0}
.cd{animation:cd 3.4s ease-out both;transform-origin:929px 172px}
.c3{animation-name:c3}.c2{animation-name:c2}.c1{animation-name:c1}
@keyframes c3{0%{opacity:0;transform:scale(1.6)}5%{opacity:1;transform:scale(1)}19%{opacity:1}22%,100%{opacity:0;transform:scale(.7)}}
@keyframes c2{0%,23%{opacity:0;transform:scale(1.6)}28%{opacity:1;transform:scale(1)}42%{opacity:1}45%,100%{opacity:0;transform:scale(.7)}}
@keyframes c1{0%,46%{opacity:0;transform:scale(1.6)}51%{opacity:1;transform:scale(1)}66%{opacity:1}69%,100%{opacity:0;transform:scale(.7)}}
.yr{animation:yr 3.4s ease-out both}
@keyframes yr{0%,69%{opacity:0}74%,100%{opacity:1}}
.d6{animation:d6 3.4s cubic-bezier(.5,0,.75,0) both}
@keyframes d6{0%,69%{opacity:0;transform:translateY(0)}74%,85%{opacity:1;transform:translateY(0)}93%,100%{opacity:0;transform:translateY(-95px)}}
.d7{animation:d7 3.4s cubic-bezier(.2,.9,.3,1.3) both}
@keyframes d7{0%,85%{opacity:0;transform:translateY(95px)}96%,100%{opacity:1;transform:translateY(0)}}
.hny{animation:hny 3.6s ease-out both}
@keyframes hny{0%,88%{opacity:0;letter-spacing:0}100%{opacity:1;letter-spacing:2.6px}}
.flash{animation:flash 3.8s ease-out both}
@keyframes flash{0%,86%{opacity:0}90%{opacity:.9}100%{opacity:0}}
.shine{animation:shine 5s ease-in-out 4s infinite both}
@keyframes shine{0%{transform:translateX(-160px) skewX(-20deg)}35%,100%{transform:translateX(360px) skewX(-20deg)}}
"""
    big = f'font-family="{FONT}" font-weight="700" font-size="93" letter-spacing="4"'
    count = "".join(
        f'<text class="cd c{n}" x="929" y="208" text-anchor="middle" {big} fill="url(#year)">{n}</text>'
        for n in (3, 2, 1)
    )
    # Fireworks: an opening volley timed to the year flip, then each repeats on its own period.
    spots = [(680, 84, 92), (1120, 74, 88), (1030, 300, 80), (750, 290, 74), (1160, 230, 58),
             (630, 200, 52), (880, 40, 50), (1185, 150, 42), (985, 30, 40)]
    fw = []
    for i, (x, y, r) in enumerate(spots):
        period = round(3.3 + i * .55, 2)
        delay = round(2.35 + (i % 4) * .12 + (i // 4) * .45, 2)
        k = len(t["fire"])
        fw.append(burst(rng, x, y, r, t["fire"][i % k], period, delay, 345 - y, t["glow"],
                        f"b{i % k}", inner=t["fire"][(i + 2) % k] if r > 60 else ""))
    stars = sparkles(rng, t, [(626, 120, 6), (742, 52, 5), (1086, 34, 6), (1172, 300, 5),
                              (720, 318, 4), (1140, 110, 4), (905, 300, 5)])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="340" viewBox="0 0 1200 340" role="img" aria-labelledby="t">
<title id="t">Steven Zeng, full-stack developer in Greater Vancouver, BC, Canada. Happy New Year 2027.</title>
<style>{css}</style>
<defs>
<linearGradient id="sky" x2="100%" y2="100%"><stop stop-color="{t['sky'][0]}"/><stop offset="1" stop-color="{t['sky'][1]}"/></linearGradient>
<linearGradient id="glass" x2="100%" y2="100%"><stop stop-color="{t['glass'][0]}"/><stop offset="1" stop-color="{t['glass'][1]}"/></linearGradient>
<linearGradient id="year" gradientUnits="userSpaceOnUse" x1="825" x2="1070" y1="200" y2="190"><stop stop-color="{y0}"/><stop offset=".47" stop-color="{y1}"/><stop offset="1" stop-color="{y2}"/></linearGradient>
<linearGradient id="shinefill" x2="100%"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{t['grid']}" opacity=".18"/></pattern>
<clipPath id="edge"><rect width="1200" height="340" rx="24"/></clipPath>
<clipPath id="digit"><rect x="975" y="112" width="70" height="112"/></clipPath>
<clipPath id="yeartext"><text x="818" y="208" {big}>2027</text></clipPath>
{glows(t, 'b')}
</defs>
<rect x=".6" y=".6" width="1198.8" height="338.8" rx="23.4" fill="url(#sky)" stroke="{t['stroke']}" stroke-width="1.2"/>
<g clip-path="url(#edge)">
<path d="M604 0h596v340H604Z" fill="url(#grid)"/>
<path d="M690 228v-65h41m-24 95h76m295-171v-27h41m-27 182h53v-63h33" fill="none" stroke="{t['stroke']}" stroke-width="1.35"/>
{confetti(rng, t, 26, 560, 1190, 340)}
{''.join(fw)}
{stars}
<rect x="796" y="106" width="332" height="152" rx="15" transform="rotate(8 962 182)" fill="{t['glass'][0]}" fill-opacity=".57" stroke="{t['stroke']}" stroke-width="1.35"/>
<rect x="763" y="80" width="336" height="166" rx="16" fill="url(#glass)" stroke="{t['accent_stroke']}" stroke-opacity=".7" stroke-width="1.3"/>
<rect class="flash" x="763" y="80" width="336" height="166" rx="16" fill="none" stroke="{t['fire'][0]}" stroke-width="5"/>
<circle cx="784" cy="100" r="3.4" fill="{t['fire'][0]}"/><circle cx="797" cy="100" r="3.4" fill="{t['fire'][2]}"/><circle cx="810" cy="100" r="3.4" fill="{t['fire'][1]}"/>
<path d="M776 116h310" stroke="{t['stroke']}" stroke-width="1"/>
<text class="hny" x="1076" y="103" fill="{t['muted']}" font-size="12" font-weight="600" letter-spacing="2.6" text-anchor="end" font-family="{FONT}">HAPPY NEW YEAR</text>
{count}
<g class="yr"><text x="818" y="208" {big} fill="url(#year)">202</text></g>
<g clip-path="url(#digit)"><text class="d6" x="985" y="208" {big} fill="url(#year)">6</text><text class="d7" x="985" y="208" {big} fill="url(#year)">7</text></g>
<g clip-path="url(#yeartext)"><rect class="shine" x="800" y="110" width="90" height="120" fill="url(#shinefill)" opacity=".55"/></g>
<text x="929" y="234" fill="{t['muted']}" font-size="11.5" font-weight="600" letter-spacing="2" text-anchor="middle" font-family="{FONT}" class="hny">NEW YEAR · NEW BUILDS</text>
</g>
<g font-family="{FONT}">
<rect x="48" y="43" width="6" height="6" rx="2" fill="{t['gold']}"/>
<text x="68" y="53" fill="{t['muted']}" font-size="15" font-weight="700" letter-spacing="3">ZENGKS / DESIGN · BUILD · REFINE</text>
<text x="44" y="145" fill="{t['text']}" font-size="74" font-weight="700" letter-spacing="-3">Steven Zeng<tspan fill="{t['gold']}">.</tspan></text>
<text x="49" y="192" fill="{t['text']}" font-size="24">Full-stack developer</text>
<text x="49" y="227" fill="{t['muted']}" font-size="20">Thoughtful interfaces. Useful software.</text>
<rect x="49" y="252" width="46" height="3" rx="1.5" fill="{t['gold']}"/>
<text x="49" y="305" fill="{t['muted']}" font-size="15" letter-spacing="1.35">GREATER VANCOUVER, BC, CANADA</text>
<text x="397" y="305" fill="{t['muted']}" font-size="15" letter-spacing="1.35">ENGINEERING × CREATIVITY</text>
</g>
</svg>
"""


def beyond(mode: str) -> str:
    t = THEMES[mode]
    rng = random.Random(1231)
    icon = t["gold"] if mode == "dark" else "#6155aa"
    fw = "".join(
        burst(rng, x, y, r, t["fire"][i], p, d, 125 - y, t["glow"], f"b{i}")
        for i, (x, y, r, p, d) in enumerate([(612, 44, 30, 3.4, .3), (672, 66, 34, 4.1, 1.4),
                                              (560, 72, 22, 3.8, 2.3), (690, 30, 18, 4.6, 3.1)])
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="120" viewBox="0 0 720 120" role="img" aria-labelledby="t">
<title id="t">Beyond code: badminton and conversations about software, design, and useful tools.</title>
<style>{BASE_CSS}</style>
<defs><clipPath id="card"><rect x=".6" y=".6" width="718.8" height="119" rx="16"/></clipPath>{glows(t, 'b')}</defs>
<rect x=".6" y=".6" width="718.8" height="119" rx="16" fill="{t['card']}" stroke="{t['card_stroke']}"/>
<g clip-path="url(#card)">{confetti(rng, t, 12, 520, 715, 120)}{fw}</g>
<g transform="translate(36 20)" fill="none" stroke="{icon}" stroke-width="2" stroke-linecap="round"><ellipse cx="27" cy="23" rx="17" ry="22" transform="rotate(30 27 23)"/><path d="m18 43-17 28m9-16 7 4M15 11l22 23M12 18l23 23M19 5l23 23M16 35 36 7M12 28 30 2"/><path d="m50 21 16-4 3 14-8 7Z"/><path d="m53 21 11 13m-6-15 8 13"/></g>
<g font-family="{FONT}">
<text x="135" y="34" fill="{icon}" font-size="10" font-weight="700" letter-spacing="1.6">BEYOND THE KEYBOARD</text>
<text x="135" y="62" fill="{t['text']}" font-size="21" font-weight="700">Badminton. Design. Good conversations.</text>
<text x="135" y="89" fill="{t['muted']}" font-size="13">Software, useful tools, and a little time on the court.</text>
</g>
</svg>
"""


def divider(mode: str) -> str:
    t = THEMES[mode]
    rng = random.Random(101)
    css = BASE_CSS + """
.fuse{animation:fuse 3.6s ease-in infinite both}
.fuse.r{animation-name:fuser}
@keyframes fuse{0%{transform:translateX(0);opacity:0}8%{opacity:1}30%,100%{transform:translateX(260px);opacity:0}}
@keyframes fuser{0%{transform:translateX(0);opacity:0}8%{opacity:1}30%,100%{transform:translateX(-260px);opacity:0}}
"""
    fw = "".join(
        burst(rng, x, 25, r, t["fire"][i], 3.6, d, 0, t["glow"], f"b{i}")
        for i, (x, r, d) in enumerate([(372, 17, 0), (430, 22, .25), (490, 18, .5), (548, 14, .75)])
    )
    spark = f'<circle r="2.6" fill="{t["fire"][0]}"/><circle r="6" fill="{t["fire"][0]}" opacity=".3"/>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="51" viewBox="0 0 860 51" aria-hidden="true">
<style>{css}</style>
<defs>{glows(t, 'b')}</defs>
<path d="M14 25h300m232 0h300" stroke="{t['line']}" stroke-width="1.1" opacity=".67"/>
<path d="M162 25h112m312 0h112" stroke="{t['line_accent']}" stroke-width="1.55" opacity=".7" stroke-linecap="round"/>
<g transform="translate(54 25)"><g class="fuse">{spark}</g></g>
<g transform="translate(806 25)"><g class="fuse r">{spark}</g></g>
{fw}
{sparkles(rng, t, [(300, 25, 6), (560, 25, 6)])}
</svg>
"""


def main() -> None:
    for mode in THEMES:
        for name, build in (("banner", banner), ("beyond", beyond), ("divider", divider)):
            path = OUT / f"{name}-{mode}.svg"
            path.write_text(build(mode), encoding="utf-8")
            print(f"wrote {path.relative_to(OUT.parent.parent)} ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
