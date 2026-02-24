"""
AI Visibility Intelligence — Streamlit App
Organic botanical redesign for natural health practitioners.
"""

import streamlit as st
import streamlit.components.v1 as components
import os
from dotenv import load_dotenv
import plotly.graph_objects as go
from clients import DataForSEOClient, KimiClient
from report import generate_html_report
import base64
from datetime import datetime

load_dotenv()

# ─── Lottie Loading Animation ─────────────────────────────────────────────────

LOTTIE_HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<script src="https://unpkg.com/@lottiefiles/dotlottie-wc@0.9.3/dist/dotlottie-wc.js" type="module"></script>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { background: transparent; height: 100%; }
  body {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 320px;
    font-family: 'Nunito', 'Georgia', sans-serif;
  }
  dotlottie-wc { width: 300px; height: 300px; display: block; }
</style>
</head>
<body>
  <dotlottie-wc
    src="https://lottie.host/e6c4b8c3-600b-4525-9b5e-cc0fe53bf245/ahw0EdL96B.lottie"
    autoplay
    loop>
  </dotlottie-wc>
</body>
</html>
"""

# ─── Page Config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Visibility — Natural Health",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── Organic CSS ───────────────────────────────────────────────────────────────

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;0,800;1,400;1,600&family=Nunito:wght@300;400;500;600&family=Fira+Code:wght@300;400;500&display=swap');

:root {
    --cream:      #F5EFE0;
    --cream-dark: #EAE0CB;
    --surface:    #FDFAF4;
    --card:       #FFFFFF;
    --card-warm:  #FBF7EE;
    --forest:     #2C4A2E;
    --forest-mid: #3D6B41;
    --sage:       #5E8B60;
    --sage-light: rgba(94,139,96,0.12);
    --terra:      #C4714A;
    --terra-light:rgba(196,113,74,0.1);
    --sand:       #C9B99A;
    --brown:      #3D2B1F;
    --text:       #2A2018;
    --muted:      #7A6856;
    --dim:        #A89880;
    --border:     rgba(94,139,96,0.22);
    --border-h:   rgba(94,139,96,0.55);
    --shadow:     0 2px 16px rgba(44,74,46,0.08);
    --shadow-h:   0 6px 32px rgba(44,74,46,0.14);
    --f-display:  'Playfair Display', Georgia, serif;
    --f-body:     'Nunito', sans-serif;
    --f-mono:     'Fira Code', 'Courier New', monospace;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton, div[data-testid="stToolbar"] { display: none; }

/* ── Grain texture overlay ── */
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 9999;
    opacity: 0.025;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E");
    background-repeat: repeat;
    background-size: 128px;
}

/* ── Base ── */
html, body, [class*="css"] {
    font-family: var(--f-body);
    color: var(--text);
}
.stApp {
    background-color: var(--cream);
    background-image:
        radial-gradient(ellipse 100% 60% at 0% 0%, rgba(94,139,96,0.10) 0%, transparent 50%),
        radial-gradient(ellipse 80% 50% at 100% 100%, rgba(196,113,74,0.07) 0%, transparent 50%);
}
.main .block-container {
    padding: 0 3rem 4rem;
    max-width: 1380px;
}

/* ── Typography ── */
h1, h2, h3 { font-family: var(--f-display) !important; color: var(--forest) !important; }

/* ── Inputs ── */
.stTextInput > div > div > input {
    background: var(--card) !important;
    border: 1.5px solid var(--border) !important;
    color: var(--text) !important;
    font-family: var(--f-body) !important;
    font-size: 0.9rem !important;
    padding: 0.7rem 1rem !important;
    border-radius: 10px !important;
    box-shadow: var(--shadow) !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stTextInput > div > div > input:focus {
    border-color: var(--sage) !important;
    box-shadow: 0 0 0 3px rgba(94,139,96,0.15) !important;
}
.stTextInput > div > div > input::placeholder { color: var(--dim) !important; }
.stTextInput > label {
    color: var(--muted) !important;
    font-family: var(--f-mono) !important;
    font-size: 0.65rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}

/* ── Selectbox ── */
.stSelectbox > label {
    color: var(--muted) !important;
    font-family: var(--f-mono) !important;
    font-size: 0.65rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}
.stSelectbox > div > div {
    background: var(--card) !important;
    border: 1.5px solid var(--border) !important;
    color: var(--text) !important;
    font-family: var(--f-body) !important;
    border-radius: 10px !important;
    box-shadow: var(--shadow) !important;
}

/* ── Primary button ── */
.stButton > button {
    background: linear-gradient(135deg, #3D6B41 0%, #2C4A2E 100%) !important;
    color: #F5EFE0 !important;
    border: none !important;
    font-family: var(--f-display) !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    letter-spacing: 0.04em !important;
    padding: 0.75rem 2rem !important;
    border-radius: 10px !important;
    box-shadow: 0 4px 16px rgba(44,74,46,0.25) !important;
    transition: all 0.3s ease !important;
    width: 100% !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(44,74,46,0.32) !important;
    background: linear-gradient(135deg, #4A7C4E 0%, #3D6B41 100%) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Download button ── */
.stDownloadButton > button {
    background: transparent !important;
    color: var(--terra) !important;
    border: 1.5px solid rgba(196,113,74,0.4) !important;
    font-family: var(--f-mono) !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.06em !important;
    padding: 0.6rem 1.5rem !important;
    border-radius: 8px !important;
    transition: all 0.2s ease !important;
}
.stDownloadButton > button:hover {
    background: var(--terra-light) !important;
    border-color: var(--terra) !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1.5px solid var(--border) !important;
    gap: 0 !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--dim) !important;
    font-family: var(--f-display) !important;
    font-size: 0.875rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.02em !important;
    padding: 0.875rem 2rem !important;
    border-bottom: 2.5px solid transparent !important;
    transition: all 0.2s !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: var(--forest) !important;
    background: var(--sage-light) !important;
}
.stTabs [aria-selected="true"] {
    color: var(--forest) !important;
    border-bottom-color: var(--terra) !important;
}
.stTabs [data-baseweb="tab-panel"] { padding: 2rem 0 !important; }

/* ── Spinner + Progress ── */
.stSpinner > div { border-top-color: var(--sage) !important; }
.stProgress > div > div > div {
    background: linear-gradient(90deg, var(--sage), var(--terra)) !important;
    border-radius: 4px !important;
}
.stProgress > div > div {
    background: var(--cream-dark) !important;
    border-radius: 4px !important;
}

/* ── Native metric cards ── */
[data-testid="stMetric"] {
    background: var(--card) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 14px !important;
    padding: 1.25rem 1.5rem !important;
    box-shadow: var(--shadow) !important;
    transition: all 0.2s !important;
}
[data-testid="stMetric"]:hover {
    box-shadow: var(--shadow-h) !important;
    border-color: var(--border-h) !important;
}
[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-family: var(--f-mono) !important;
    font-size: 0.62rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
}
[data-testid="stMetricValue"] {
    color: var(--forest) !important;
    font-family: var(--f-display) !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}

/* ── Alerts ── */
.stAlert {
    background: var(--card-warm) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: var(--f-body) !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--card-warm) !important;
    border-right: 1.5px solid var(--border) !important;
}

/* ── HR ── */
hr {
    border-color: var(--border) !important;
    margin: 2rem 0 !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    font-family: var(--f-display) !important;
    font-size: 0.9rem !important;
    color: var(--forest) !important;
}

/* ── Checkbox ── */
.stCheckbox > label {
    font-family: var(--f-body) !important;
    color: var(--muted) !important;
    font-size: 0.85rem !important;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ─── Design tokens for inline HTML ────────────────────────────────────────────
C = {
    "cream":    "#F5EFE0",
    "surface":  "#FDFAF4",
    "card":     "#FFFFFF",
    "card_w":   "#FBF7EE",
    "forest":   "#2C4A2E",
    "forest_m": "#3D6B41",
    "sage":     "#5E8B60",
    "sage_l":   "rgba(94,139,96,0.1)",
    "terra":    "#C4714A",
    "terra_l":  "rgba(196,113,74,0.08)",
    "sand":     "#C9B99A",
    "text":     "#2A2018",
    "muted":    "#7A6856",
    "dim":      "#A89880",
    "border":   "rgba(94,139,96,0.2)",
    "border_h": "rgba(94,139,96,0.5)",
    "shadow":   "0 2px 16px rgba(44,74,46,0.08)",
}

# ─── HTML Component Helpers ────────────────────────────────────────────────────

def hero_html() -> str:
    return f"""
    <div style="padding:3.5rem 0 2.5rem; position:relative;">
        <div style="position:absolute; top:2rem; right:0; font-size:8rem; opacity:0.04;
                    color:{C['forest']}; font-family:'Playfair Display',serif; line-height:1;
                    user-select:none; pointer-events:none;">✦</div>
        <div style="font-family:'Fira Code',monospace; font-size:0.68rem; color:{C['terra']};
                    letter-spacing:0.22em; text-transform:uppercase; margin-bottom:1rem;
                    display:flex; align-items:center; gap:0.6rem;">
            <span style="display:inline-block; width:18px; height:1.5px; background:{C['terra']};"></span>
            AI VISIBILITY INTELLIGENCE
        </div>
        <h1 style="font-family:'Playfair Display',serif; font-size:clamp(2rem,3.8vw,3rem);
                   font-weight:800; color:{C['forest']}; line-height:1.15; letter-spacing:-0.01em;
                   margin-bottom:0.9rem; font-style:italic;">
            How visible is your practice<br>
            <span style="font-style:normal; color:{C['terra']};">to AI search engines?</span>
        </h1>
        <p style="font-family:'Nunito',sans-serif; font-size:1rem; color:{C['muted']};
                  max-width:560px; line-height:1.75; margin:0;">
            Enter your practice name or website below to discover how ChatGPT and
            Google AI mention, cite, and recommend you to potential patients.
        </p>
    </div>
    """


def section_label(text: str, accent: str = None) -> str:
    color = accent or C["terra"]
    return f"""
    <div style="display:flex; align-items:center; gap:0.75rem; margin-bottom:1.25rem; padding-bottom:0.6rem;
                border-bottom:1.5px solid {C['border']};">
        <span style="display:inline-block; width:10px; height:10px; border-radius:50%;
                     background:{color}; flex-shrink:0;"></span>
        <span style="font-family:'Fira Code',monospace; font-size:0.63rem; color:{C['muted']};
                     letter-spacing:0.18em; text-transform:uppercase;">{text}</span>
    </div>
    """


def platform_card(name: str, accent: str, mentions: int, volume: int, impressions: int) -> str:
    icon = "💬" if "Chat" in name else "🔍"
    return f"""
    <div style="background:{C['card']}; border:1.5px solid {C['border']}; border-top:3px solid {accent};
                border-radius:14px; padding:1.5rem; flex:1; box-shadow:{C['shadow']};
                transition:box-shadow 0.2s;">
        <div style="display:flex; align-items:center; gap:0.5rem; margin-bottom:1.25rem;">
            <span style="font-size:1.1rem;">{icon}</span>
            <span style="font-family:'Playfair Display',serif; font-weight:700; font-size:1rem;
                         color:{C['forest']};">{name}</span>
        </div>
        <div style="display:flex; flex-direction:column; gap:0;">
            <div style="display:flex; justify-content:space-between; align-items:center;
                        padding:0.65rem 0; border-bottom:1px solid {C['border']};">
                <span style="font-size:0.82rem; color:{C['muted']}; font-family:'Nunito',sans-serif;">Mentions</span>
                <span style="font-family:'Fira Code',monospace; font-size:0.9rem; color:{accent};
                             font-weight:500;">{mentions:,}</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;
                        padding:0.65rem 0; border-bottom:1px solid {C['border']};">
                <span style="font-size:0.82rem; color:{C['muted']}; font-family:'Nunito',sans-serif;">AI Search Volume</span>
                <span style="font-family:'Fira Code',monospace; font-size:0.9rem; color:{C['text']};
                             font-weight:400;">{volume:,}</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; padding:0.65rem 0;">
                <span style="font-size:0.82rem; color:{C['muted']}; font-family:'Nunito',sans-serif;">Impressions</span>
                <span style="font-family:'Fira Code',monospace; font-size:0.9rem; color:{C['text']};
                             font-weight:400;">{impressions:,}</span>
            </div>
        </div>
    </div>"""


def ai_quote_box(text: str, query_label: str) -> str:
    excerpt = text[:1000] + "..." if len(text) > 1000 else text
    excerpt = excerpt.replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
    return f"""
    <div style="background:{C['card_w']}; border:1.5px solid {C['border']};
                border-left:4px solid {C['sage']}; border-radius:14px; padding:1.75rem;
                position:relative; box-shadow:{C['shadow']};">
        <div style="position:absolute; top:1rem; right:1.5rem; font-size:4rem;
                    color:rgba(94,139,96,0.1); font-family:'Playfair Display',serif;
                    line-height:1; user-select:none;">"</div>
        <div style="font-family:'Nunito',sans-serif; font-size:0.9rem; color:{C['text']};
                    line-height:1.9; position:relative;">{excerpt}</div>
        <div style="margin-top:1.25rem; display:flex; align-items:center; gap:0.5rem;">
            <span style="display:inline-block; width:6px; height:6px; border-radius:50%;
                         background:{C['terra']};"></span>
            <span style="font-family:'Fira Code',monospace; font-size:0.62rem; color:{C['dim']};
                         letter-spacing:0.1em; text-transform:uppercase;">{query_label}</span>
        </div>
    </div>"""


def sources_list(sources: list, accent: str = None) -> str:
    color = accent or C["sage"]
    if not sources:
        return f'<div style="color:{C["dim"]}; font-family:\'Fira Code\',monospace; font-size:0.8rem; padding:1rem;">No source data available.</div>'
    items = ""
    for i, s in enumerate(sources[:10], 1):
        domain = s.get("domain", s) if isinstance(s, dict) else str(s)
        mentions = s.get("mentions", 0) if isinstance(s, dict) else 0
        mentions_str = f'<span style="font-family:\'Fira Code\',monospace; font-size:0.68rem; color:{C["dim"]};">{mentions:,}</span>' if mentions else ""
        items += f"""
        <div style="display:flex; align-items:center; gap:1rem; padding:0.7rem 0;
                    border-bottom:1px solid {C['border']};">
            <span style="font-family:'Fira Code',monospace; font-size:0.68rem; color:{color};
                         min-width:24px; font-weight:500;">{i:02d}</span>
            <span style="font-size:0.875rem; color:{C['muted']}; flex:1; font-family:'Nunito',sans-serif;">{domain}</span>
            {mentions_str}
        </div>"""
    return f"""
    <div style="background:{C['card']}; border:1.5px solid {C['border']}; border-radius:14px;
                padding:0.25rem 1.25rem; box-shadow:{C['shadow']};">{items}</div>"""


def analysis_box(text: str) -> str:
    text_safe = text.replace("<", "&lt;").replace(">", "&gt;")
    return f"""
    <div style="background:{C['card_w']}; border:1.5px solid {C['border']}; border-radius:14px;
                padding:1.75rem; box-shadow:{C['shadow']};">
        <div style="font-family:'Nunito',sans-serif; font-size:0.9rem; color:{C['muted']};
                    line-height:1.85; white-space:pre-wrap;">{text_safe}</div>
    </div>"""


def render_search_query_result(query: str, response: str, brand: str, mentioned: bool) -> None:
    """Render the ChatGPT search query response via iframe with full markdown support."""
    if mentioned:
        badge_bg     = "rgba(94,139,96,0.12)"
        badge_border = "rgba(94,139,96,0.3)"
        badge_color  = "#3D6B41"
        badge_icon   = "✓"
        badge_text   = "YOUR PRACTICE IS MENTIONED"
        border_color = "#5E8B60"
    else:
        badge_bg     = "rgba(196,113,74,0.08)"
        badge_border = "rgba(196,113,74,0.3)"
        badge_color  = "#C4714A"
        badge_icon   = "✗"
        badge_text   = "NOT MENTIONED — OPPORTUNITY"
        border_color = "#C4714A"

    # Safely escape response for a JS template literal
    response_safe = (
        response
        .replace("\\", "\\\\")
        .replace("`", "\\`")
        .replace("${", "\\${")
    )
    query_safe = query.replace('"', "&quot;")

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;1,400&family=Nunito:wght@400;600&family=Fira+Code:wght@400&display=swap" rel="stylesheet">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ background:transparent; padding:2px; }}
  .card {{
    background:#FBF7EE;
    border:1.5px solid rgba(94,139,96,0.2);
    border-left:4px solid {border_color};
    border-radius:14px;
    padding:1.6rem 1.75rem;
    box-shadow:0 2px 16px rgba(44,74,46,0.08);
  }}
  .query-label {{
    font-family:'Fira Code',monospace;
    font-size:0.62rem;
    color:#A89880;
    letter-spacing:0.14em;
    text-transform:uppercase;
    margin-bottom:0.9rem;
  }}
  .badge {{
    display:inline-flex;
    align-items:center;
    gap:0.4rem;
    padding:0.3rem 0.85rem;
    background:{badge_bg};
    border:1px solid {badge_border};
    border-radius:20px;
    margin-bottom:1.25rem;
    font-family:'Fira Code',monospace;
    font-size:0.68rem;
    color:{badge_color};
    letter-spacing:0.08em;
  }}
  /* Markdown content styles */
  .content {{ font-family:'Nunito',sans-serif; font-size:0.9rem; line-height:1.85; color:#2A2018; }}
  .content h1,.content h2,.content h3,.content h4 {{
    font-family:'Playfair Display',serif;
    color:#2C4A2E;
    margin:1.1rem 0 0.45rem;
    line-height:1.3;
  }}
  .content h1 {{ font-size:1.25rem; }}
  .content h2 {{ font-size:1.1rem; }}
  .content h3 {{ font-size:0.975rem; }}
  .content h4 {{ font-size:0.9rem; font-style:italic; }}
  .content p {{ margin-bottom:0.75rem; }}
  .content ul,.content ol {{ margin:0.35rem 0 0.75rem 1.4rem; }}
  .content li {{ margin-bottom:0.35rem; }}
  .content strong {{ color:#2C4A2E; font-weight:600; }}
  .content em {{ color:#5E8B60; }}
  .content a {{ color:#5E8B60; text-decoration:underline; text-underline-offset:2px; }}
  .content hr {{ border:none; border-top:1px solid rgba(94,139,96,0.2); margin:0.85rem 0; }}
  .content blockquote {{
    border-left:3px solid #C4714A;
    padding:0.4rem 0.9rem;
    margin:0.75rem 0;
    color:#7A6856;
    background:rgba(196,113,74,0.04);
    border-radius:0 6px 6px 0;
  }}
  .content code {{
    font-family:'Fira Code',monospace;
    font-size:0.82rem;
    background:rgba(94,139,96,0.08);
    padding:0.1em 0.35em;
    border-radius:4px;
    color:#3D6B41;
  }}
</style>
</head>
<body>
<div class="card">
  <div class="query-label">Search Query: "{query_safe}"</div>
  <div class="badge">{badge_icon}&nbsp; {badge_text}</div>
  <div class="content" id="md"></div>
</div>
<script>
  marked.setOptions({{ breaks: true, gfm: true }});
  document.getElementById('md').innerHTML = marked.parse(`{response_safe}`);
</script>
</body>
</html>"""

    # Estimate height: roughly 22px per line of text + fixed chrome
    line_estimate = max(response.count("\n"), response.count("###") * 3, 15)
    height = min(max(350, line_estimate * 24 + 180), 900)
    components.html(html, height=height, scrolling=True)


def spacer(rem: float = 1.5) -> None:
    st.markdown(f'<div style="height:{rem}rem"></div>', unsafe_allow_html=True)


# ─── Chart Helpers ─────────────────────────────────────────────────────────────

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Fira Code, monospace", color="#7A6856", size=11),
    margin=dict(l=10, r=10, t=36, b=10),
    legend=dict(
        bgcolor="rgba(253,250,244,0.9)",
        bordercolor="rgba(94,139,96,0.2)",
        borderwidth=1,
        font=dict(size=11, color="#7A6856"),
    ),
)

FOREST = "#2C4A2E"
TERRA  = "#C4714A"
SAGE   = "#5E8B60"
SAND   = "#C9B99A"
BRAND_COLORS = [FOREST, TERRA, SAGE, SAND, "#8B6F47"]


def make_platform_donut(chatgpt_mentions: int, google_mentions: int) -> go.Figure:
    total = chatgpt_mentions + google_mentions or 1
    fig = go.Figure(
        go.Pie(
            labels=["ChatGPT", "Google AI"],
            values=[chatgpt_mentions, google_mentions],
            hole=0.68,
            marker=dict(colors=[FOREST, TERRA], line=dict(color=C["cream"], width=3)),
            textfont=dict(family="Fira Code, monospace", size=11, color="#2A2018"),
            hovertemplate="<b>%{label}</b><br>Mentions: %{value:,}<br>Share: %{percent}<extra></extra>",
        )
    )
    fig.add_annotation(
        text=f"<b>{total:,}</b><br>total",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=18, color=FOREST, family="Playfair Display, serif"),
    )
    fig.update_layout(**CHART_LAYOUT, title=dict(text="Mention Share by Platform", font=dict(size=12, color="#7A6856")))
    return fig


def make_volume_bar(chatgpt_vol: int, google_vol: int, chatgpt_imp: int, google_imp: int) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="ChatGPT", x=["AI Search Volume", "Impressions"],
        y=[chatgpt_vol, chatgpt_imp],
        marker_color=FOREST, marker_line_color="rgba(0,0,0,0)",
        marker_pattern_fillmode="overlay",
    ))
    fig.add_trace(go.Bar(
        name="Google AI", x=["AI Search Volume", "Impressions"],
        y=[google_vol, google_imp],
        marker_color=TERRA, marker_line_color="rgba(0,0,0,0)",
    ))
    fig.update_layout(
        **CHART_LAYOUT,
        barmode="group",
        title=dict(text="Volume & Impressions by Platform", font=dict(size=12, color="#7A6856")),
        xaxis=dict(gridcolor="rgba(94,139,96,0.1)", showline=False, tickfont=dict(color="#A89880")),
        yaxis=dict(gridcolor="rgba(94,139,96,0.1)", showline=False, tickfont=dict(color="#A89880")),
    )
    return fig


def make_competitor_bar(brand: str, brand_total: int, competitors: list) -> go.Figure:
    names = [brand] + [c.get("name", "?") for c in competitors]
    totals = [brand_total] + [
        c.get("chatgpt", {}).get("mentions", 0) + c.get("google", {}).get("mentions", 0)
        for c in competitors
    ]
    colors = BRAND_COLORS[:len(names)]
    fig = go.Figure(
        go.Bar(
            x=totals, y=names, orientation="h",
            marker_color=colors,
            marker_line_color="rgba(0,0,0,0)",
            text=[f"{v:,}" for v in totals],
            textposition="outside",
            textfont=dict(family="Fira Code, monospace", size=10, color="#7A6856"),
            hovertemplate="<b>%{y}</b><br>Mentions: %{x:,}<extra></extra>",
        )
    )
    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(text="Total AI Mentions — Competitive Comparison", font=dict(size=12, color="#7A6856")),
        xaxis=dict(gridcolor="rgba(94,139,96,0.1)", showline=False, tickfont=dict(color="#A89880")),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", showline=False, autorange="reversed",
                   tickfont=dict(color="#3D2B1F", family="Nunito, sans-serif")),
        height=300,
    )
    return fig


# ─── Competitor Table (rendered via iframe to avoid Streamlit HTML stripping) ──

def render_competitor_table(brand: str, brand_chatgpt: int, brand_google: int,
                             brand_chatgpt_v: int, brand_google_v: int,
                             competitors: list) -> None:
    rows = ""
    for comp in competitors:
        c_cm = comp.get("chatgpt", {}).get("mentions", 0)
        c_gm = comp.get("google", {}).get("mentions", 0)
        c_cv = comp.get("chatgpt", {}).get("ai_search_volume", 0)
        c_gv = comp.get("google", {}).get("ai_search_volume", 0)
        rows += f"""
        <tr>
            <td class="name">{comp.get('name','?')}</td>
            <td class="val green">{c_cm:,}</td>
            <td class="val terra">{c_gm:,}</td>
            <td class="val">{c_cv:,}</td>
            <td class="val">{c_gv:,}</td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600&family=Nunito:wght@400;600&family=Fira+Code:wght@400&display=swap');
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{ background:transparent; font-family:'Nunito',sans-serif; }}
  table {{ width:100%; border-collapse:collapse; }}
  thead tr {{ background:rgba(94,139,96,0.08); border-bottom:2px solid rgba(94,139,96,0.2); }}
  th {{ padding:0.7rem 1rem; font-family:'Fira Code',monospace; font-size:0.62rem;
        color:#A89880; letter-spacing:0.12em; text-transform:uppercase; text-align:left;
        font-weight:400; }}
  th.right {{ text-align:right; }}
  tbody tr {{ border-bottom:1px solid rgba(94,139,96,0.12); transition:background 0.15s; }}
  tbody tr:hover {{ background:rgba(94,139,96,0.05); }}
  tbody tr.you {{ background:rgba(196,113,74,0.06); border-bottom:1.5px solid rgba(196,113,74,0.2); }}
  td {{ padding:0.75rem 1rem; font-size:0.85rem; color:#3D2B1F; }}
  td.name {{ font-family:'Nunito',sans-serif; font-weight:600; color:#2C4A2E; }}
  td.val {{ font-family:'Fira Code',monospace; font-size:0.82rem; text-align:right; color:#7A6856; }}
  td.green {{ color:#3D6B41 !important; font-weight:500; }}
  td.terra {{ color:#C4714A !important; font-weight:500; }}
  .you-badge {{ font-size:0.6rem; font-family:'Fira Code',monospace; color:#C4714A;
                background:rgba(196,113,74,0.1); padding:0.15rem 0.4rem;
                border-radius:4px; margin-left:0.4rem; letter-spacing:0.06em; }}
  .wrapper {{ background:#FFFFFF; border:1.5px solid rgba(94,139,96,0.2);
              border-radius:14px; overflow:hidden;
              box-shadow:0 2px 16px rgba(44,74,46,0.08); }}
</style>
</head>
<body>
<div class="wrapper">
<table>
  <thead>
    <tr>
      <th>Practice / Brand</th>
      <th class="right">ChatGPT Mentions</th>
      <th class="right">Google AI Mentions</th>
      <th class="right">ChatGPT Volume</th>
      <th class="right">Google AI Volume</th>
    </tr>
  </thead>
  <tbody>
    <tr class="you">
      <td class="name">{brand} <span class="you-badge">you</span></td>
      <td class="val green">{brand_chatgpt:,}</td>
      <td class="val terra">{brand_google:,}</td>
      <td class="val">{brand_chatgpt_v:,}</td>
      <td class="val">{brand_google_v:,}</td>
    </tr>
    {rows}
  </tbody>
</table>
</div>
</body>
</html>"""
    row_count = 1 + len(competitors)
    height = 56 + (row_count * 52) + 20
    components.html(html, height=height, scrolling=False)


# ─── State ─────────────────────────────────────────────────────────────────────

def init_state():
    for k, v in {"results": None, "brand": "", "location": "", "search_query": ""}.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ─── Analysis Pipeline ─────────────────────────────────────────────────────────

def status_msg(placeholder, text: str) -> None:
    placeholder.markdown(
        f'<div style="font-family:\'Fira Code\',monospace; font-size:0.78rem; color:{C["muted"]};">'
        f'◌ &nbsp; {text}</div>',
        unsafe_allow_html=True,
    )


def run_analysis(
    brand: str,
    location: str,
    location_code: int,
    search_query: str,
    dfs: DataForSEOClient,
    kimi: KimiClient,
):
    results = {}
    location_name = location if location else "United States"

    # ── Lottie animation (centred, plays while Python runs) ──
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        components.html(LOTTIE_HTML, height=320, scrolling=False)

    status = st.empty()
    prog = st.progress(0, text="")

    try:
        status_msg(status, "Fetching ChatGPT mentions...")
        results["chatgpt"] = dfs.parse_llm_mentions(
            dfs.get_llm_mentions(brand, location_code, "en", "chat_gpt")
        )
        prog.progress(15)

        status_msg(status, "Fetching Google AI mentions...")
        results["google"] = dfs.parse_llm_mentions(
            dfs.get_llm_mentions(brand, location_code, "en", "google")
        )
        prog.progress(30)

        status_msg(status, "Scraping ChatGPT live response for your brand...")
        # Build a question that prompts GPT to describe the business rather
        # than interpret the input as a URL being shared.
        clean_brand = (
            brand.replace("https://", "").replace("http://", "")
                 .replace("www.", "").rstrip("/")
        )
        brand_query = (
            f"What do you know about {clean_brand}? "
            f"Please describe what they do, the services they offer, "
            f"their reputation, and any notable information about them."
        )
        results["chatgpt_response"] = dfs.parse_chatgpt_response(
            dfs.get_chatgpt_response(brand_query, location_name)
        )
        prog.progress(45)

        # Search query analysis (optional)
        if search_query.strip():
            status_msg(status, f'Querying ChatGPT for: "{search_query}"...')
            raw_sq = dfs.get_chatgpt_response(search_query.strip(), location_name)
            sq_parsed = dfs.parse_chatgpt_response(raw_sq)
            # Check if brand is mentioned in the response
            resp_lower = sq_parsed.get("response_text", "").lower()
            brand_lower = brand.lower().replace("www.", "").split(".")[0]
            sq_parsed["brand_mentioned"] = brand_lower in resp_lower
            results["search_query_result"] = sq_parsed
            results["search_query_text"] = search_query.strip()

            status_msg(status, "Kimi AI analysing search query opportunity...")
            results["kimi_query_advice"] = kimi.analyze_query_opportunity(
                brand, location, search_query.strip(), sq_parsed
            )
        prog.progress(60)

        status_msg(status, "Kimi AI generating executive analysis...")
        results["kimi_analysis"] = kimi.analyze_visibility(brand, location, results)
        prog.progress(72)

        status_msg(status, "Identifying competitors...")
        competitor_names = kimi.find_competitors(brand, location)
        results["competitor_names"] = competitor_names

        competitors_data = []
        n = len(competitor_names)
        for i, comp in enumerate(competitor_names):
            status_msg(status, f"Analysing competitor {i+1}/{n}: {comp}...")
            c_data = {"name": comp}
            try:
                c_data["chatgpt"] = dfs.parse_llm_mentions(
                    dfs.get_llm_mentions(comp, location_code, "en", "chat_gpt")
                )
                c_data["google"] = dfs.parse_llm_mentions(
                    dfs.get_llm_mentions(comp, location_code, "en", "google")
                )
            except Exception:
                c_data["chatgpt"] = {"mentions": 0, "ai_search_volume": 0, "impressions": 0}
                c_data["google"] = {"mentions": 0, "ai_search_volume": 0, "impressions": 0}
            competitors_data.append(c_data)
            prog.progress(72 + int((i + 1) / n * 16))

        results["competitors"] = competitors_data

        status_msg(status, "Generating competitive intelligence...")
        results["kimi_competitive"] = kimi.generate_competitor_insight(
            brand, results, competitors_data
        )
        prog.progress(95)

        results["report_html"] = generate_html_report(
            brand=brand, location=location,
            brand_data=results, competitors_data=competitors_data,
            kimi_analysis=results.get("kimi_analysis", ""),
            kimi_competitive=results.get("kimi_competitive", ""),
        )
        prog.progress(100)
        status.empty()
        prog.empty()
        return results

    except Exception as e:
        prog.empty()
        status.empty()
        st.error(f"Analysis error: {e}")
        return None


# ─── Tab 1: AI Visibility Report ───────────────────────────────────────────────

def render_visibility_tab(brand: str, results: dict):
    chatgpt = results.get("chatgpt", {})
    google  = results.get("google", {})
    chatgpt_resp = results.get("chatgpt_response", {})

    total_mentions    = chatgpt.get("mentions", 0) + google.get("mentions", 0)
    total_volume      = chatgpt.get("ai_search_volume", 0) + google.get("ai_search_volume", 0)
    total_impressions = chatgpt.get("impressions", 0) + google.get("impressions", 0)
    source_count      = len(chatgpt.get("top_sources", []))

    # ── Overview metrics ──
    st.markdown(section_label("Overview"), unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("Total AI Mentions",  f"{total_mentions:,}")
    with c2: st.metric("AI Search Volume",   f"{total_volume:,}")
    with c3: st.metric("Total Impressions",  f"{total_impressions:,}")
    with c4: st.metric("Cited Sources",      f"{source_count}")

    spacer()

    # ── Platform breakdown ──
    st.markdown(section_label("Platform Breakdown"), unsafe_allow_html=True)
    st.markdown(
        f'<div style="display:flex; gap:1rem; margin-bottom:0.5rem;">'
        f'{platform_card("ChatGPT", C["forest"], chatgpt.get("mentions",0), chatgpt.get("ai_search_volume",0), chatgpt.get("impressions",0))}'
        f'{platform_card("Google AI", C["terra"], google.get("mentions",0), google.get("ai_search_volume",0), google.get("impressions",0))}'
        f'</div>',
        unsafe_allow_html=True,
    )
    spacer()

    # ── Charts ──
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            make_platform_donut(chatgpt.get("mentions", 0), google.get("mentions", 0)),
            use_container_width=True, config={"displayModeBar": False},
        )
    with c2:
        st.plotly_chart(
            make_volume_bar(
                chatgpt.get("ai_search_volume", 0), google.get("ai_search_volume", 0),
                chatgpt.get("impressions", 0), google.get("impressions", 0),
            ),
            use_container_width=True, config={"displayModeBar": False},
        )

    spacer()

    # ── Search Query Result (if provided) ──
    sq_result = results.get("search_query_result")
    sq_text   = results.get("search_query_text", "")
    if sq_result and sq_text:
        st.markdown(section_label("Search Query Analysis", accent=C["terra"]), unsafe_allow_html=True)
        mentioned = sq_result.get("brand_mentioned", False)
        render_search_query_result(sq_text, sq_result.get("response_text", ""), brand, mentioned)
        spacer(0.75)

        advice = results.get("kimi_query_advice", "")
        if advice:
            st.markdown(section_label("How to Get Cited for This Query", accent=C["terra"]), unsafe_allow_html=True)
            st.markdown(analysis_box(advice), unsafe_allow_html=True)
        spacer()

    # ── Kimi executive analysis ──
    st.markdown(section_label("AI Analysis of Your Visibility"), unsafe_allow_html=True)
    st.markdown(analysis_box(results.get("kimi_analysis", "Analysis not available.")), unsafe_allow_html=True)
    spacer()


    # ── Top sources ──
    top_srcs = chatgpt.get("top_sources", [])
    st.markdown(section_label("Top Cited Sources (ChatGPT)"), unsafe_allow_html=True)
    st.markdown(sources_list(top_srcs, C["sage"]), unsafe_allow_html=True)


# ─── Tab 2: Competitor Analysis ────────────────────────────────────────────────

def render_competitor_tab(brand: str, results: dict):
    competitors = results.get("competitors", [])

    if not competitors:
        st.info("No competitor data available.")
        return

    total_mentions = (
        results.get("chatgpt", {}).get("mentions", 0)
        + results.get("google", {}).get("mentions", 0)
    )

    # ── Bar chart ──
    st.markdown(section_label("Competitive Landscape — AI Mentions"), unsafe_allow_html=True)
    st.plotly_chart(
        make_competitor_bar(brand, total_mentions, competitors),
        use_container_width=True, config={"displayModeBar": False},
    )
    spacer()

    # ── Competitor metric cards ──
    st.markdown(section_label("Competitor Breakdown"), unsafe_allow_html=True)
    cols = st.columns(min(len(competitors), 4))
    for i, comp in enumerate(competitors):
        c_chat = comp.get("chatgpt", {}).get("mentions", 0)
        c_goog = comp.get("google", {}).get("mentions", 0)
        with cols[i % len(cols)]:
            st.metric(
                label=comp.get("name", "?"),
                value=f"{c_chat + c_goog:,}",
                help=f"ChatGPT: {c_chat:,} | Google AI: {c_goog:,}",
            )
    spacer()

    # ── Kimi competitive intelligence ──
    kimi_comp = results.get("kimi_competitive", "")
    if kimi_comp:
        st.markdown(section_label("Competitive Intelligence"), unsafe_allow_html=True)
        st.markdown(analysis_box(kimi_comp), unsafe_allow_html=True)
        spacer()

    # ── Detailed table (via iframe) ──
    st.markdown(section_label("Detailed Metrics"), unsafe_allow_html=True)
    render_competitor_table(
        brand=brand,
        brand_chatgpt=results.get("chatgpt", {}).get("mentions", 0),
        brand_google=results.get("google", {}).get("mentions", 0),
        brand_chatgpt_v=results.get("chatgpt", {}).get("ai_search_volume", 0),
        brand_google_v=results.get("google", {}).get("ai_search_volume", 0),
        competitors=competitors,
    )


# ─── Sidebar ──────────────────────────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown(
            f'<div style="font-family:\'Playfair Display\',serif; font-size:1.1rem;'
            f' font-weight:700; color:{C["forest"]}; margin-bottom:1.5rem;'
            f' padding-bottom:1rem; border-bottom:1.5px solid {C["border"]};">'
            f'⚙ API Settings</div>',
            unsafe_allow_html=True,
        )
        dfs_login = st.text_input(
            "DataForSEO Login",
            value=os.getenv("DATAFORSEO_LOGIN", "info@savvity.com.au"),
        )
        dfs_pass = st.text_input(
            "DataForSEO Password",
            value=os.getenv("DATAFORSEO_PASSWORD", ""),
            type="password",
        )
        kimi_key = st.text_input(
            "Kimi API Key",
            value=os.getenv("KIMI_API_KEY", ""),
            type="password",
        )
        return dfs_login, dfs_pass, kimi_key


# ─── Main ─────────────────────────────────────────────────────────────────────

LOCATION_CODES = {
    "Australia":     2036,
    "United States": 2840,
    "United Kingdom":2826,
    "Canada":        2124,
    "New Zealand":   2554,
    "Singapore":     2702,
    "Germany":       2276,
    "France":        2250,
}


def main():
    init_state()
    dfs_login, dfs_pass, kimi_key = render_sidebar()

    st.markdown(hero_html(), unsafe_allow_html=True)

    # ── Input form ──
    with st.container():
        c1, c2 = st.columns([2, 1.5])
        with c1:
            brand = st.text_input(
                "Practice Name or Website URL",
                placeholder="e.g. Melbourne Natural Health, naturalhealthclinic.com.au...",
                key="brand_input",
            )
        with c2:
            location = st.selectbox(
                "Location",
                options=list(LOCATION_CODES.keys()),
                index=0,
                key="location_input",
            )

        c3, c4 = st.columns([3, 1])
        with c3:
            search_query = st.text_input(
                "Search Query (optional)",
                placeholder="e.g. naturopath Melbourne, best acupuncture Sydney CBD...",
                help="Enter a query your potential patients might type into ChatGPT. We'll show you what AI says and how to get cited.",
                key="query_input",
            )
        with c4:
            spacer(1.6)
            analyze_clicked = st.button("Analyse Visibility", type="primary")

    spacer(0.5)

    if analyze_clicked:
        if not brand:
            st.warning("Please enter a practice name or website URL.")
        elif not dfs_pass:
            st.warning("Please add your DataForSEO password in the sidebar.")
        elif not kimi_key:
            st.warning("Please add your Kimi API key in the sidebar.")
        else:
            dfs  = DataForSEOClient(dfs_login, dfs_pass)
            kimi = KimiClient(kimi_key)
            location_code = LOCATION_CODES.get(location, 2036)
            results = run_analysis(brand, location, location_code, search_query, dfs, kimi)
            if results:
                st.session_state["results"]      = results
                st.session_state["brand"]         = brand
                st.session_state["location"]      = location
                st.session_state["search_query"]  = search_query
                # Rerun so the Lottie iframe (rendered during analysis) is
                # replaced by the clean results page on the fresh render pass.
                st.rerun()

    # ── Results ──
    if st.session_state.get("results"):
        results      = st.session_state["results"]
        brand_name   = st.session_state.get("brand", "")
        location_name= st.session_state.get("location", "")

        st.markdown("<hr>", unsafe_allow_html=True)

        # Results header
        now = datetime.now().strftime("%d %b %Y, %H:%M")
        st.markdown(
            f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">'
            f'<div style="font-family:\'Playfair Display\',serif; font-size:1.4rem; font-weight:700; color:{C["forest"]};">'
            f'Results for <em>{brand_name}</em>'
            f'<span style="font-family:\'Fira Code\',monospace; font-size:0.68rem; color:{C["dim"]}; font-weight:400; margin-left:1rem;">{location_name.upper()} · {now}</span>'
            f'</div></div>',
            unsafe_allow_html=True,
        )

        # Download
        report_html = results.get("report_html", "")
        if report_html:
            filename = f"ai_visibility_{brand_name.replace(' ', '_').lower()}_{datetime.now().strftime('%Y%m%d')}.html"
            col_dl, _ = st.columns([1, 5])
            with col_dl:
                st.download_button(
                    label="⬇ Download Report",
                    data=report_html.encode(),
                    file_name=filename,
                    mime="text/html",
                )

        spacer(0.5)

        tab1, tab2 = st.tabs(["AI Visibility Report", "Competitor Analysis"])
        with tab1:
            render_visibility_tab(brand_name, results)
        with tab2:
            render_competitor_tab(brand_name, results)


if __name__ == "__main__":
    main()
