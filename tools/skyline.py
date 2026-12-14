"""Generate Xmon4U's skyline from GitHub contributionCalendar weeks on stdin."""
import json
from datetime import date, timedelta
from math import sqrt
from pathlib import Path
from random import Random
import sys
from xml.etree import ElementTree

ASSETS = Path(__file__).resolve().parents[1] / "assets"
WEEKS = 16


def days_from_calendar(weeks):
    days = {}
    for week in weeks:
        for item in week["contributionDays"]:
            day = date.fromisoformat(item["date"])
            count = item["contributionCount"]
            if type(count) is not int or count < 0 or day in days:
                raise ValueError("Invalid GitHub calendar entry")
            days[day] = count
    end = max(days)
    start = end - timedelta(days=(end.weekday() + 1) % 7 + 7 * (WEEKS - 1))
    if start not in days or (end - min(days)).days + 1 != len(days):
        raise ValueError("Incomplete calendar. Keeping the existing artwork.")
    return start, {d: days[d] for d in sorted(days) if d >= start}


def pos(week, day):
    return 66 + 61 * week + 45 * day, 272 - 7 * week + 17 * day


def poly(points, color, extra=""):
    pts = " ".join(f"{x:g},{y:g}" for x, y in points)
    return f'<polygon points="{pts}" fill="{color}" {extra}/>'


def tower(x, y, n, day, week):
    # Compress tall peaks so one unusually busy day cannot hide its neighbours.
    clearance = 146 if x < 490 else 38
    height = min(154, int(y) - clearance, round(12 + 20 * sqrt(n)))
    top, left, right = (("#ffce98", "#c06665", "#713e67") if n >= 15 else
                        ("#a4f7e3", "#389ea9", "#205683") if n >= 4 else
                        ("#cabaff", "#8067c4", "#514883"))
    roof = [(x-41, y-4), (x+6, y-9.5), (x+41, y+4), (x-6, y+9.5)]
    a, b, c, d = roof
    up = [(u, v-height) for u, v in roof]
    parts = [f'<g class="tower" style="animation-delay:{week * 0.075:.3f}s"><title>{day} · {n}</title>',
             poly([a, d, up[3], up[0]], left),
             poly([d, c, up[2], up[3]], right), poly(up, top)]
    rng = Random(day.toordinal())
    for row in range(9, height-4, 10):
        for col in range(4):
            if rng.random() > .38:
                u, v = x - 36 + col * 8, y - 2 - row + col * 3.05
                parts.append(f'<path d="M{u} {v:.1f}l4 1.55" stroke="#fff0bb" stroke-width="4"/>')
            if rng.random() > .63:
                u, v = x + 1 + col * 10, y + 8.8 - row - col * 1.16
                parts.append(f'<path d="M{u} {v:.1f}l5 -.57" stroke="#aaffee" stroke-width="3"/>')
    if n >= 15:
        parts.append(f'<path d="M{x} {y-height}v-15" stroke="#ffe3ad" stroke-width="2"/>'
                     f'<circle class="beacon" cx="{x}" cy="{y-height-15}" r="3.5" fill="#fff"/>')
    return "".join(parts) + "</g>"


def draw(start, days, animate):
    active = sum(n > 0 for n in days.values())
    total = sum(days.values())
    end = max(days)
    span = f"{start:%b %Y} – {end:%b %Y}" if start.year != end.year else f"{start:%b} – {end:%b %Y}"
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="500" viewBox="0 0 1440 500" role="img" aria-labelledby="title desc">
<title id="title">Contribution skyline · {span}</title>
<desc id="desc">{total} contributions on {active} active days in 16 calendar weeks. Each tower represents a day. Height increases with the square root of the daily count.</desc>
<defs>
<clipPath id="frame"><rect width="1440" height="500" rx="26"/></clipPath>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0e1735"/><stop offset=".26" stop-color="#2d3064"/><stop offset=".53" stop-color="#714974"/><stop offset=".66" stop-color="#e28278"/><stop offset=".83" stop-color="#271e48"/><stop offset="1" stop-color="#13152f"/></linearGradient>
<linearGradient id="front" x2=".8" y2=".35"><stop stop-color="#252859"/><stop offset="1" stop-color="#111832"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#ffb499" stop-opacity=".42"/><stop offset="1" stop-color="#ff7a99" stop-opacity="0"/></radialGradient>
</defs>''']
    if animate:
        parts.append('''<style>
@media (prefers-reduced-motion:no-preference) {
  .tower{animation:arrive .60s cubic-bezier(.23,.78,.2,1) both}
  @keyframes arrive{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
  .train{animation:ride 4.65s cubic-bezier(.15,.43,.35,1) both}
  @keyframes ride{from{transform:translateX(730px)}to{transform:translateX(0)}}
  .beacon{animation:pulse 1.25s 1.8s 2}
  @keyframes pulse{50%{opacity:.25}}
}
</style>''')
    parts.append('''<g clip-path="url(#frame)" font-family="Segoe UI,Arial,sans-serif">
<rect width="1440" height="500" fill="url(#sky)"/><ellipse cx="1180" cy="273" rx="550" ry="240" fill="url(#glow)"/>''')
    rng = Random(720)
    for _ in range(140):
        x,y = rng.randrange(1440),rng.randrange(214)
        if x < 560 and y < 135 or 1240 < x < 1360 and y < 130:
            continue
        parts.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice([1,1,1.5,2])}" fill="#ebecff" opacity="{rng.choice([.4,.7,.9])}"/>')
    parts.append('''<path d="M1322 32a46 46 0 1 0 24 78 51 51 0 0 1-24-78" fill="#ffe0ad"/>
<path d="M0 288L142 215 194 231 282 192 423 249 563 188 686 219 785 232 1002 172 1087 191 1200 145 1324 188 1440 131V500H0" fill="#4a416c"/>
<path d="M0 264L79 245 119 252 229 232 398 294 602 238 739 267 864 193 994 238 1176 184 1239 193 1406 148 1440 169V500H0" fill="#36315a"/>
<path d="M0 224Q130 198 309 220Q199 221 0 250M1393 112L1440 102V112L1223 133Z" fill="#ffc0ab" opacity=".21"/>''')
    for i in range(0,1440,19):
        y=rng.randrange(215,310)
        parts.append(f'<rect x="{i}" y="{y}" width="21" height="170" fill="{rng.choice(["#20274d","#282951","#2c2a57"])}"/>')
        for j in range(3):
            parts.append(f'<rect x="{i+5+8*rng.randrange(2)}" y="{y+6+9*rng.randrange(10)}" width="4" height="4" fill="{rng.choice(["#e69785","#a197c7","#8db4df"])}"/>')
    parts.append('''<path fill="#111730" d="M0 340L1440 252V500H0Z"/>
<text x="48" y="66" fill="#fff6ee" font-size="43" font-weight="700" letter-spacing="-1.5">Contribution skyline</text>''')
    parts.append(f'<text x="50" y="110" font-size="26" fill="#decde6">{span}   ·   {WEEKS} weeks</text>')
    parts.append(poly([pos(0,0),pos(16,0),pos(16,7),pos(0,7)],"#10132c"))
    parts.append(poly([pos(0,7),pos(16,7),(1357,322), (381,434)], "url(#front)"))
    parts.append(poly([pos(0,0),pos(0,7),(381,434),(66,315)], "#151936"))
    parts.append('<path d="M66 315l315 119 976-112" fill="none" stroke="#646398" stroke-width="2"/>')
    buildings=[]
    for w in range(WEEKS):
        for d in range(7):
            day=start+timedelta(days=w*7+d)
            x,y=pos(w+.5,d+.5)
            rhombus=[pos(w+.07,d+.07),pos(w+.93,d+.07),pos(w+.93,d+.93),pos(w+.07,d+.93)]
            parts.append(poly(rhombus,"#343c63"))
            if n:=days.get(day):
                buildings.append((y,tower(x,y,n,day,w)))
    parts.extend(t for _,t in sorted(buildings))
    # A commuter train on a single straight stretch of elevated rail.
    parts.append('''<g transform="translate(0 436) rotate(-3.6)">
<path d="M0 0H1480" stroke="#080e27" stroke-width="13"/>
<path d="M0 -4H1480" stroke="#bea2ce" stroke-width="2"/>
<path d="M0 1H1480" stroke="#66679b" stroke-width="4" stroke-dasharray="5 17"/>
<g transform="translate(770 0)"><g class="train">''')
    for i in range(3):
        parts.append(f'<g transform="translate({i*107} 0)">'
                     '<rect x="0" y="-38" width="103" height="31" rx="6" fill="#e8dccf"/>'
                     '<path d="M0 -15H103" stroke="#f38a61" stroke-width="5"/>'
                     '<path d="M6 -27H101" stroke="#303954" stroke-width="11" stroke-dasharray="13 5"/>'
                     '<path d="M25 -27h12m25 0h11" stroke="#ffd38c" stroke-width="8"/>'
                     '<path d="M10 -7h15m52 0h15" stroke="#070d23" stroke-width="5"/></g>')
    parts.append('</g></g></g>')
    parts.append(f'''<text x="48" y="477" fill="#b4f4e6" font-size="25" font-weight="600">{total:,} contributions  ·  {active} active days</text>
<text x="1392" y="477" text-anchor="end" font-size="24" fill="#caccdf">One tower per active day</text>
</g></svg>''')
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    start, days = days_from_calendar(json.load(sys.stdin))
    for animate, name in [(False, "skyline-still.svg"), (True, "skyline.svg")]:
        image = draw(start,days,animate)
        ElementTree.fromstring(image)
        (ASSETS/name).write_text(image, encoding="utf-8", newline="\n")
    print(f"{start} through {max(days)}: {sum(days.values())} contributions, {len(days)} days")
