import os
import json
import urllib.request
from PIL import Image, ImageEnhance

BASE = r"c:\Users\HP\OneDrive\Documents\Programming Stuff\portofolio\Projects\sudeepbhandari222"
ASSETS = os.path.join(BASE, "assets")
os.makedirs(ASSETS, exist_ok=True)
PFP_PATH = os.path.join(ASSETS, "pfp.png")

REPOS = 4
STARS = 1
CONTRIBUTIONS = 39
FOLLOWERS = 0

# Try fetching live stats if online
try:
    req = urllib.request.Request("https://api.github.com/users/sudeepbhandari222", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=5) as r:
        u = json.loads(r.read().decode())
        REPOS = u.get("public_repos", REPOS)
        FOLLOWERS = u.get("followers", FOLLOWERS)
    req2 = urllib.request.Request("https://api.github.com/users/sudeepbhandari222/repos?per_page=100", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req2, timeout=5) as r:
        repos_data = json.loads(r.read().decode())
        STARS = sum(x.get("stargazers_count", 0) for x in repos_data)
    req3 = urllib.request.Request("https://github-contributions-api.jogruber.de/v4/sudeepbhandari222?y=last", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req3, timeout=5) as r:
        c_data = json.loads(r.read().decode())
        CONTRIBUTIONS = c_data.get("total", {}).get("lastYear", CONTRIBUTIONS)
        CONTRIB_DAYS = c_data.get("contributions", [])[-210:]  # last 30 weeks (30x7)
except Exception:
    CONTRIB_DAYS = []

CARD_DEFS = """  <defs>
    <linearGradient id="cardBg" x1="0" y1="0" x2="1000" y2="500" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#070b14" />
      <stop offset="50%" stop-color="#0c1322" />
      <stop offset="100%" stop-color="#070a12" />
    </linearGradient>
    <radialGradient id="amberGlow" cx="72%" cy="46%" r="44%">
      <stop offset="0%" stop-color="#facc15" stop-opacity="0.11" />
      <stop offset="45%" stop-color="#38bdf8" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#070b14" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="cyanGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.14" />
      <stop offset="100%" stop-color="#070b14" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="scan" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0" />
      <stop offset="50%" stop-color="#93c5fd" stop-opacity="0.65" />
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0" />
    </linearGradient>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="0.8" fill="#94a3b8" fill-opacity="0.12" />
    </pattern>
  </defs>"""

# 1. HERO.SVG with high-detail ASCII art silhouette from assets/pfp.png
def build_hero():
    ascii_rows = []
    ascii_chars = " .:-=+*#%W@"
    if os.path.exists(PFP_PATH):
        cols, rows = 84, 52
        im = Image.open(PFP_PATH).convert("L")
        im = ImageEnhance.Contrast(im).enhance(1.3)
        im = im.resize((cols, rows), Image.Resampling.LANCZOS)
        px = im.load()

        cx_center, cy_center = 720, 200
        dx_step = 3.35
        dy_step = 5.45
        start_x = cx_center - (cols * dx_step) / 2
        start_y = cy_center - (rows * dy_step) / 2 + 4

        for y in range(rows):
            ny = (y - (rows - 1) / 2) / ((rows - 1) / 2)
            row_spans = []
            cur_col = None
            cur_buf = []

            def flush_buf():
                if cur_buf:
                    txt = "".join(cur_buf)
                    if txt.strip():
                        row_spans.append(f'<tspan fill="{cur_col}">{txt}</tspan>')
                    else:
                        row_spans.append(txt)

            for x in range(cols):
                nx = (x - (cols - 1) / 2) / ((cols - 1) / 2)
                dist = (nx * nx + ny * ny) ** 0.5
                v = px[x, y]
                if dist > 0.94 or v < 22:
                    ch = " "
                    col = "#000000"
                else:
                    # Fade brightness smoothly near circular radar edge
                    edge_fade = max(0.0, 1.0 - max(0.0, dist - 0.74) / 0.20)
                    ve = int(v * edge_fade)
                    if ve < 18:
                        ch = " "
                        col = "#000000"
                    else:
                        idx = min(len(ascii_chars) - 1, int((ve / 255.0) * (len(ascii_chars) - 1)))
                        ch = ascii_chars[idx]
                        if ve > 195:
                            col = "#f8fafc"
                        elif ve > 135:
                            col = "#fde68a" if (x + y) % 7 == 0 else "#cbd5e1"
                        elif ve > 75:
                            col = "#38bdf8" if (x * 3 + y) % 9 == 0 else "#94a3b8"
                        else:
                            col = "#475569"

                if col != cur_col:
                    flush_buf()
                    cur_col = col
                    cur_buf = [ch]
                else:
                    cur_buf.append(ch)
            flush_buf()

            line_content = "".join(row_spans)
            if line_content.strip():
                gy = start_y + y * dy_step
                # Subtle breathing opacity on alternating rows
                anim = ""
                if y % 6 == 0:
                    anim = f'<animate attributeName="opacity" values="0.95;0.72;0.95" dur="{2.8 + (y % 5)*0.4:.1f}s" repeatCount="indefinite" />'
                ascii_rows.append(
                    f'<text x="{start_x:.1f}" y="{gy:.1f}" xml:space="preserve" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="5.6" letter-spacing="0.2">{line_content}{anim}</text>'
                )

    dot_matrix = "\n    ".join(ascii_rows)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500" width="1000" height="500" fill="none">
{CARD_DEFS}
  <rect width="1000" height="500" rx="18" fill="url(#cardBg)" />
  <rect width="1000" height="500" rx="18" fill="url(#dots)" />
  <rect width="1000" height="500" rx="18" fill="url(#amberGlow)" />
  <rect x="0.75" y="0.75" width="998.5" height="498.5" rx="17.25" stroke="#334155" stroke-opacity="0.7" />

  <!-- Top Bar -->
  <text x="44" y="44" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" letter-spacing="2.2">LIVING IDENTITY  ·  SUDEEPBHANDARI222</text>
  <g transform="translate(812 29)">
    <rect width="144" height="22" rx="11" fill="#0f172a" stroke="#334155" />
    <circle cx="14" cy="11" r="3.5" fill="#38bdf8">
      <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite" />
    </circle>
    <text x="26" y="14.5" fill="#cbd5e1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1">@sudeepbhandari222</text>
  </g>

  <!-- Left Identity -->
  <text x="44" y="114" fill="#60a5fa" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" letter-spacing="2">HELLO, WORLD. I'M</text>
  <text x="44" y="176" fill="#f8fafc" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif" font-weight="800" font-size="60" letter-spacing="-1.5">Sudeep</text>
  <text x="44" y="238" fill="#f8fafc" font-family="system-ui, -apple-system, 'Segoe UI', sans-serif" font-weight="800" font-size="60" letter-spacing="-1.5">Bhandari</text>

  <text x="44" y="286" fill="#cbd5e1" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="14">JavaScript / TypeScript / CSS</text>
  <text x="44" y="310" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12">On the public internet  ·  Nepal</text>

  <!-- Right Radar & Dot-Matrix Silhouette -->
  <g>
    <line x1="555" y1="200" x2="885" y2="200" stroke="#38bdf8" stroke-opacity="0.14" stroke-dasharray="3 5" />
    <line x1="720" y1="45" x2="720" y2="355" stroke="#38bdf8" stroke-opacity="0.14" stroke-dasharray="3 5" />
    <circle cx="720" cy="200" r="158" stroke="#38bdf8" stroke-opacity="0.22" stroke-dasharray="8 8">
      <animateTransform attributeName="transform" type="rotate" from="0 720 200" to="360 720 200" dur="42s" repeatCount="indefinite" />
    </circle>
    <circle cx="720" cy="200" r="142" stroke="#facc15" stroke-opacity="0.18" stroke-dasharray="22 14">
      <animateTransform attributeName="transform" type="rotate" from="360 720 200" to="0 720 200" dur="28s" repeatCount="indefinite" />
    </circle>
    {dot_matrix}
  </g>

  <!-- Bottom Metrics Strip -->
  <line x1="44" y1="382" x2="956" y2="382" stroke="#1e293b" />
  <rect x="44" y="381.5" width="160" height="2" fill="url(#scan)">
    <animate attributeName="x" values="44;796;44" dur="6s" repeatCount="indefinite" />
  </rect>

  <g transform="translate(44 416)">
    <text x="0" y="0" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1.6">REPOSITORIES</text>
    <text x="0" y="34" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-weight="700" font-size="28">{REPOS}</text>
  </g>
  <g transform="translate(260 416)">
    <text x="0" y="0" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1.6">STARS</text>
    <text x="0" y="34" fill="#facc15" font-family="system-ui, -apple-system, sans-serif" font-weight="700" font-size="28">{STARS}</text>
  </g>
  <g transform="translate(440 416)">
    <text x="0" y="0" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1.6">CONTRIBUTIONS</text>
    <text x="0" y="34" fill="#38bdf8" font-family="system-ui, -apple-system, sans-serif" font-weight="700" font-size="28">{CONTRIBUTIONS}</text>
  </g>
  <g transform="translate(680 416)">
    <text x="0" y="0" fill="#64748b" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1.6">FOLLOWERS</text>
    <text x="0" y="34" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-weight="700" font-size="28">{FOLLOWERS}</text>
  </g>
  <text x="956" y="468" text-anchor="end" fill="#475569" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">sudeep-portfolio-delta.vercel.app</text>
</svg>"""
    with open(os.path.join(ASSETS, "hero.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


# 2. FOCUS.SVG ("Current Focus — Ideas taking shape")
def build_focus():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 260" width="1000" height="260" fill="none">
{CARD_DEFS}
  <rect width="1000" height="260" rx="16" fill="url(#cardBg)" />
  <rect width="1000" height="260" rx="16" fill="url(#dots)" />
  <rect x="0.75" y="0.75" width="998.5" height="258.5" rx="15.25" stroke="#334155" stroke-opacity="0.7" />

  <rect x="44" y="28" width="118" height="20" rx="4" fill="#1e293b" />
  <text x="54" y="41.5" fill="#94a3b8" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" letter-spacing="1.5">CURRENT FOCUS</text>
  <text x="44" y="84" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-weight="700" font-size="26">Ideas taking shape</text>

  <!-- 01 -->
  <g transform="translate(44 128)">
    <text x="0" y="0" fill="#38bdf8" font-family="system-ui, sans-serif" font-weight="800" font-size="32">01</text>
    <line x1="0" y1="20" x2="270" y2="20" stroke="#1e293b" stroke-width="2" />
    <rect x="0" y="19" width="90" height="2" fill="#38bdf8">
      <animate attributeName="width" values="40;270;40" dur="4.5s" repeatCount="indefinite" />
    </rect>
    <text x="0" y="50" fill="#f1f5f9" font-family="ui-monospace, monospace" font-weight="700" font-size="15">JavaScript</text>
    <text x="0" y="72" fill="#64748b" font-family="ui-monospace, monospace" font-size="12">Current focus</text>
  </g>

  <!-- 02 -->
  <g transform="translate(364 128)">
    <text x="0" y="0" fill="#cbd5e1" font-family="system-ui, sans-serif" font-weight="800" font-size="32">02</text>
    <line x1="0" y1="20" x2="270" y2="20" stroke="#1e293b" stroke-width="2" />
    <text x="0" y="50" fill="#f1f5f9" font-family="ui-monospace, monospace" font-weight="700" font-size="15">TypeScript &amp; React</text>
    <text x="0" y="72" fill="#64748b" font-family="ui-monospace, monospace" font-size="12">In the build queue</text>
  </g>

  <!-- 03 -->
  <g transform="translate(684 128)">
    <text x="0" y="0" fill="#cbd5e1" font-family="system-ui, sans-serif" font-weight="800" font-size="32">03</text>
    <line x1="0" y1="20" x2="270" y2="20" stroke="#1e293b" stroke-width="2" />
    <text x="0" y="50" fill="#f1f5f9" font-family="ui-monospace, monospace" font-weight="700" font-size="15">CSS &amp; 3D Web</text>
    <text x="0" y="72" fill="#64748b" font-family="ui-monospace, monospace" font-size="12">In the build queue</text>
  </g>
</svg>"""
    with open(os.path.join(ASSETS, "focus.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


# 3. SPECTRUM.SVG ("Technology Spectrum")
def build_spectrum():
    items = [
        ("JS", "JavaScript", "54% of public code", "#facc15", 130),
        ("TS", "TypeScript", "34% of public code", "#38bdf8", 92),
        ("CSS", "CSS / Tailwind", "8% of public code", "#a78bfa", 56),
        ("5", "HTML5", "4% of public code", "#fb7185", 42),
    ]
    blocks = []
    for idx, (badge, name, sub, col, bar_w) in enumerate(items):
        x = 44 + idx * 234
        blocks.append(f"""  <g transform="translate({x} 118)">
    <rect x="0" y="0" width="32" height="32" rx="6" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.55" />
    <text x="16" y="21" text-anchor="middle" fill="{col}" font-family="ui-monospace, monospace" font-weight="700" font-size="12">{badge}</text>
    <text x="0" y="58" fill="#f8fafc" font-family="system-ui, sans-serif" font-weight="700" font-size="15">{name}</text>
    <text x="0" y="78" fill="#64748b" font-family="ui-monospace, monospace" font-size="11">{sub}</text>
    <rect x="0" y="92" width="190" height="4" rx="2" fill="#1e293b" />
    <rect x="0" y="92" width="{bar_w}" height="4" rx="2" fill="{col}">
      <animate attributeName="opacity" values="1;0.55;1" dur="{2.5 + idx*0.4:.1f}s" repeatCount="indefinite" />
    </rect>
  </g>""")
    blocks_str = "\n".join(blocks)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 260" width="1000" height="260" fill="none">
{CARD_DEFS}
  <rect width="1000" height="260" rx="16" fill="url(#cardBg)" />
  <rect width="1000" height="260" rx="16" fill="url(#dots)" />
  <rect x="0.75" y="0.75" width="998.5" height="258.5" rx="15.25" stroke="#334155" stroke-opacity="0.7" />
  <rect x="44" y="28" width="166" height="20" rx="4" fill="#1e293b" />
  <text x="54" y="41.5" fill="#94a3b8" font-family="ui-monospace, monospace" font-size="10" letter-spacing="1.4">TECHNOLOGY SPECTRUM</text>
  <text x="44" y="84" fill="#f8fafc" font-family="system-ui, sans-serif" font-weight="700" font-size="26">The tools behind the work</text>
{blocks_str}
</svg>"""
    with open(os.path.join(ASSETS, "spectrum.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


# 4. CONSTELLATION.SVG ("Project Constellation — A universe of work")
def build_constellation():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 320" width="1000" height="320" fill="none">
{CARD_DEFS}
  <rect width="1000" height="320" rx="16" fill="url(#cardBg)" />
  <rect width="1000" height="320" rx="16" fill="url(#dots)" />
  <rect width="1000" height="320" rx="16" fill="url(#amberGlow)" />
  <rect x="0.75" y="0.75" width="998.5" height="318.5" rx="15.25" stroke="#334155" stroke-opacity="0.7" />

  <rect x="44" y="28" width="174" height="20" rx="4" fill="#1e293b" />
  <text x="54" y="41.5" fill="#94a3b8" font-family="ui-monospace, monospace" font-size="10" letter-spacing="1.4">PROJECT CONSTELLATION</text>
  <text x="44" y="82" fill="#f8fafc" font-family="system-ui, sans-serif" font-weight="700" font-size="26">A universe of work</text>

  <!-- Connection lines with animated signal -->
  <line x1="175" y1="145" x2="500" y2="180" stroke="#475569" stroke-dasharray="4 6" />
  <line x1="215" y1="255" x2="500" y2="180" stroke="#475569" stroke-dasharray="4 6" />
  <line x1="500" y1="180" x2="815" y2="145" stroke="#475569" stroke-dasharray="4 6" />
  <line x1="500" y1="180" x2="775" y2="258" stroke="#475569" stroke-dasharray="4 6" />

  <circle r="3.5" fill="#facc15">
    <animateMotion dur="3.5s" repeatCount="indefinite" path="M 175 145 L 500 180 L 815 145" />
  </circle>
  <circle r="3" fill="#38bdf8">
    <animateMotion dur="4s" repeatCount="indefinite" path="M 215 255 L 500 180 L 775 258" />
  </circle>

  <!-- Top-Left Node: SwasthyaSutra -->
  <g transform="translate(175 145)">
    <circle r="22" fill="#facc15" fill-opacity="0.14" stroke="#facc15" stroke-opacity="0.65" />
    <rect x="-7" y="-9" width="14" height="18" rx="2" fill="#fde047" />
    <text x="0" y="40" text-anchor="middle" fill="#f8fafc" font-family="ui-monospace, monospace" font-weight="700" font-size="13">SwasthyaSutra</text>
    <text x="0" y="56" text-anchor="middle" fill="#64748b" font-family="ui-monospace, monospace" font-size="10.5">React · AI Health</text>
  </g>

  <!-- Bottom-Left Node: kishan-sathi -->
  <g transform="translate(215 255)">
    <circle r="20" fill="#4ade80" fill-opacity="0.14" stroke="#4ade80" stroke-opacity="0.65" />
    <rect x="-7" y="-9" width="14" height="18" rx="2" fill="#86efac" />
    <text x="0" y="36" text-anchor="middle" fill="#f8fafc" font-family="ui-monospace, monospace" font-weight="700" font-size="12.5">kishan-sathi</text>
    <text x="0" y="52" text-anchor="middle" fill="#64748b" font-family="ui-monospace, monospace" font-size="10.5">JS · Keypad IVR</text>
  </g>

  <!-- Center Node: portfolio- -->
  <g transform="translate(500 180)">
    <circle r="54" stroke="#facc15" stroke-opacity="0.2" stroke-dasharray="6 6">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="24s" repeatCount="indefinite" />
    </circle>
    <circle r="38" fill="#facc15" fill-opacity="0.16" stroke="#facc15" stroke-opacity="0.85" />
    <rect x="-11" y="-14" width="22" height="28" rx="3" fill="#fde047" />
    <text x="0" y="72" text-anchor="middle" fill="#f8fafc" font-family="ui-monospace, monospace" font-weight="700" font-size="14">portfolio-</text>
    <text x="0" y="90" text-anchor="middle" fill="#94a3b8" font-family="ui-monospace, monospace" font-size="11">Three.js · {STARS} star</text>
  </g>

  <!-- Top-Right Node: Grasshoppers-Playground -->
  <g transform="translate(815 145)">
    <circle r="24" fill="#38bdf8" fill-opacity="0.14" stroke="#38bdf8" stroke-opacity="0.65" />
    <rect x="-8" y="-10" width="16" height="20" rx="2" fill="#7dd3fc" />
    <text x="0" y="42" text-anchor="middle" fill="#f8fafc" font-family="ui-monospace, monospace" font-weight="700" font-size="13">Grasshoppers-Playground</text>
    <text x="0" y="58" text-anchor="middle" fill="#64748b" font-family="ui-monospace, monospace" font-size="10.5">TypeScript · Socket.IO</text>
  </g>

  <!-- Bottom-Right Node: sudeepbhandari222 -->
  <g transform="translate(775 258)">
    <circle r="18" fill="#38bdf8" fill-opacity="0.12" stroke="#38bdf8" stroke-opacity="0.5" />
    <rect x="-6" y="-8" width="12" height="16" rx="2" fill="#93c5fd" />
    <text x="0" y="34" text-anchor="middle" fill="#cbd5e1" font-family="ui-monospace, monospace" font-size="12">sudeepbhandari222</text>
  </g>
</svg>"""
    with open(os.path.join(ASSETS, "constellation.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


# 5. MOMENTUM.SVG ("Contribution Energy — Every day leaves a trace")
def build_momentum():
    dots = []
    cols, rows = 30, 7
    start_x, start_y = 48, 108
    gap_x, gap_y = 31, 16
    day_map = CONTRIB_DAYS[-cols * rows:] if CONTRIB_DAYS else []
    for c in range(cols):
        for r in range(rows):
            idx = c * rows + r
            cnt = day_map[idx]["count"] if idx < len(day_map) else 0
            x = start_x + c * gap_x
            y = start_y + r * gap_y
            if cnt > 4:
                dots.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="#f8fafc"><animate attributeName="r" values="4.5;5.6;4.5" dur="2.2s" repeatCount="indefinite" /></circle>')
            elif cnt > 0:
                dots.append(f'<circle cx="{x}" cy="{y}" r="2.8" fill="#38bdf8" opacity="0.9" />')
            else:
                dots.append(f'<circle cx="{x}" cy="{y}" r="1.4" fill="#334155" opacity="0.7" />')
    dots_str = "\n  ".join(dots)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 250" width="1000" height="250" fill="none">
{CARD_DEFS}
  <rect width="1000" height="250" rx="16" fill="url(#cardBg)" />
  <rect x="0.75" y="0.75" width="998.5" height="248.5" rx="15.25" stroke="#334155" stroke-opacity="0.7" />
  <rect x="44" y="26" width="160" height="20" rx="4" fill="#1e293b" />
  <text x="54" y="39.5" fill="#94a3b8" font-family="ui-monospace, monospace" font-size="10" letter-spacing="1.4">CONTRIBUTION ENERGY</text>
  <text x="44" y="78" fill="#f8fafc" font-family="system-ui, sans-serif" font-weight="700" font-size="24">Every day leaves a trace</text>
  {dots_str}
  <text x="48" y="232" fill="#64748b" font-family="ui-monospace, monospace" font-size="11">{CONTRIBUTIONS} contributions · brighter stars mark busier days</text>
</svg>"""
    with open(os.path.join(ASSETS, "momentum.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


# 6. CONTACT.SVG ("Open Channel — Build the next chapter")
def build_contact():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 240" width="1000" height="240" fill="none">
{CARD_DEFS}
  <rect width="1000" height="240" rx="16" fill="url(#cardBg)" />
  <rect width="1000" height="240" rx="16" fill="url(#dots)" />
  <rect x="0.75" y="0.75" width="998.5" height="238.5" rx="15.25" stroke="#334155" stroke-opacity="0.7" />

  <rect x="44" y="28" width="114" height="20" rx="4" fill="#1e293b" />
  <text x="54" y="41.5" fill="#94a3b8" font-family="ui-monospace, monospace" font-size="10" letter-spacing="1.4">OPEN CHANNEL</text>
  <text x="44" y="84" fill="#f8fafc" font-family="system-ui, sans-serif" font-weight="700" font-size="28">Build the next chapter</text>

  <g transform="translate(44 118)" font-family="ui-monospace, monospace" font-size="13">
    <text x="0" y="0" fill="#64748b">GITHUB</text>
    <text x="96" y="0" fill="#e2e8f0">@sudeepbhandari222</text>
    <text x="0" y="26" fill="#64748b">WEBSITE</text>
    <text x="96" y="26" fill="#38bdf8">sudeep-portfolio-delta.vercel.app</text>
    <text x="0" y="52" fill="#64748b">LINKEDIN</text>
    <text x="96" y="52" fill="#cbd5e1">in/sudeep-bhandari-77294935b</text>
    <text x="0" y="78" fill="#64748b">EMAIL</text>
    <text x="96" y="78" fill="#e2e8f0">santaghah@gmail.com</text>
  </g>

  <!-- Glowing signal orb on right -->
  <g transform="translate(830 120)">
    <circle r="76" fill="url(#cyanGlow)" />
    <circle r="66" stroke="#38bdf8" stroke-opacity="0.35" stroke-dasharray="14 10">
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="18s" repeatCount="indefinite" />
    </circle>
    <circle r="48" fill="#0ea5e9" fill-opacity="0.18" stroke="#38bdf8" stroke-opacity="0.7" />
    <circle r="10" fill="#38bdf8">
      <animate attributeName="opacity" values="1;0.4;1" dur="2s" repeatCount="indefinite" />
    </circle>
  </g>
</svg>"""
    with open(os.path.join(ASSETS, "contact.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    build_hero()
    build_focus()
    build_spectrum()
    build_constellation()
    build_momentum()
    build_contact()
    print(f"Generated all 6 GitSkins-style SVGs (Repos={REPOS}, Stars={STARS}, Contribs={CONTRIBUTIONS}, Followers={FOLLOWERS})")
