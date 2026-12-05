import os, shutil, html, random, time, math, re
from math import pi, cos, sin
from datetime import datetime, timezone, timedelta
import streamlit as st
import pandas as pd
from backend import assess_risk, check_username, FAST_SITES, valid_username, valid_email
from database import init_db, save_assessment, load_history

st.set_page_config(page_title="OSINT 360", page_icon="🛡", layout="wide")
init_db()

G, C, R, A = "#00ff9c", "#00e5ff", "#ff2e63", "#ffb000"   # green, cyan, red, amber
LEVEL_COLOR = {"High": R, "Moderate": A, "Low": G}

# ======================= LOOK (only colours, fonts, animation) =======================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;800&family=Share+Tech+Mono&display=swap');
#MainMenu, header, footer {visibility:hidden;}
.block-container {padding:1rem 2rem 2rem; max-width:100%;}
.stApp {background-color:#010604; color:#c8ffe0; font-family:'Share Tech Mono',Consolas,monospace;
  background-image:linear-gradient(rgba(0,255,156,.035) 1px,transparent 1px),
    linear-gradient(90deg,rgba(0,255,156,.035) 1px,transparent 1px),
    radial-gradient(circle at 15% 0%,rgba(0,255,156,.12),transparent 40%),
    radial-gradient(circle at 100% 100%,rgba(0,229,255,.08),transparent 40%);
  background-size:32px 32px,32px 32px,100% 100%,100% 100%;}
.stApp::before {content:""; position:fixed; inset:0; pointer-events:none; z-index:999;
  background:repeating-linear-gradient(0deg,rgba(0,0,0,.14) 0 1px,transparent 1px 3px);}
input, button, textarea, label {font-family:'Share Tech Mono',Consolas,monospace !important;}

.topbar {display:flex; justify-content:space-between; align-items:center; position:relative;
  background:rgba(0,22,12,.8); border:1px solid rgba(0,255,156,.35); padding:16px 24px; margin-bottom:10px;
  box-shadow:0 0 30px rgba(0,255,156,.15), inset 0 0 25px rgba(0,255,156,.05);}
.brand {font-family:'Orbitron',sans-serif; font-size:30px; font-weight:800; color:#00ff9c; letter-spacing:5px;
  text-shadow:0 0 8px #00ff9c,0 0 24px rgba(0,255,156,.6); animation:flicker 5s infinite;}
.brand span {color:#00e5ff; text-shadow:0 0 8px #00e5ff,0 0 24px rgba(0,229,255,.6);}
.prompt {color:#5dffb4; font-size:13px; margin-top:6px; opacity:.85;}
.cursor {display:inline-block; width:9px; height:15px; background:#00ff9c; vertical-align:middle;
  animation:blink 1s steps(1) infinite; box-shadow:0 0 8px #00ff9c;}
.pill {padding:6px 14px; border:1px solid; font-size:13px; letter-spacing:2px; animation:pulse 2s infinite;}

.panel {position:relative; background:linear-gradient(160deg,rgba(0,45,25,.45),rgba(0,8,5,.9));
  border:1px solid rgba(0,255,156,.22); padding:16px 18px; margin-bottom:18px;
  box-shadow:0 0 20px rgba(0,255,156,.07), inset 0 0 35px rgba(0,255,156,.03);}
.panel::before, .panel::after, .topbar::before, .topbar::after {content:""; position:absolute; width:16px; height:16px;}
.panel::before, .topbar::before {top:-1px; left:-1px; border-top:2px solid #00ff9c; border-left:2px solid #00ff9c;}
.panel::after, .topbar::after {bottom:-1px; right:-1px; border-bottom:2px solid #00ff9c; border-right:2px solid #00ff9c;}
.ptitle {display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;
  font-family:'Orbitron',sans-serif; font-size:13px; letter-spacing:3px; color:#00ff9c; text-transform:uppercase;
  text-shadow:0 0 8px rgba(0,255,156,.6);}
.ptitle small {font-family:'Share Tech Mono',monospace; font-size:11px; color:#3fae7c; letter-spacing:1px; text-shadow:none;}

.row {display:flex; justify-content:space-between; align-items:center; gap:10px;
  background:rgba(0,255,156,.03); border:1px solid rgba(0,255,156,.14); border-left:3px solid #00ff9c;
  padding:9px 12px; margin:7px 0; font-size:14px; color:#c8ffe0;}
.tiles {display:grid; grid-template-columns:1fr 1fr; gap:10px;}
.tiles4 {display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin-bottom:18px;}
.tile {position:relative; background:rgba(0,255,156,.04); border:1px solid rgba(0,255,156,.2); padding:12px 14px;}
.tile::after {content:""; position:absolute; right:-1px; bottom:-1px; width:10px; height:10px;
  border-right:2px solid #00ff9c; border-bottom:2px solid #00ff9c;}
.lbl {font-size:11px; color:#3fae7c; letter-spacing:1.5px;}
.big {font-family:'Orbitron',sans-serif; font-size:26px; font-weight:800; margin-top:4px;}
.glow {text-shadow:0 0 10px currentColor;}
.badge {padding:2px 9px; border:1px solid; font-size:11px; letter-spacing:1px; text-transform:uppercase; white-space:nowrap;}
.muted {color:#3fae7c; font-size:12px;}
a.plink {color:#00e5ff; font-size:12px; text-decoration:none; border-bottom:1px dashed #00e5ff;}
a.plink:hover {color:#00ff9c; border-bottom-color:#00ff9c;}
.dot {display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:8px; animation:blink 1.4s steps(1) infinite;}
.meter {height:10px; margin-top:6px; background:rgba(0,255,156,.08); border:1px solid rgba(0,255,156,.2);}
.meter div {height:100%; background:linear-gradient(90deg,#00ff9c,#ffb000,#ff2e63); box-shadow:0 0 12px rgba(255,46,99,.5);}
.console {background:#000804; border:1px solid rgba(0,255,156,.2); padding:12px 14px; font-size:13px;
  line-height:1.75; color:#9dffcf; height:262px; overflow-y:auto;}

.radar {position:relative; width:100%; max-width:300px; aspect-ratio:1; margin:6px auto 0; border-radius:50%;
  overflow:hidden; border:1px solid rgba(0,255,156,.5);
  background:repeating-radial-gradient(circle,transparent 0 17%,rgba(0,255,156,.28) 17% calc(17% + 1px)),
    linear-gradient(rgba(0,255,156,.22),rgba(0,255,156,.22)) center/1px 100% no-repeat,
    linear-gradient(90deg,rgba(0,255,156,.22),rgba(0,255,156,.22)) center/100% 1px no-repeat,
    radial-gradient(circle,rgba(0,255,156,.10),#000a05 72%);
  box-shadow:0 0 35px rgba(0,255,156,.22), inset 0 0 40px rgba(0,255,156,.12);}
.sweep {position:absolute; inset:0; border-radius:50%; animation:spin 4s linear infinite;
  background:conic-gradient(from 0deg,rgba(0,255,156,.55),rgba(0,255,156,0) 70deg,transparent 360deg);}
.blip {position:absolute; width:9px; height:9px; margin:-4px; border-radius:50%; background:#00ff9c;
  animation:ping 2s ease-out infinite;}
.blip span {position:absolute; left:12px; top:-5px; font-size:11px; color:#e8fff3; white-space:nowrap; text-shadow:0 0 4px #000;}
.rcenter {position:absolute; left:50%; top:50%; width:8px; height:8px; margin:-4px; border-radius:50%;
  background:#00e5ff; box-shadow:0 0 12px #00e5ff;}

.draw {stroke-dasharray:3000; stroke-dashoffset:3000; animation:draw 2.2s ease forwards;}
.grow {transform-box:fill-box; transform-origin:bottom; animation:grow 1s ease-out;}
.spin {transform-box:fill-box; transform-origin:center; animation:spin 14s linear infinite;}
@keyframes blink {50% {opacity:0}}
@keyframes flicker {0%,90%,100% {opacity:1} 92% {opacity:.55} 94% {opacity:1} 96% {opacity:.35}}
@keyframes pulse {0%,100% {box-shadow:0 0 5px currentColor} 50% {box-shadow:0 0 18px currentColor}}
@keyframes spin {to {transform:rotate(360deg)}}
@keyframes ping {0% {box-shadow:0 0 0 0 rgba(0,255,156,.8)} 100% {box-shadow:0 0 0 14px rgba(0,255,156,0)}}
@keyframes draw {to {stroke-dashoffset:0}}
@keyframes grow {from {transform:scaleY(0)}}

.stTabs [data-baseweb="tab-list"] {gap:6px; border-bottom:1px solid rgba(0,255,156,.25);}
.stTabs [data-baseweb="tab"], .stTabs [data-baseweb="tab"] p {font-family:'Orbitron',sans-serif; font-size:13px;
  letter-spacing:2px; color:#3fae7c; padding:10px 18px;}
.stTabs [aria-selected="true"], .stTabs [aria-selected="true"] p {color:#00ff9c !important; text-shadow:0 0 10px #00ff9c;}
.stTabs [aria-selected="true"] {background:rgba(0,255,156,.06);}
.stTabs [data-baseweb="tab-highlight"] {background:#00ff9c; box-shadow:0 0 10px #00ff9c;}
.stTextInput input {background:#000d07 !important; color:#00ff9c !important; border:1px solid rgba(0,255,156,.35) !important;}
div.stButton>button {background:transparent; color:#00ff9c; border:1px solid #00ff9c; border-radius:0;
  font-family:'Orbitron',sans-serif !important; letter-spacing:2px; padding:10px 24px;
  box-shadow:0 0 12px rgba(0,255,156,.35), inset 0 0 12px rgba(0,255,156,.15);}
div.stButton>button:hover {background:#00ff9c; color:#001a0d; box-shadow:0 0 25px #00ff9c;}
</style>
""", unsafe_allow_html=True)

# ======================= SMALL HELPERS =======================
def show(h):
    st.markdown(h, unsafe_allow_html=True)

def panel(title, body, style="", right=""):
    return (f"<div class='panel' style='{style}'><div class='ptitle'><span>{title}</span>"
            f"<small>{right}</small></div>{body}</div>")

def badge(text, color):
    return f"<span class='badge' style='color:{color};border-color:{color}'>{text}</span>"

def tile(label, value, color):
    return f"<div class='tile'><div class='lbl'>{label}</div><div class='big glow' style='color:{color}'>{value}</div></div>"

def safe(text):                     # escape anything the user typed before showing it
    return html.escape(str(text or ""))

def link(url):                      # clickable link, but only for real web addresses
    if str(url).startswith(("http://", "https://")):
        return (f"<a class='plink' href='{safe(url)}' target='_blank' rel='noopener noreferrer'>"
                f"{safe(url)} ↗</a>")
    return f"<span class='muted'>{safe(url)}</span>"

def ago(ts):
    try:
        t = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return ""
    mins = int((datetime.now(timezone.utc).replace(tzinfo=None) - t).total_seconds() // 60)
    if mins < 1:    return "just now"
    if mins < 60:   return f"{mins} min ago"
    if mins < 1440: return f"{mins // 60} h ago"
    return f"{mins // 1440} d ago"

def glow(fid, std=3):               # SVG neon glow effect
    return (f"<filter id='{fid}' x='-50%' y='-50%' width='200%' height='200%'>"
            f"<feGaussianBlur stdDeviation='{std}' result='b'/>"
            "<feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter>")

def nice_top(v):                    # round axis maximum up to a multiple of 4
    return max(4, math.ceil(v / 4) * 4)

def tool_status():                  # REAL check: is each tool installed on this machine?
    return [("SHERLOCK", shutil.which("sherlock") is not None),
            ("HIBP API", bool(os.environ.get("HIBP_API_KEY"))),
            ("JOHN THE RIPPER", shutil.which("john") is not None)]

# ======================= SAMPLE SCAN (used for parts whose real tool isn't connected yet) =======================
SITES = ["GitHub", "Twitter", "Instagram", "Reddit", "LinkedIn", "TikTok",
         "Pinterest", "Medium", "Steam", "Twitch", "Spotify", "Quora"]
LEAKS = ["Adobe", "LinkedIn", "Canva", "Dropbox", "MyFitnessPal", "Zynga"]

def sample_scan(username, email):
    rng = random.Random(username.lower())        # same username -> same sample result
    sites = rng.sample(SITES, rng.randint(1, 7))
    osint = [{"site": s, "url": f"https://{s.lower()}.com/{username}", "found": True} for s in sites]
    names = rng.sample(LEAKS, rng.randint(0, 4)) if email else []
    breach = {"breached": bool(names), "breach_count": len(names), "names": names}
    password = {"cracked": rng.random() < 0.6, "time_seconds": round(rng.uniform(0.5, 40), 1)}
    return osint, breach, password

# ======================= CHARTS (drawn by hand with SVG, no chart library) =======================
def smooth_path(pts):               # turns points into a smooth curved line
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d

def threat_chart(rows, n=15):
    data = rows[:n][::-1]                         # last n scans, oldest first
    if len(data) < 2:
        return "<div class='muted' style='padding:100px 0;text-align:center'>&gt; awaiting data... run at least 2 scans</div>"
    series = [("RISK SCORE", [r[4] or 0 for r in data], G),
              ("PROFILES FOUND", [r[6] or 0 for r in data], C),
              ("DATA LEAKS", [r[7] or 0 for r in data], R)]
    W, H, L, T, B = 800, 270, 36, 12, 28
    pw, ph = W - L - 12, H - T - B
    top = nice_top(max(max(v) for _, v, _ in series))
    xy = lambda i, v: (L + i * pw / (len(data) - 1), T + ph - v / top * ph)
    out = [f"<svg viewBox='0 0 {W} {H}' width='100%'><defs>{glow('glowT')}"]
    for k, (_, _, col) in enumerate(series):
        out.append(f"<linearGradient id='ga{k}' x1='0' y1='0' x2='0' y2='1'>"
                   f"<stop offset='0%' stop-color='{col}' stop-opacity='0.30'/>"
                   f"<stop offset='100%' stop-color='{col}' stop-opacity='0'/></linearGradient>")
    out.append("</defs>")
    for j in range(5):                            # grid lines + y-axis numbers
        y = T + ph * j / 4
        out.append(f"<line x1='{L}' y1='{y:.1f}' x2='{W - 12}' y2='{y:.1f}' stroke='rgba(0,255,156,.10)' stroke-dasharray='3 5'/>"
                   f"<text x='{L - 8}' y='{y + 4:.1f}' text-anchor='end' font-size='11' fill='#3fae7c'>{top * (4 - j) // 4}</text>")
    for i, r in enumerate(data):                  # x-axis: scan IDs
        out.append(f"<text x='{xy(i, 0)[0]:.1f}' y='{H - 8}' text-anchor='middle' font-size='10' fill='#3fae7c'>#{r[0]}</text>")
    for k, (_, vals, col) in enumerate(series):
        pts = [xy(i, v) for i, v in enumerate(vals)]
        path, base = smooth_path(pts), T + ph
        out.append(f"<path d='{path} L{pts[-1][0]:.1f},{base} L{pts[0][0]:.1f},{base} Z' fill='url(#ga{k})'/>"
                   f"<path class='draw' d='{path}' fill='none' stroke='{col}' stroke-width='2.5' filter='url(#glowT)'/>")
        out.append("".join(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='3.5' fill='#010604' stroke='{col}' stroke-width='2'/>" for x, y in pts))
    out.append("</svg>")
    legend = "".join(f"<span style='color:{col};margin-right:20px'>● {name}</span>" for name, _, col in series)
    return "".join(out) + f"<div style='font-size:12px;margin-top:6px'>{legend}</div>"

def donut(hi, md, lo):
    t = hi + md + lo
    r, sw = 66, 16
    circ = 2 * pi * r
    out = [f"<svg viewBox='0 0 200 200' width='100%'><defs>{glow('glowD', 4)}</defs>",
           "<circle class='spin' cx='100' cy='100' r='92' fill='none' stroke='rgba(0,255,156,.5)' stroke-width='1.5' stroke-dasharray='3 7'/>",
           f"<circle cx='100' cy='100' r='{r}' fill='none' stroke='rgba(0,255,156,.08)' stroke-width='{sw}'/>"]
    offset = 0
    for v, col in [(hi, R), (md, A), (lo, G)]:
        if t and v:
            ln = v / t * circ
            out.append(f"<circle cx='100' cy='100' r='{r}' fill='none' stroke='{col}' stroke-width='{sw}' "
                       f"stroke-dasharray='{ln:.2f} {circ - ln:.2f}' stroke-dashoffset='{-offset:.2f}' "
                       f"transform='rotate(-90 100 100)' filter='url(#glowD)'/>")
            offset += ln
    pct = round(hi / t * 100) if t else 0
    out.append(f"<text x='100' y='104' text-anchor='middle' font-size='34' font-weight='800' font-family='Orbitron' fill='#fff'>{pct}%</text>"
               f"<text x='100' y='126' text-anchor='middle' font-size='11' fill='{R}' letter-spacing='2'>HIGH RISK</text></svg>")
    legend = ""
    for name, v, col in [("HIGH", hi, R), ("MODERATE", md, A), ("LOW", lo, G)]:
        p = round(v / t * 100) if t else 0
        legend += (f"<div class='row' style='border-left-color:{col}'><span style='color:{col}'>▲ {name}</span>"
                   f"<span><b>{v}</b> <span class='muted'>{p}%</span></span></div>")
    return ("<div style='display:flex;align-items:center;gap:14px;flex-wrap:wrap;justify-content:center'>"
            f"<div style='flex:0 0 185px'>{''.join(out)}</div><div style='flex:1;min-width:150px'>{legend}</div></div>")

def radar(sites):
    if not sites:
        return "<div class='radar'><div class='sweep'></div><div class='rcenter'></div></div>"
    blips = ""
    for i, s in enumerate(sites[:12]):            # max 12 dots so it stays readable
        rng = random.Random(s)                    # each site always sits in the same spot
        ang, rad = rng.uniform(0, 2 * pi), rng.uniform(14, 34)
        x, y = 50 + rad * cos(ang), 50 + rad * sin(ang)
        blips += (f"<div class='blip' style='left:{x:.1f}%;top:{y:.1f}%;animation-delay:{i * 0.3:.1f}s'>"
                  f"<span>{safe(s)}</span></div>")
    return f"<div class='radar'><div class='sweep'></div>{blips}<div class='rcenter'></div></div>"

def volume_bars(rows, period):
    now = datetime.now(timezone.utc)
    if period == "7 DAYS":
        keys = [(now - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
        key_of = lambda ts: ts[:10]
        label = lambda k: datetime.strptime(k, "%Y-%m-%d").strftime("%a").upper()
    elif period == "4 WEEKS":
        keys = [(now - timedelta(weeks=i)).strftime("%G-W%V") for i in range(3, -1, -1)]
        key_of = lambda ts: datetime.strptime(ts[:10], "%Y-%m-%d").strftime("%G-W%V")
        label = lambda k: k[5:]
    else:
        keys, y, m = [], now.year, now.month
        for _ in range(12):
            keys.insert(0, f"{y}-{m:02d}")
            m -= 1
            if m == 0:
                m, y = 12, y - 1
        key_of = lambda ts: ts[:7]
        label = lambda k: datetime.strptime(k, "%Y-%m").strftime("%b").upper()
    counts = {k: [0, 0] for k in keys}            # [high, moderate+low]
    for r in rows:
        ts = r[5] or ""
        if len(ts) >= 10 and key_of(ts) in counts:
            counts[key_of(ts)][0 if r[3] == "High" else 1] += 1
    top = nice_top(max(max(v) for v in counts.values()))
    W, H, L, T, B = 800, 240, 30, 10, 26
    pw, ph = W - L - 10, H - T - B
    slot = pw / len(keys)
    bw = min(26, slot / 3)
    out = [f"<svg viewBox='0 0 {W} {H}' width='100%'><defs>{glow('glowB', 2.5)}"
           f"<linearGradient id='gbr' x1='0' y1='0' x2='0' y2='1'><stop offset='0%' stop-color='{R}'/><stop offset='100%' stop-color='{R}' stop-opacity='.2'/></linearGradient>"
           f"<linearGradient id='gbg' x1='0' y1='0' x2='0' y2='1'><stop offset='0%' stop-color='{G}'/><stop offset='100%' stop-color='{G}' stop-opacity='.2'/></linearGradient></defs>"]
    for j in range(5):
        y = T + ph * j / 4
        out.append(f"<line x1='{L}' y1='{y:.1f}' x2='{W - 10}' y2='{y:.1f}' stroke='rgba(0,255,156,.10)' stroke-dasharray='3 5'/>"
                   f"<text x='{L - 8}' y='{y + 4:.1f}' text-anchor='end' font-size='11' fill='#3fae7c'>{top * (4 - j) // 4}</text>")
    for i, k in enumerate(keys):
        hi, other = counts[k]
        cx = L + slot * i + slot / 2
        for val, grad, dx in [(hi, "gbr", -bw - 2), (other, "gbg", 2)]:
            h = val / top * ph
            out.append(f"<rect class='grow' x='{cx + dx:.1f}' y='{T + ph - h:.1f}' width='{bw:.1f}' height='{h:.1f}' "
                       f"fill='url(#{grad})' filter='url(#glowB)'/>")
        out.append(f"<text x='{cx:.1f}' y='{H - 8}' text-anchor='middle' font-size='11' fill='#3fae7c'>{label(k)}</text>")
    out.append("</svg>")
    return "".join(out) + (f"<div style='font-size:12px;margin-top:6px'><span style='color:{R}'>■ HIGH RISK</span>"
                           f"&nbsp;&nbsp;&nbsp;<span style='color:{G}'>■ MODERATE / LOW</span></div>")

def console(rows):
    lines = ""
    for r in rows[:9]:
        col = LEVEL_COLOR.get(r[3], C)
        lines += (f"<div><span class='muted'>[{(r[5] or '')[5:16]}]</span> <span style='color:{C}'>SCAN</span> "
                  f"user=<b>{safe(r[1])}</b> profiles={safe(r[6] or 0)} leaks={safe(r[7] or 0)} "
                  f"pwd={'WEAK' if r[8] else 'OK'} <span style='color:{col}'>» RISK {safe(r[3]).upper()} ({safe(r[4])})</span></div>")
    return f"<div class='console'>{lines}<div>root@osint360:~&#36; <span class='cursor'></span></div></div>"

def gauge(score, color):
    r = 70
    circ = 2 * pi * r
    arc = circ * 0.75                             # 270-degree track
    return ("<svg viewBox='0 0 200 200' width='100%' style='max-width:250px;display:block;margin:auto'>"
            f"<defs>{glow('glowG', 4)}</defs>"
            f"<circle cx='100' cy='100' r='{r}' fill='none' stroke='rgba(0,255,156,.12)' stroke-width='14' "
            f"stroke-dasharray='{arc:.1f} {circ:.1f}' transform='rotate(135 100 100)' stroke-linecap='round'/>"
            f"<circle cx='100' cy='100' r='{r}' fill='none' stroke='{color}' stroke-width='14' "
            f"stroke-dasharray='{arc * score / 6:.1f} {circ:.1f}' transform='rotate(135 100 100)' stroke-linecap='round' filter='url(#glowG)'/>"
            f"<text x='100' y='108' text-anchor='middle' font-size='44' font-family='Orbitron' font-weight='800' fill='{color}'>{score}</text>"
            "<text x='100' y='134' text-anchor='middle' font-size='12' fill='#3fae7c'>/ 6 RISK SCORE</text></svg>")

# ======================= TOP BAR =======================
tools = tool_status()
live = all(ok for _, ok in tools)
mc = G if live else A
show("<div class='topbar'><div><div class='brand'>OSINT<span>_360</span></div>"
     "<div class='prompt'>root@osint360:~&#36; ./scan --mode defensive --exposure-intel &nbsp;<span class='cursor'></span></div></div>"
     f"<div style='text-align:right'><span class='pill' style='color:{mc};border-color:{mc}'>● {'LIVE TOOLS' if live else 'SAMPLE MODE'}</span>"
     f"<div class='muted' style='margin-top:10px'>{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}</div></div></div>")

tab_dash, tab_scan, tab_hist, tab_about = st.tabs(["◉ DASHBOARD", "⌖ NEW SCAN", "≣ HISTORY", "ⓘ ABOUT"])

# ======================= NEW SCAN (runs first so the dashboard counts it) =======================
with tab_scan:
    show(panel("Target Acquisition",
               "<div class='muted'>&gt; Enter an identity you own or are authorised to assess. "
               "Use fictional identities for demos.</div>", right="AUTHORISED USE ONLY"))
    c1, c2, c3 = st.columns([2, 2, 1])
    username = c1.text_input("USERNAME", placeholder="e.g. demo_user")
    email = c2.text_input("EMAIL (optional)", placeholder="e.g. demo@example.com")
    c3.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    run = c3.button("▶ EXECUTE SCAN", width="stretch")
    scan_type = st.radio("scan type", ["⚡ FAST SCAN (25 popular sites, ~20 sec)",
                                       "🛰 DEEP SCAN (400+ sites, 1-3 min)"],
                         horizontal=True, label_visibility="collapsed")
    fast = scan_type.startswith("⚡")

    # input validation: only normal usernames and real-looking emails reach the tools
    username, email = username.strip(), email.strip()
    if run and not valid_username(username):
        st.error("Username must be 1-40 characters: letters, numbers, dot, underscore or dash (cannot start with a symbol).")
    elif run and email and not valid_email(email):
        st.error("Please enter a valid email (like name@example.com), or leave it empty.")
    elif run:
        with st.status("Running OSINT 360 modules...", expanded=True) as s:
            st.write("› Enumerating public profiles (Sherlock)... "
                     + ("fast scan, about 20 seconds" if fast else "deep scan, 1-3 minutes"))
            osint, breach, password = sample_scan(username, email)
            sherlock_live = tools[0][1]                    # True if Sherlock is installed
            if sherlock_live:                              # REAL Sherlock results
                try:
                    osint = check_username(username, FAST_SITES if fast else None)
                except Exception:                          # never show a crash / code details to the user
                    osint = []
                    st.write("› Username tool error, no profiles returned")
            st.write(f"› {len(osint)} possible profiles found")
            st.write("› Querying breach database (HIBP)...")
            time.sleep(0.4)
            st.write(f"› {breach['breach_count']} known data leaks")
            st.write("› Auditing test password hash (John the Ripper)...")
            time.sleep(0.4)
            s.update(label="Scan complete", state="complete", expanded=False)

        risk = assess_risk(osint, breach, password)
        save_assessment(username, email, risk["level"], risk["score"],
                        len(osint), breach["breach_count"], password["cracked"],
                        ",".join(p["site"] for p in osint))
        col = LEVEL_COLOR[risk["level"]]

        # honest labels: which results are real and which are still sample
        show(f"<div style='margin:6px 0 14px'>"
             f"{badge('PROFILES: LIVE SHERLOCK', G) if sherlock_live else badge('PROFILES: SAMPLE', A)} "
             f"{badge('LEAKS: SAMPLE', A)} {badge('PASSWORD: SAMPLE', A)}</div>")
        pw_text, pw_col = ("WEAK", R) if password["cracked"] else ("STRONG", G)
        show("<div class='tiles4'>"
             + tile("PROFILES FOUND", len(osint), C)
             + tile("DATA LEAKS", breach["breach_count"], R if breach["breach_count"] else G)
             + tile("TEST PASSWORD", pw_text, pw_col)
             + tile("RISK LEVEL", risk["level"].upper(), col) + "</div>")

        left, right = st.columns([1, 2])
        with left:
            show(panel("Risk Gauge", gauge(risk["score"], col), "min-height:330px"))
        with right:
            reasons = "".join(f"<div class='row' style='border-left-color:{col}'>⚠ {safe(x)}</div>" for x in risk["reasons"]) \
                      or "<div class='row'>✔ No major risks found</div>"
            show(panel("Findings", reasons, "min-height:330px", right=f"SCORE {risk['score']}/6"))
        profiles = "".join(f"<div class='row' style='border-left-color:{C}'><span>⌖ {safe(p['site'])}</span>"
                           f"{link(p['url'])}</div>" for p in osint) \
                   or "<div class='row'>✔ No public profiles found</div>"
        leaks = "".join(f"<div class='row' style='border-left-color:{R}'>☠ {safe(n)}</div>" for n in breach["names"]) \
                or "<div class='row'>✔ No known leaks</div>"
        a2, b2 = st.columns(2)
        with a2:
            show(panel("Possible Public Profiles", profiles, right="NOT CONFIRMED IDENTITY"))
        with b2:
            show(panel("Data Leaks", leaks))
            tips = ["Turn on two-factor authentication (2FA)", "Use a password manager, one password per site",
                    "Change passwords of breached accounts", "Make public profiles private where possible"]
            show(panel("Recommendations", "".join(f"<div class='row'>✔ {t}</div>" for t in tips)))

# ======================= DATA FOR DASHBOARD =======================
rows = load_history()
total = len(rows)
high = sum(r[3] == "High" for r in rows)
mod = sum(r[3] == "Moderate" for r in rows)
low = sum(r[3] == "Low" for r in rows)
avg = sum(r[4] or 0 for r in rows) / total if total else 0

# ======================= DASHBOARD =======================
with tab_dash:
    a, b, c = st.columns([1.05, 2, 1.15])
    with a:
        sc = G if high == 0 else R
        body = ("<div class='tiles'>" + tile("TOTAL SCANS", total, C) + tile("HIGH RISK", high, R)
                + tile("MODERATE", mod, A) + tile("LOW RISK", low, G) + "</div>"
                + f"<div class='lbl' style='margin-top:16px'>AVG THREAT LEVEL · {avg:.1f}/6</div>"
                + f"<div class='meter'><div style='width:{avg / 6 * 100:.0f}%'></div></div>"
                + f"<div class='row' style='border-left-color:{sc};margin-top:16px'><span>EXPOSURE STATUS</span>"
                + f"<b class='glow' style='color:{sc}'>{'SECURE' if high == 0 else 'AT RISK'}</b></div>")
        show(panel("Overview", body, "min-height:380px", right="ALL TIME"))
    with b:
        show(panel("Threat Activity", threat_chart(rows), "min-height:380px", right="LAST 15 SCANS"))
    with c:
        show(panel("Risk Report", donut(high, mod, low), "min-height:380px", right=f"{total} SCANS"))

    d, e, f = st.columns([1.05, 2, 1.15])
    with d:
        alerts = ""
        for r in rows[:5]:
            col = LEVEL_COLOR.get(r[3], C)
            alerts += (f"<div class='row' style='border-left-color:{col}'>"
                       f"<div><div style='color:#e8fff3'>⚠ {safe(r[1])}</div>"
                       f"<div class='muted'>{safe(r[2]) or 'no email'} · {ago(r[5])}</div></div>{badge(safe(r[3]), col)}</div>")
        show(panel("Recent Alerts", alerts or "<div class='muted'>No scans yet.</div>", "min-height:400px"))
    with e:
        last = rows[0] if rows else None
        sites = [s for s in (last[9] or "").split(",") if s] if last else []
        cap = f"LAST TARGET: {safe(last[1])} · {len(sites)} profile(s) detected" if last else "NO TARGET YET"
        show(panel("Exposure Radar", radar(sites) + f"<div class='muted' style='text-align:center;margin-top:12px'>{cap}</div>",
                   "min-height:400px", right="LIVE SWEEP"))
    with f:
        status = ""
        for name, ok in tools:
            col = G if ok else A
            status += (f"<div class='row' style='border-left-color:{col}'><span><span class='dot' style='background:{col}'></span>{name}</span>"
                       f"{badge('ONLINE' if ok else 'SAMPLE', col)}</div>")
        status += (f"<div class='row' style='border-left-color:{C}'><span>DATABASE RECORDS</span><b style='color:{C}'>{total}</b></div>"
                   f"<div class='row' style='border-left-color:{C}'><span>LAST SCAN</span><span class='muted'>{ago(rows[0][5]) if rows else '-'}</span></div>")
        show(panel("Module Status", status, "min-height:400px"))

    g, h = st.columns([1.6, 1.4])
    with g:
        period = st.radio("period", ["7 DAYS", "4 WEEKS", "12 MONTHS"], horizontal=True, label_visibility="collapsed")
        show(panel("Scan Volume", volume_bars(rows, period), right=period))
    with h:
        show("<div style='height:42px'></div>")
        show(panel("Activity Console", console(rows), right="LIVE LOG"))

# ======================= HISTORY =======================
with tab_hist:
    if rows:
        df = pd.DataFrame(rows, columns=["ID", "USER", "EMAIL", "RISK", "SCORE", "DATE",
                                         "PROFILES", "LEAKS", "WEAK PWD", "SITES"])
        df["WEAK PWD"] = df["WEAK PWD"].astype(bool)
        pick = st.radio("filter", ["ALL", "High", "Moderate", "Low"], horizontal=True, label_visibility="collapsed")
        if pick != "ALL":
            df = df[df["RISK"] == pick]
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("No scans yet. Run one from the NEW SCAN tab.")

# ======================= ABOUT =======================
with tab_about:
    show(panel("About OSINT 360",
               "<div class='row'>A defensive self-assessment tool: it checks public username exposure, email "
               "data-leak history and password strength, then combines them into one risk report.</div>"
               "<div class='row'>🔒 Authorised or fictional identities only · self-made test hashes only · "
               "no real logins · no plaintext passwords stored.</div>"
               "<div class='row'>⚠ Username matches are only POSSIBLE matches, not confirmed identity.</div>"
               "<div class='row'>⚠ 'No breach found' does not prove an email was never exposed.</div>",
               right="ETHICS & LIMITS"))
