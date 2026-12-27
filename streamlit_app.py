"""RoadScope — An Interactive Road Trip Experience · Streamlit UI."""
from pathlib import Path
import base64
import html
import io
import json
import logging
import uuid

import streamlit as st
import streamlit.components.v1 as components
from inference import decode, predict

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
LABELS = {"dry": "Kering", "wet": "Basah", "fresh_snow": "Salju baru"}
CLASS_DESC = {
    "dry": "Aspal kering bertekstur tajam tanpa kilau genangan.",
    "wet": "Permukaan gelap dengan pantulan air dan kilau lembap.",
    "fresh_snow": "Lapisan salju terang yang menutupi tekstur jalan.",
}
COLORS = {"dry": "#d59b4e", "wet": "#6b99ab", "fresh_snow": "#9f84cf"}
METRICS = {"CNN": (78.46, 78.09, 0.4797), "MobileNetV2": (80.90, 80.94, 0.4300)}
PAGES = ("Ringkasan", "Analisis foto", "Evaluasi model", "Dataset", "Metodologi")
PAGE_NUMS = ("01", "02", "03", "04", "05")
CAR_POSITIONS = ("10%", "30%", "50%", "70%", "90%")

# Palette tuple:
# (ink, muted, rose, rose_deep, pink, pink_soft, cream, paper, lilac, mint, yellow, line, gingham)
THEMES = {
    "Blush Pink": (
        "#3b2038", "#6d4b63", "#b83f73", "#8c2954", "#fad0e1", "#fff0f6",
        "#fff7ee", "#fffdf9", "#e8dcfa", "#dbebc8", "#fff0bd", "#e5c3d2", "#e88bb1",
    ),
    "Lavender": (
        "#312247", "#614e7c", "#7447a6", "#553080", "#e7d8fa", "#f5efff",
        "#faf6ff", "#fffdfe", "#dfd2f8", "#dbebc8", "#fff0be", "#d2c2ea", "#a282d4",
    ),
    "Matcha": (
        "#2b3827", "#566750", "#497640", "#34572c", "#dcebc8", "#f3f9ea",
        "#f9fbef", "#fefffa", "#e6def5", "#d5e7bc", "#f9ebb9", "#c4d7b0", "#89ad71",
    ),
}

st.set_page_config(
    page_title="RoadScope · An Interactive Road Trip Experience",
    page_icon="🌷",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def esc(x):
    return html.escape(str(x), quote=True)


@st.cache_data
def asset_uri(name, mime):
    return "data:" + mime + ";base64," + base64.b64encode((STATIC / name).read_bytes()).decode()


@st.cache_data
def font_faces_css():
    return "".join(
        "@font-face{font-family:" + family
        + ";src:url('" + asset_uri("fonts/" + filename, "font/ttf")
        + "');font-weight:" + weight
        + ";font-style:" + italic
        + ";font-display:swap}"
        for family, filename, weight, italic in [
            ("RoadFraunces", "Fraunces_700Bold.ttf", "700", "normal"),
            ("RoadFraunces", "Fraunces_400Regular_Italic.ttf", "400", "italic"),
            ("RoadNunito", "Nunito_400Regular.ttf", "400", "normal"),
            ("RoadNunito", "Nunito_700Bold.ttf", "700", "normal"),
        ]
    )


@st.cache_data
def style_assets():
    return font_faces_css() + (STATIC / "scrapbook.css").read_text(encoding="utf-8")


def raw(markup):
    st.markdown(markup, unsafe_allow_html=True)


def go(page, example=None):
    st.session_state.page = page
    st.session_state.transition = uuid.uuid4().hex
    if example:
        choose_example(example)


def choose_example(key):
    st.session_state.photo = (STATIC / "examples" / (key + ".jpg")).read_bytes()
    st.session_state.filename = key + ".jpg (contoh)"
    st.session_state.result = None
    st.session_state.upload_version += 1


def reset_photo():
    st.session_state.photo = None
    st.session_state.filename = ""
    st.session_state.result = None
    st.session_state.upload_version += 1


def receive_upload():
    f = st.session_state.get("upload_" + str(st.session_state.upload_version))
    if f is not None:
        st.session_state.photo = f.getvalue()
        st.session_state.filename = f.name
        st.session_state.result = None
        st.session_state.upload_version += 1


for key, val in {
    "page": "Ringkasan",
    "transition": uuid.uuid4().hex,
    "motion": True,
    "theme": "Blush Pink",
    "photo": None,
    "filename": "",
    "result": None,
    "upload_version": 0,
}.items():
    if key not in st.session_state:
        st.session_state[key] = val


# ---------- Inline SVG Artworks ----------
def svg_car(body="#f6a7c8", accent="#b83f73", puff=True):
    puff_svg = (
        '<circle cx="6" cy="27" r="3.8" fill="#ffffff" opacity="0.85"/>'
        '<circle cx="1.5" cy="24" r="2.3" fill="#fff0f6" opacity="0.72"/>'
        if puff else ""
    )
    return (
        '<svg viewBox="0 0 84 48" width="100%" height="100%" aria-hidden="true">'
        + puff_svg
        + '<path d="M16 29 Q16 14 31 11 L48 11 Q60 11 66 21 L75 23 Q79 24 79 30 L79 35 Q79 37 76 37 L14 37 Q12 37 12 34 Z" '
        + f'fill="{body}" stroke="#3b2038" stroke-width="2.2" stroke-linejoin="round"/>'
        + '<path d="M30 14 L46 14 Q54 14 58 22 L24 22 Q25 16 30 14 Z" fill="#fffdf9" stroke="#3b2038" stroke-width="1.8"/>'
        + '<line x1="41" y1="14" x2="41" y2="22" stroke="#3b2038" stroke-width="1.6"/>'
        + '<circle cx="74" cy="29" r="2.8" fill="#fff0bd" stroke="#3b2038" stroke-width="1.3"/>'
        + f'<path d="M36 28.5 C36 26.5 39 25.5 40 27.5 C41 25.5 44 26.5 44 28.5 C44 31 40 33 40 33 C40 33 36 31 36 28.5 Z" fill="{accent}"/>'
        + '<circle cx="26" cy="37" r="6.5" fill="#3b2038"/><circle cx="26" cy="37" r="2.7" fill="#fffdf9"/>'
        + '<circle cx="62" cy="37" r="6.5" fill="#3b2038"/><circle cx="62" cy="37" r="2.7" fill="#fffdf9"/>'
        + '</svg>'
    )


def svg_cinema_scenery(pink, lilac, mint, yellow, rose):
    return (
        '<svg class="cinema-svg" viewBox="0 0 480 170" aria-hidden="true">'
        f'<circle cx="406" cy="34" r="18" fill="{yellow}" opacity="0.95"/>'
        '<path d="M68 38 Q78 22 96 26 Q108 16 124 26 Q138 26 138 38 Z" fill="#fffdf9" opacity="0.88"/>'
        '<path d="M292 28 Q300 16 316 20 Q328 12 342 20 Q352 20 352 28 Z" fill="#fffdf9" opacity="0.82"/>'
        f'<path d="M0 150 Q105 78 220 118 T480 96 L480 170 L0 170 Z" fill="{lilac}" opacity="0.58"/>'
        f'<path d="M0 156 Q135 104 275 130 T480 116 L480 170 L0 170 Z" fill="{mint}" opacity="0.72"/>'
        f'<circle cx="88" cy="96" r="13" fill="{pink}" stroke="#3b2038" stroke-width="1.5"/>'
        '<rect x="86" y="108" width="4" height="12" fill="#7c5667"/>'
        f'<circle cx="388" cy="78" r="12" fill="{pink}" stroke="#3b2038" stroke-width="1.5"/>'
        '<rect x="386" y="89" width="4" height="11" fill="#7c5667"/>'
        '<path d="M26 134 C122 134, 152 46, 240 72 C330 98, 362 42, 454 50" fill="none" stroke="#553e52" stroke-width="20" stroke-linecap="round"/>'
        '<path class="cinema-dash" d="M26 134 C122 134, 152 46, 240 72 C330 98, 362 42, 454 50" fill="none" stroke="#fff7ee" stroke-width="2.8" stroke-linecap="round"/>'
        f'<circle cx="26" cy="134" r="6" fill="{rose}" stroke="#fffdf9" stroke-width="2"/>'
        f'<circle cx="454" cy="50" r="7" fill="{rose}" stroke="#fffdf9" stroke-width="2"/>'
        '</svg>'
    )


def svg_weather_icon(cls_key, size=46):
    if cls_key == "dry":
        return (
            f'<svg viewBox="0 0 56 56" width="{size}" height="{size}" aria-hidden="true">'
            '<g class="sun-spin" stroke="#dfa042" stroke-width="3" stroke-linecap="round">'
            '<line x1="28" y1="4" x2="28" y2="11"/><line x1="28" y1="45" x2="28" y2="52"/>'
            '<line x1="4" y1="28" x2="11" y2="28"/><line x1="45" y1="28" x2="52" y2="28"/>'
            '<line x1="11" y1="11" x2="16" y2="16"/><line x1="40" y1="40" x2="45" y2="45"/>'
            '<line x1="45" y1="11" x2="40" y2="16"/><line x1="16" y1="40" x2="11" y2="45"/>'
            '</g>'
            '<circle cx="28" cy="28" r="13" fill="#ffd97d" stroke="#8a5a20" stroke-width="2"/>'
            '<circle cx="23.5" cy="27" r="1.4" fill="#3b2038"/><circle cx="32.5" cy="27" r="1.4" fill="#3b2038"/>'
            '<circle cx="21" cy="29.5" r="1.8" fill="#f598b4" opacity="0.78"/><circle cx="35" cy="29.5" r="1.8" fill="#f598b4" opacity="0.78"/>'
            '<path d="M25.2 30.2 Q28 32.8 30.8 30.2" fill="none" stroke="#3b2038" stroke-width="1.6" stroke-linecap="round"/>'
            '</svg>'
        )
    if cls_key == "wet":
        return (
            f'<svg viewBox="0 0 56 56" width="{size}" height="{size}" aria-hidden="true">'
            '<path d="M15 33 Q9 33 9 27 Q9 21 15 20 Q17 12 26 12 Q35 12 38 19 Q46 19 46 26 Q46 33 39 33 Z" fill="#d9ecf7" stroke="#456c80" stroke-width="2" stroke-linejoin="round"/>'
            '<circle cx="23" cy="24" r="1.3" fill="#3b2038"/><circle cx="31" cy="24" r="1.3" fill="#3b2038"/>'
            '<path d="M25 27 Q27 29 29 27" fill="none" stroke="#3b2038" stroke-width="1.5" stroke-linecap="round"/>'
            '<path d="M18 39 C18 39 15 44 18 46 C21 44 18 39 18 39 Z" fill="#739eac"/>'
            '<path d="M28 41 C28 41 25 46 28 48 C31 46 28 41 28 41 Z" fill="#6b99ab"/>'
            '<path d="M38 39 C38 39 35 44 38 46 C41 44 38 39 38 39 Z" fill="#9a8ec9"/>'
            '</svg>'
        )
    return (
        f'<svg viewBox="0 0 56 56" width="{size}" height="{size}" aria-hidden="true">'
        '<g class="sun-spin" stroke="#856eb8" stroke-width="2.6" stroke-linecap="round">'
        '<line x1="28" y1="8" x2="28" y2="48"/><line x1="8" y1="28" x2="48" y2="28"/>'
        '<line x1="14" y1="14" x2="42" y2="42"/><line x1="42" y1="14" x2="14" y2="42"/>'
        '</g>'
        '<circle cx="28" cy="28" r="6" fill="#f3eeff" stroke="#856eb8" stroke-width="2"/>'
        '<circle cx="28" cy="11" r="2.2" fill="#b39bda"/><circle cx="28" cy="45" r="2.2" fill="#b39bda"/>'
        '<circle cx="11" cy="28" r="2.2" fill="#b39bda"/><circle cx="45" cy="28" r="2.2" fill="#b39bda"/>'
        '</svg>'
    )


def svg_roadblock():
    return (
        '<svg viewBox="0 0 60 56" width="52" height="48" style="flex-shrink:0" aria-hidden="true">'
        '<rect x="12" y="18" width="4" height="30" rx="2" fill="#7a4c5e"/>'
        '<rect x="44" y="18" width="4" height="30" rx="2" fill="#7a4c5e"/>'
        '<rect x="6" y="12" width="48" height="16" rx="5" fill="#fffdf9" stroke="#b83f73" stroke-width="2.2"/>'
        '<path d="M14 13 L22 27 M26 13 L34 27 M38 13 L46 27" stroke="#f097b5" stroke-width="4.5" stroke-linecap="round"/>'
        '<circle cx="30" cy="44" r="5" fill="#ffe0ea" stroke="#b83f73" stroke-width="1.8"/>'
        '<line x1="30" y1="41.5" x2="30" y2="44.8" stroke="#b83f73" stroke-width="1.8" stroke-linecap="round"/>'
        '<circle cx="30" cy="46.6" r="0.8" fill="#b83f73"/>'
        '</svg>'
    )


def svg_chapter_art(kind, rose, pink, lilac, mint, yellow):
    if kind == "inspect":
        return (
            '<svg viewBox="0 0 118 94" width="100%" height="100%" aria-hidden="true">'
            f'<rect x="14" y="24" width="88" height="56" rx="15" fill="#fffdf9" stroke="#3b2038" stroke-width="2.2"/>'
            f'<path d="M36 24 L43 13 L72 13 L79 24 Z" fill="{pink}" stroke="#3b2038" stroke-width="2"/>'
            f'<circle cx="58" cy="52" r="19" fill="{lilac}" stroke="#3b2038" stroke-width="2.2"/>'
            f'<circle cx="58" cy="52" r="10" fill="{rose}" opacity="0.84"/>'
            '<circle cx="62" cy="48" r="3.2" fill="#fff"/>'
            f'<circle cx="87" cy="36" r="4.5" fill="{yellow}" stroke="#3b2038" stroke-width="1.5"/>'
            '</svg>'
        )
    if kind == "eval":
        return (
            '<svg viewBox="0 0 118 94" width="100%" height="100%" aria-hidden="true">'
            f'<rect x="14" y="14" width="90" height="68" rx="14" fill="#fffdf9" stroke="#3b2038" stroke-width="2"/>'
            f'<rect x="27" y="44" width="15" height="26" rx="4" fill="{pink}" stroke="#3b2038" stroke-width="1.6"/>'
            f'<rect x="51" y="30" width="15" height="40" rx="4" fill="{mint}" stroke="#3b2038" stroke-width="1.6"/>'
            f'<rect x="75" y="24" width="15" height="46" rx="4" fill="{lilac}" stroke="#3b2038" stroke-width="1.6"/>'
            f'<path d="M30 38 L58 24 L82 18" fill="none" stroke="{rose}" stroke-width="2.4" stroke-dasharray="4 3"/>'
            f'<circle cx="82" cy="18" r="4.5" fill="{yellow}" stroke="{rose}" stroke-width="1.8"/>'
            '</svg>'
        )
    if kind == "album":
        return (
            '<svg viewBox="0 0 118 94" width="100%" height="100%" aria-hidden="true">'
            f'<rect x="12" y="18" width="54" height="58" rx="6" fill="#fffdf9" stroke="#3b2038" stroke-width="2" transform="rotate(-9 39 47)"/>'
            f'<rect x="18" y="24" width="42" height="34" rx="3" fill="{yellow}" transform="rotate(-9 39 47)"/>'
            f'<rect x="48" y="18" width="54" height="58" rx="6" fill="#fffdf9" stroke="#3b2038" stroke-width="2" transform="rotate(8 75 47)"/>'
            f'<rect x="54" y="24" width="42" height="34" rx="3" fill="{mint}" transform="rotate(8 75 47)"/>'
            f'<circle cx="58" cy="16" r="6" fill="{rose}" stroke="#fffdf9" stroke-width="2"/>'
            '</svg>'
        )
    return (
        '<svg viewBox="0 0 118 94" width="100%" height="100%" aria-hidden="true">'
        f'<path d="M12 22 L40 14 L76 24 L104 16 L104 74 L76 82 L40 72 L12 80 Z" fill="#fffdf9" stroke="#3b2038" stroke-width="2" stroke-linejoin="round"/>'
        '<line x1="40" y1="14" x2="40" y2="72" stroke="#e5c3d2" stroke-width="1.6"/>'
        '<line x1="76" y1="24" x2="76" y2="82" stroke="#e5c3d2" stroke-width="1.6"/>'
        f'<path d="M22 62 Q50 30 64 49 T94 32" fill="none" stroke="{rose}" stroke-width="2.8" stroke-dasharray="5 4"/>'
        f'<circle cx="22" cy="62" r="5" fill="{mint}" stroke="#3b2038" stroke-width="1.6"/>'
        f'<circle cx="94" cy="32" r="5.5" fill="{yellow}" stroke="{rose}" stroke-width="2"/>'
        '</svg>'
    )


def weather_particles_html(cls_key, soft=False):
    if not st.session_state.motion:
        return ""
    if cls_key == "dry":
        motes = "".join(
            f'<i class="sun-mote" style="--x:{8 + (i * 13) % 86}%;--y:{10 + (i * 19) % 74}%;--s:{7 + (i % 4) * 3}px;--d:{(i % 5) * 0.42:.2f}s"></i>'
            for i in range(9 if soft else 15)
        )
        return f'<div class="fx-layer" aria-hidden="true"><div class="sun-beam"></div>{motes}</div>'
    if cls_key == "wet":
        drops = "".join(
            f'<i class="rain-drop" style="--x:{5 + (i * 6) % 92}%;--h:{12 + (i % 4) * 4}px;--t:{0.88 + (i % 5) * 0.14:.2f}s;--d:{(i % 7) * 0.16:.2f}s"></i>'
            for i in range(12 if soft else 22)
        )
        ripples = "".join(
            f'<i class="rain-ripple" style="--x:{14 + i * 24}%;--d:{i * 0.52:.2f}s"></i>'
            for i in range(4)
        )
        return f'<div class="fx-layer" aria-hidden="true">{drops}{ripples}</div>'
    flakes = "".join(
        f'<i class="snow-flake" style="--x:{5 + (i * 7) % 91}%;--s:{11 + (i % 4) * 3}px;--t:{2.7 + (i % 5) * 0.48:.2f}s;--d:{(i % 8) * 0.34:.2f}s">❄</i>'
        for i in range(9 if soft else 16)
    )
    return f'<div class="fx-layer" aria-hidden="true">{flakes}</div>'


# ---------- Top Floating Route Navigation + Collapsible Passport Sidebar ----------
ink, muted, rose, rose_deep, pink, pink_soft, cream, paper, lilac, mint, yellow, line, gingham = THEMES[st.session_state.theme]
active_idx = PAGES.index(st.session_state.page)

# Top Floating Route Navigation Bar (100% Native Streamlit State + Theme HUD Popover)
with st.container(key="route_nav_shell"):
    top_l, top_r = st.columns([4.4, 1.3], vertical_alignment="center")
    with top_l:
        raw(
            '<div class="studio-brand">'
            '<div class="studio-emblem">' + svg_car(pink, "#ffffff", puff=False) + '</div>'
            '<div class="studio-brand-text"><strong>RoadScope</strong><small>An Interactive Road Trip Experience · UAP 2026</small></div>'
            '</div>'
        )
    with top_r:
        with st.popover("Tema · " + st.session_state.theme, use_container_width=True):
            st.selectbox("Palet warna", list(THEMES), key="theme")
            # Refresh theme variables immediately after selectbox interaction
            ink, muted, rose, rose_deep, pink, pink_soft, cream, paper, lilac, mint, yellow, line, gingham = THEMES[st.session_state.theme]
            raw(
                '<div class="palette-swatches" aria-hidden="true">'
                f'<span style="background:{pink}"></span>'
                f'<span style="background:{lilac}"></span>'
                f'<span style="background:{cream}"></span>'
                f'<span style="background:{mint}"></span>'
                f'<span style="background:{ink}"></span>'
                f'<small>{esc(st.session_state.theme)}</small>'
                '</div>'
            )
            st.toggle("Animasi halaman", key="motion")

    # Visual mini highway track with car parked directly above the active stop
    raw(
        '<div class="route-rail-wrap" aria-hidden="true">'
        '<svg class="route-rail-svg" viewBox="0 0 1000 28" preserveAspectRatio="none">'
        '<line x1="40" y1="18" x2="960" y2="18" stroke="#553e52" stroke-width="7" stroke-linecap="round" opacity="0.22"/>'
        f'<line class="route-rail-dash" x1="40" y1="18" x2="960" y2="18" stroke="{rose}" stroke-width="2" stroke-linecap="round" opacity="0.72"/>'
        f'<circle cx="100" cy="18" r="4.5" fill="{rose if active_idx == 0 else line}"/>'
        f'<circle cx="300" cy="18" r="4.5" fill="{rose if active_idx == 1 else line}"/>'
        f'<circle cx="500" cy="18" r="4.5" fill="{rose if active_idx == 2 else line}"/>'
        f'<circle cx="700" cy="18" r="4.5" fill="{rose if active_idx == 3 else line}"/>'
        f'<circle cx="900" cy="18" r="4.5" fill="{rose if active_idx == 4 else line}"/>'
        '</svg>'
        f'<div class="route-mini-car" style="--car-pos:{CAR_POSITIONS[active_idx]}">' + svg_car(pink, rose, puff=False) + '</div>'
        '</div>'
    )

    nav_cols = st.columns(5)
    for i, (col, page) in enumerate(zip(nav_cols, PAGES)):
        with col:
            st.button(
                f"{PAGE_NUMS[i]} · {page}",
                key="route_nav_" + str(i),
                use_container_width=True,
                type="primary" if st.session_state.page == page else "secondary",
                on_click=go,
                args=(page,),
            )

# Minimalist Collapsible Passport Sidebar (optional quick reference & author passport)
with st.sidebar:
    raw(
        '<div class="passport-header"><strong>Paspor Perjalanan</strong><small>RoadScope · UAP ML 2026</small></div>'
        '<div class="sidebar-label">Lompat ke Bab</div>'
    )
    for i, page in enumerate(PAGES):
        st.button(
            f"{PAGE_NUMS[i]} · {page}",
            key="side_nav_" + str(i),
            use_container_width=True,
            type="primary" if st.session_state.page == page else "secondary",
            on_click=go,
            args=(page,),
        )
    raw(
        '<div class="sidebar-label">Identitas Penulis</div>'
        '<div class="passport-card">'
        '<b>Asa Saila Rahma</b>'
        '202310370311201<br>Program Studi Informatika<br>Universitas Muhammadiyah Malang'
        '<div class="passport-stamp" aria-hidden="true">UMM<br>\'26</div>'
        '</div>'
    )

# Inject theme CSS variables, cursors, and animation toggle state
cursor = asset_uri("cursors/pink-arrow.png", "image/png")
pointer = asset_uri("cursors/pink-pointer.png", "image/png")
extra = (
    f":root{{--primary-color:{rose};--ink:{ink};--muted:{muted};--rose:{rose};--rose-deep:{rose_deep};"
    f"--pink:{pink};--pink-soft:{pink_soft};--cream:{cream};--paper:{paper};"
    f"--lilac:{lilac};--mint:{mint};--yellow:{yellow};--line:{line};--gingham:{gingham}}}"
    f'@media(pointer:fine){{[data-testid="stAppViewContainer"]{{cursor:url(\'{cursor}\') 1 1,auto}}'
    f'button,a,[role="button"]{{cursor:url(\'{pointer}\') 6 1,pointer!important}}}}'
)
if not st.session_state.motion:
    extra += (
        "*,*::before,*::after{animation:none!important;transition:none!important}"
        ".cinema-opening,.trans-rip,.trans-car,.trans-flip,.confetti,.count-preview,.fx-layer{display:none!important}"
        ".count-real{opacity:1!important}.scroll-glide{transform:none!important}"
    )
raw("<style>" + style_assets() + extra + "</style>")

# Opening Cinematic (once per session) & Varied Theatrical Page Transitions
if st.session_state.get("last_transition") != st.session_state.transition:
    first_open = not st.session_state.get("opening_seen", False)
    if st.session_state.motion:
        if first_open:
            raw(
                f'<div class="cinema-opening" aria-hidden="true" data-transition="{st.session_state.transition}">'
                '<div class="cinema-compass"></div>'
                '<div class="cinema-stage">'
                '<div class="cinema-scenery">'
                + svg_cinema_scenery(pink, lilac, mint, yellow, rose)
                + '<div class="cinema-car">' + svg_car(pink, rose, puff=True) + '</div>'
                + '</div>'
                '<div class="cinema-badge">✦ Welcome Aboard · UAP 2026</div>'
                '<div class="cinema-title">RoadScope</div>'
                '<div class="cinema-sub">An Interactive Road Trip Experience</div>'
                '<div class="cinema-stroke"></div>'
                '</div></div>'
            )
        elif active_idx in (1, 4):
            raw(
                f'<div class="trans-car" aria-hidden="true" data-transition="{st.session_state.transition}">'
                '<div class="trans-car-curtain"></div>'
                '<div class="trans-car-stripe"></div>'
                '<div class="trans-car-zoom">' + svg_car(pink, rose, puff=True) + '</div>'
                f'<div class="trans-stamp"><small>Next Stop · {PAGE_NUMS[active_idx]}</small><strong>{esc(st.session_state.page)} ✦</strong></div>'
                '</div>'
            )
        elif active_idx == 2:
            raw(
                f'<div class="trans-flip" aria-hidden="true" data-transition="{st.session_state.transition}">'
                '<div class="trans-flip-sheet"></div>'
                f'<div class="trans-stamp"><small>Notebook · {PAGE_NUMS[active_idx]}</small><strong>{esc(st.session_state.page)} ✦</strong></div>'
                '</div>'
            )
        else:
            tone_cls = " tone-mint" if active_idx == 3 else ""
            raw(
                f'<div class="trans-rip{tone_cls}" aria-hidden="true" data-transition="{st.session_state.transition}">'
                f'<div class="trans-stamp"><small>Chapter {PAGE_NUMS[active_idx]}</small><strong>{esc(st.session_state.page)} ✦</strong></div>'
                '</div>'
            )
    st.session_state.opening_seen = True
    st.session_state.last_transition = st.session_state.transition


# ---------- Shared Editorial Helpers ----------
def chapter_banner(chapter_no, title, description, art_kind, tone=""):
    raw(
        f'<div class="editorial-chapter-banner {tone}">'
        '<div>'
        f'<div class="chapter-pill">✦ Stop {esc(chapter_no)} · Road Trip Experience</div>'
        f'<h1>{esc(title)}</h1>'
        f'<p>{esc(description)}</p>'
        '</div>'
        f'<div class="chapter-art">{svg_chapter_art(art_kind, rose, pink, lilac, mint, yellow)}</div>'
        '</div>'
    )


def editorial_divider(kicker, title, tag=""):
    tag_html = f'<span class="ed-tag">{esc(tag)}</span>' if tag else ""
    raw(
        '<div class="editorial-divider scroll-glide">'
        f'<div><span class="ed-kicker">{esc(kicker)}</span><h2>{esc(title)}</h2></div>'
        + tag_html + '</div>'
    )


def stat_stamp_html(label, number, caption, tone, tilt_cls=""):
    num_text = str(number)
    counter_data = num_text.replace(".", "")
    count_html = ""
    if counter_data.isdigit():
        count_html = f'<span class="count-preview" aria-hidden="true" style="--goal:{int(counter_data)}"></span>'
    elif num_text.endswith("%") and num_text[:-1].replace(",", "").isdigit():
        whole = int(num_text.split(",")[0].rstrip("%"))
        count_html = f'<span class="count-preview count-percent" aria-hidden="true" style="--goal:{whole}"></span>'
    has_counter = " has-counter" if count_html and st.session_state.motion else ""
    value_html = f'<strong class="stat-number{has_counter}"><span class="count-real">{esc(number)}</span>{count_html}</strong>'
    return (
        f'<div class="stat-stamp {tone} {tilt_cls}">'
        f'<label>{esc(label)}</label>{value_html}<small>{esc(caption)}</small>'
        '</div>'
    )


def scrap_polaroid(key, asym_cls="", tape_cls="", count_badge=""):
    badge = f'<span class="album-stamp-pill">{esc(count_badge)}</span>' if count_badge else ""
    chip_icon = {"dry": "☀", "wet": "☂", "fresh_snow": "❄"}[key]
    return (
        f'<div class="scrap-polaroid {asym_cls}">'
        f'<i class="washi {tape_cls}"></i>'
        + badge
        + f'<div class="photo-window"><img src="{asset_uri("examples/" + key + ".jpg", "image/jpeg")}" alt="Contoh jalan {LABELS[key]}"></div>'
        + f'<div class="album-meta"><h3>{LABELS[key]}</h3><span class="weather-chip {key}">{chip_icon} {LABELS[key]}</span></div>'
        + f'<p class="album-desc">{esc(CLASS_DESC[key])}</p>'
        + '</div>'
    )


def journal_table(headers, rows, numeric_cols=(), total_last=False):
    th = "".join(f'<th class="{"num" if i in numeric_cols else ""}">{esc(h)}</th>' for i, h in enumerate(headers))
    body = []
    for idx, r in enumerate(rows):
        row_cls = ' class="row-total"' if total_last and idx == len(rows) - 1 else ""
        tds = "".join(f'<td class="{"num" if i in numeric_cols else ""}">{esc(cell)}</td>' for i, cell in enumerate(r))
        body.append(f"<tr{row_cls}>{tds}</tr>")
    return '<div class="journal-table-wrap"><table class="journal-table"><thead><tr>' + th + '</tr></thead><tbody>' + "".join(body) + '</tbody></table></div>'


def bars(rows):
    return "".join(
        f'<div class="score-row" style="--row-delay:{i * 0.10:.2f}s">'
        f'<span>{esc(label)}</span>'
        f'<div class="score-track" role="meter" aria-label="{esc(label)}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{value:.2f}">'
        f'<i style="--w:{max(0, min(value, 100)):.2f}%;--bar:{color}"></i></div>'
        f'<b>{value:.2f}%</b></div>'
        for i, (label, value, color) in enumerate(rows)
    )


# ---------- Bespoke Self-Contained Interactive Visual Stages ----------
def render_scenic_hero_stage():
    """Full-bleed 6-layer interactive parallax road-trip world + clickable peeling stickers."""
    dry_uri = asset_uri("examples/dry.jpg", "image/jpeg")
    wet_uri = asset_uri("examples/wet.jpg", "image/jpeg")
    snow_uri = asset_uri("examples/fresh_snow.jpg", "image/jpeg")
    motion_js = "true" if st.session_state.motion else "false"
    fonts = font_faces_css()

    stage_html = f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><style>
{fonts}
:root{{
  --ink:{ink};--muted:{muted};--rose:{rose};--rose-deep:{rose_deep};
  --pink:{pink};--pink-soft:{pink_soft};--cream:{cream};--paper:{paper};
  --lilac:{lilac};--mint:{mint};--yellow:{yellow};--line:{line};--gingham:{gingham};
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:RoadNunito,Arial,sans-serif;color:var(--ink);background:transparent;overflow:hidden}}
.stage{{
  position:relative;width:100%;height:560px;border-radius:30px;overflow:hidden;
  border:1.5px solid var(--line);
  background:linear-gradient(180deg,color-mix(in srgb,var(--pink) 58%,#fff6f0) 0%,var(--cream) 48%,color-mix(in srgb,var(--mint) 46%,var(--cream)) 100%);
  box-shadow:0 18px 40px rgba(84,34,65,0.12);
}}
.sky-sun{{
  position:absolute;right:12%;top:7%;width:128px;height:128px;border-radius:50%;
  background:radial-gradient(circle,var(--yellow) 32%,color-mix(in srgb,var(--yellow) 45%,transparent) 68%,transparent 100%);
  pointer-events:none;transition:transform .25s ease-out;
}}
.sun-core{{
  position:absolute;inset:28px;border-radius:50%;background:var(--yellow);
  box-shadow:0 0 32px rgba(255,222,126,0.9);
}}
.scene-svg{{
  position:absolute;inset:0;width:100%;height:100%;pointer-events:none;
}}
.layer{{transition:transform .22s ease-out;transform-origin:center}}
.cloud-drift{{animation:drift 22s ease-in-out infinite alternate}}
.cloud-drift.slow{{animation-duration:30s;animation-direction:alternate-reverse}}
.road-dash{{stroke-dasharray:18 14;animation:dash 1.25s linear infinite}}
.star-twinkle{{animation:twinkle 2.6s ease-in-out infinite alternate}}
@keyframes drift{{from{{transform:translateX(-18px)}}to{{transform:translateX(22px)}}}}
@keyframes dash{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-64}}}}
@keyframes twinkle{{from{{opacity:.38;transform:scale(.82)}}to{{opacity:1;transform:scale(1.16)}}}}

.content-grid{{
  position:relative;z-index:6;display:grid;grid-template-columns:1.12fr .95fr;
  gap:22px;align-items:start;padding:34px 40px 0 42px;
}}
.kicker{{
  display:inline-flex;align-items:center;gap:8px;padding:6px 15px;border-radius:999px;
  background:rgba(255,253,249,0.92);border:1.5px dashed var(--rose);
  font-size:11px;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:var(--rose);
  box-shadow:0 4px 12px rgba(84,34,65,0.08);
}}
h1{{
  font-family:RoadFraunces,Georgia,serif;font-size:clamp(2.3rem,4.7vw,4.05rem);
  line-height:.98;letter-spacing:-.045em;color:var(--ink);margin:14px 0 12px;
}}
.em{{position:relative;display:inline-block;font-style:italic;color:var(--rose)}}
.em::after{{
  content:"";position:absolute;left:-3px;right:-3px;bottom:-3px;height:11px;
  background:var(--yellow);border-radius:99px;z-index:-1;transform:rotate(-1.8deg);
}}
.lead{{
  max-width:490px;font-size:15px;line-height:1.58;color:var(--ink);
  background:rgba(255,253,249,0.72);backdrop-filter:blur(4px);
  padding:11px 15px;border-radius:16px;border:1px solid color-mix(in srgb,var(--line) 65%,transparent);
}}
.sticker-bar{{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}}
.peel{{
  position:relative;cursor:pointer;border:2px solid var(--paper);
  padding:9px 18px 9px 14px;border-radius:16px 16px 5px 16px;
  background:linear-gradient(135deg,var(--yellow),color-mix(in srgb,var(--pink) 55%,#fff));
  color:var(--ink);font:800 12.5px RoadNunito,sans-serif;
  box-shadow:0 7px 16px rgba(84,34,65,0.14);overflow:hidden;
  transition:transform .24s cubic-bezier(.2,.9,.3,1.3),box-shadow .24s ease;
}}
.peel.mint{{background:linear-gradient(135deg,var(--mint),color-mix(in srgb,var(--yellow) 45%,#fff))}}
.peel.lilac{{background:linear-gradient(135deg,var(--lilac),color-mix(in srgb,var(--pink) 42%,#fff))}}
.peel::after{{
  content:"";position:absolute;right:0;bottom:0;width:14px;height:14px;
  background:linear-gradient(135deg,rgba(255,255,255,.94) 48%,rgba(120,62,95,.22) 52%,transparent 56%);
  border-top-left-radius:4px;transition:width .24s ease,height .24s ease;
}}
.peel:hover{{transform:translateY(-4px) rotate(-2deg) scale(1.04);box-shadow:0 14px 24px rgba(84,34,65,.2)}}
.peel:hover::after,.peel.active::after{{width:24px;height:24px}}
.peel.active{{outline:2px solid var(--rose);outline-offset:2px}}

.sticker-bubble{{
  margin-top:11px;min-height:38px;padding:9px 14px;border-radius:14px;
  background:var(--paper);border:1.5px dashed var(--rose);color:var(--ink);
  font-size:12.5px;line-height:1.45;box-shadow:0 8px 18px rgba(84,34,65,0.11);
  display:flex;align-items:center;gap:8px;max-width:490px;
}}
.sticker-bubble b{{color:var(--rose)}}

.collage{{position:relative;height:300px;transition:transform .2s ease-out}}
.pol{{
  position:absolute;width:186px;padding:8px 8px 22px;background:#fffefa;
  border:1px solid var(--line);border-radius:4px;
  box-shadow:0 14px 26px rgba(84,34,65,0.19);
  transition:transform .28s cubic-bezier(.2,.9,.3,1.25),box-shadow .28s ease;
}}
.pol img{{display:block;width:100%;height:112px;object-fit:cover;border-radius:2px}}
.pol span{{display:flex;justify-content:space-between;align-items:center;padding-top:6px;font:700 13px RoadFraunces,serif;color:var(--ink)}}
.pol span i{{font-style:normal;font:800 10px RoadNunito,sans-serif;color:var(--rose);background:var(--pink-soft);padding:2px 7px;border-radius:99px}}
.tape{{
  position:absolute;top:-10px;left:50%;width:72px;height:18px;transform:translateX(-50%) rotate(-3deg);
  background:repeating-linear-gradient(90deg,color-mix(in srgb,var(--gingham) 46%,transparent) 0 6px,transparent 6px 12px),
             repeating-linear-gradient(0deg,color-mix(in srgb,var(--gingham) 42%,transparent) 0 6px,transparent 6px 12px),
             color-mix(in srgb,var(--pink) 72%,#fff);
  box-shadow:0 2px 5px rgba(84,34,65,.15);
}}
.p1{{top:14px;left:10%;transform:rotate(-9deg);z-index:1}}
.p2{{top:4px;right:6%;transform:rotate(10deg);z-index:2}}
.p3{{top:114px;left:30%;transform:rotate(-3deg);z-index:3}}
.pol:hover{{z-index:12;box-shadow:0 22px 38px rgba(84,34,65,.28)}}
.p1:hover{{transform:rotate(-2deg) translateY(-10px) scale(1.06)}}
.p2:hover{{transform:rotate(2deg) translateY(-10px) scale(1.06)}}
.p3:hover{{transform:rotate(0deg) translateY(-10px) scale(1.07)}}

.stamp{{
  position:absolute;top:-4px;right:-2px;z-index:5;padding:7px 11px;
  background:var(--paper);border:2px dotted var(--rose);border-radius:5px;
  transform:rotate(9deg);text-align:center;box-shadow:0 6px 14px rgba(84,34,65,.14);
}}
.stamp b{{display:block;font:700 12px RoadFraunces,serif;color:var(--rose)}}
.stamp small{{font:800 9px RoadNunito,sans-serif;letter-spacing:.08em;color:var(--muted)}}

.km-sign{{
  position:absolute;bottom:14px;left:28px;z-index:7;
  display:flex;gap:8px;flex-wrap:wrap;
}}
.km-pill{{
  padding:5px 11px;border-radius:999px;background:rgba(255,253,249,0.92);
  border:1px dashed var(--line);font-size:11px;font-weight:800;color:var(--ink);
  box-shadow:0 4px 10px rgba(84,34,65,.08);
}}
.no-motion *{{animation:none!important;transition:none!important}}

@media(max-width:860px){{
  .stage{{height:540px}}
  .content-grid{{grid-template-columns:1fr;padding:20px 18px 0;gap:12px}}
  h1{{font-size:2.15rem;margin:9px 0 8px}}
  .lead{{font-size:13px;padding:8px 12px}}
  .sticker-bar{{margin-top:10px;gap:6px}}
  .peel{{padding:6px 12px;font-size:11px}}
  .sticker-bubble{{font-size:11.5px;padding:7px 11px;margin-top:8px}}
  .collage{{height:132px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:4px}}
  .pol{{position:relative;top:auto;left:auto;right:auto;width:100%;padding:5px 5px 10px}}
  .pol img{{height:68px}}
  .pol span{{font-size:11px}}
  .pol span i{{display:none}}
  .p1{{transform:rotate(-2.5deg)}}.p2{{transform:rotate(2deg)}}.p3{{transform:rotate(-1.5deg)}}
  .stamp{{display:none}}
  .km-sign{{left:14px;bottom:10px}}
  .km-pill{{font-size:10px;padding:4px 8px}}
}}
</style></head>
<body class="{'' if st.session_state.motion else 'no-motion'}">
<div class="stage" id="heroStage">
  <div class="sky-sun" id="sunLayer"><div class="sun-core"></div></div>
  <svg class="scene-svg" viewBox="0 0 1200 560" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
    <defs>
      <linearGradient id="mtn1" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{lilac}" stop-opacity="0.88"/><stop offset="100%" stop-color="{pink}" stop-opacity="0.32"/></linearGradient>
      <linearGradient id="hill1" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{mint}" stop-opacity="0.92"/><stop offset="100%" stop-color="{cream}" stop-opacity="0.72"/></linearGradient>
      <linearGradient id="hill2" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{pink}" stop-opacity="0.52"/><stop offset="100%" stop-color="{yellow}" stop-opacity="0.56"/></linearGradient>
    </defs>
    <!-- Layer 1: Clouds & Stars -->
    <g class="layer" id="cloudLayer">
      <g class="cloud-drift"><path d="M90 105 Q102 82 128 88 Q144 72 168 88 Q186 88 186 105 Z" fill="#fffdf9" opacity="0.86"/><path d="M590 78 Q604 58 626 64 Q644 50 666 64 Q682 64 682 78 Z" fill="#fffdf9" opacity="0.82"/></g>
      <g class="cloud-drift slow"><path d="M880 112 Q894 90 918 95 Q936 80 960 95 Q978 95 978 112 Z" fill="#fffdf9" opacity="0.84"/><path d="M360 66 Q370 50 388 54 Q400 44 416 54 Q428 54 428 66 Z" fill="#fffdf9" opacity="0.75"/></g>
      <text class="star-twinkle" x="515" y="106" fill="{rose}" font-size="22">✦</text>
      <text class="star-twinkle" x="765" y="88" fill="{rose}" font-size="16">✧</text>
      <text class="star-twinkle" x="1125" y="138" fill="{rose}" font-size="20">✦</text>
    </g>
    <!-- Layer 2: Distant Lavender Mountains -->
    <g class="layer" id="mtnLayer">
      <path d="M-40 430 Q120 278 270 356 Q415 244 590 342 Q760 236 935 338 Q1070 264 1240 348 L1240 560 L-40 560 Z" fill="url(#mtn1)"/>
      <path d="M-40 442 Q260 368 580 412 T1240 388 L1240 560 L-40 560 Z" fill="#fffdf9" opacity="0.34"/>
    </g>
    <!-- Layer 3: Rolling Matcha & Blossom Hills + Miniature Trees -->
    <g class="layer" id="hillLayer">
      <path d="M-40 462 Q190 364 430 426 T920 392 T1240 436 L1240 560 L-40 560 Z" fill="url(#hill1)"/>
      <path d="M-40 494 Q280 430 610 476 T1240 456 L1240 560 L-40 560 Z" fill="url(#hill2)"/>
      <!-- Cute Blossom & Pine Trees -->
      <g stroke="#3b2038" stroke-width="1.5">
        <rect x="116" y="406" width="5" height="18" fill="#7c5667" stroke="none"/><circle cx="118" cy="396" r="15" fill="{pink}"/>
        <rect x="148" y="414" width="4" height="14" fill="#7c5667" stroke="none"/><circle cx="150" cy="406" r="11" fill="{yellow}"/>
        <rect x="466" y="410" width="5" height="16" fill="#7c5667" stroke="none"/><circle cx="468" cy="400" r="13" fill="{pink}"/>
        <rect x="742" y="394" width="5" height="19" fill="#7c5667" stroke="none"/><circle cx="744" cy="383" r="16" fill="{pink}"/>
        <rect x="774" y="404" width="4" height="15" fill="#7c5667" stroke="none"/><circle cx="776" cy="396" r="11" fill="{lilac}"/>
        <rect x="1038" y="398" width="5" height="18" fill="#7c5667" stroke="none"/><circle cx="1040" cy="387" r="14" fill="{pink}"/>
        <!-- Tiny Signpost -->
        <rect x="296" y="392" width="4" height="28" fill="#553e52" stroke="none"/>
        <rect x="278" y="384" width="40" height="14" rx="5" fill="{paper}"/>
      </g>
    </g>
    <!-- Layer 4: Winding Perspective Highway -->
    <g class="layer" id="roadLayer">
      <path d="M-30 514 C230 432, 410 538, 665 466 C880 404, 1020 498, 1235 446" fill="none" stroke="#fffdf9" stroke-width="46" stroke-linecap="round" opacity="0.65"/>
      <path id="heroRoadPath" d="M-30 514 C230 432, 410 538, 665 466 C880 404, 1020 498, 1235 446" fill="none" stroke="#553e52" stroke-width="34" stroke-linecap="round"/>
      <path class="road-dash" d="M-30 514 C230 432, 410 538, 665 466 C880 404, 1020 498, 1235 446" fill="none" stroke="#fff7ee" stroke-width="3.6" stroke-linecap="round"/>
      <!-- Animated Kawaii Hero Car following exact road spline -->
      <g id="heroCar" transform="translate(260,476)">
        <g transform="translate(-42,-36)">
          <circle id="puff1" cx="4" cy="28" r="4.5" fill="#ffffff" opacity="0.86"/>
          <circle id="puff2" cx="-3" cy="24" r="3" fill="{pink}" opacity="0.72"/>
          <path d="M16 29 Q16 14 31 11 L48 11 Q60 11 66 21 L75 23 Q79 24 79 30 L79 35 Q79 37 76 37 L14 37 Q12 37 12 34 Z" fill="{pink}" stroke="#3b2038" stroke-width="2.2" stroke-linejoin="round"/>
          <path d="M30 14 L46 14 Q54 14 58 22 L24 22 Q25 16 30 14 Z" fill="#fffdf9" stroke="#3b2038" stroke-width="1.8"/>
          <line x1="41" y1="14" x2="41" y2="22" stroke="#3b2038" stroke-width="1.6"/>
          <circle cx="74" cy="29" r="3" fill="{yellow}" stroke="#3b2038" stroke-width="1.3"/>
          <path d="M36 28.5 C36 26.5 39 25.5 40 27.5 C41 25.5 44 26.5 44 28.5 C44 31 40 33 40 33 C40 33 36 31 36 28.5 Z" fill="{rose}"/>
          <circle cx="26" cy="37" r="6.8" fill="#3b2038"/><circle cx="26" cy="37" r="2.8" fill="#fffdf9"/>
          <circle cx="62" cy="37" r="6.8" fill="#3b2038"/><circle cx="62" cy="37" r="2.8" fill="#fffdf9"/>
        </g>
      </g>
    </g>
  </svg>

  <div class="content-grid">
    <div>
      <div class="kicker">✦ Chapter 01 · Interactive Road Trip Experience</div>
      <h1>Every road<br>tells a <span class="em">story.</span></h1>
      <p class="lead">Jelajahi identifikasi kondisi permukaan jalan <b>Kering</b>, <b>Basah</b>, dan <b>Salju baru</b> dengan dua model deep learning — <b>CNN</b> dan <b>MobileNetV2</b> — dalam jurnal perjalanan interaktif.</p>
      <div class="sticker-bar">
        <button class="peel active" data-msg="<b>8.999 citra bersih</b> dari Mendeley Data v3 (1 duplikat identik dihapus via audit SHA-256).">✦ 8.999 Citra</button>
        <button class="peel mint" data-msg="<b>MobileNetV2 unggul (+2,44 pp):</b> akurasi 80,90% &amp; Macro-F1 80,94% dibanding CNN 78,46%.">◎ CNN vs MobileNetV2</button>
        <button class="peel lilac" data-msg="<b>Validator road_guard.py:</b> menyaring screenshot, dokumen, &amp; citra non-jalan sebelum prediksi.">✧ 3 Kelas + Guard</button>
      </div>
      <div class="sticker-bubble" id="stickerBubble"><span>✦</span><span><b>8.999 citra bersih</b> dari Mendeley Data v3 (1 duplikat identik dihapus via audit SHA-256).</span></div>
    </div>

    <div class="collage" id="collageLayer">
      <div class="pol p1"><i class="tape"></i><img src="{dry_uri}" alt="Jalan Kering"><span>Kering <i>01</i></span></div>
      <div class="pol p2"><i class="tape"></i><img src="{wet_uri}" alt="Jalan Basah"><span>Basah <i>02</i></span></div>
      <div class="pol p3"><i class="tape"></i><img src="{snow_uri}" alt="Jalan Salju baru"><span>Salju baru <i>03</i></span></div>
      <div class="stamp"><b>ROADSCOPE</b><small>UMM · ML 2026</small></div>
    </div>
  </div>

  <div class="km-sign">
    <span class="km-pill">KM 01 · Kering</span>
    <span class="km-pill">KM 02 · Basah</span>
    <span class="km-pill">KM 03 · Salju Baru</span>
  </div>
</div>
<script>
const MOTION = {motion_js};
const bubble = document.getElementById("stickerBubble");
document.querySelectorAll(".peel").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll(".peel").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    bubble.innerHTML = "<span>✦</span><span>" + btn.dataset.msg + "</span>";
  }});
}});

if (MOTION) {{
  // Smooth spline car cruising along exact S-curve SVG road
  const path = document.getElementById("heroRoadPath");
  const car = document.getElementById("heroCar");
  const total = path.getTotalLength();
  let start = null;
  const dur = 13500;
  function tick(ts) {{
    if (!start) start = ts;
    const p = ((ts - start) % dur) / dur;
    const d = p * total;
    const pt = path.getPointAtLength(d);
    const pt2 = path.getPointAtLength(Math.min(total, d + 4));
    const ang = Math.atan2(pt2.y - pt.y, pt2.x - pt.x) * 180 / Math.PI;
    const bob = Math.sin(ts / 110) * 1.6;
    car.setAttribute("transform", `translate(${{pt.x.toFixed(1)}},${{(pt.y + bob).toFixed(1)}}) rotate(${{ang.toFixed(1)}})`);
    requestAnimationFrame(tick);
  }}
  requestAnimationFrame(tick);

  // Subtle multi-layer desktop mouse parallax
  const stage = document.getElementById("heroStage");
  const layers = [
    [document.getElementById("sunLayer"), 10],
    [document.getElementById("cloudLayer"), 14],
    [document.getElementById("mtnLayer"), 9],
    [document.getElementById("hillLayer"), 16],
    [document.getElementById("collageLayer"), 18],
  ];
  stage.addEventListener("mousemove", (e) => {{
    const r = stage.getBoundingClientRect();
    const nx = (e.clientX - r.left) / r.width - 0.5;
    const ny = (e.clientY - r.top) / r.height - 0.5;
    layers.forEach(([el, amp]) => {{
      if (el) el.style.transform = `translate(${{(nx * amp).toFixed(1)}}px, ${{(ny * amp * 0.5).toFixed(1)}}px)`;
    }});
  }});
  stage.addEventListener("mouseleave", () => {{
    layers.forEach(([el]) => {{ if (el) el.style.transform = ""; }});
  }});
}}
</script>
</body></html>"""
    components.html(stage_html, height=568, scrolling=False)


def render_eval_interactive_board():
    """Interactive academic research notebook visualization with hover tooltips (exact real metrics)."""
    motion_js = "true" if st.session_state.motion else "false"
    fonts = font_faces_css()
    board_html = f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><style>
{fonts}
:root{{
  --ink:{ink};--muted:{muted};--rose:{rose};--pink:{pink};--cream:{cream};
  --paper:{paper};--lilac:{lilac};--mint:{mint};--yellow:{yellow};--line:{line};
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:RoadNunito,Arial,sans-serif;color:var(--ink);background:transparent;overflow:hidden}}
.board{{
  position:relative;width:100%;height:392px;border-radius:26px;padding:22px 24px 20px 44px;
  background:
    linear-gradient(90deg,transparent 30px,color-mix(in srgb,var(--rose) 28%,transparent) 30px 31.5px,transparent 31.5px),
    repeating-linear-gradient(0deg,transparent 0 28px,color-mix(in srgb,var(--line) 36%,transparent) 28px 29px),
    var(--paper);
  border:1.5px solid var(--line);box-shadow:0 14px 30px rgba(84,34,65,0.09);
  display:grid;grid-template-columns:1fr 1.25fr;gap:22px;align-items:center;
}}
.holes{{position:absolute;left:10px;top:24px;bottom:24px;display:flex;flex-direction:column;justify-content:space-between}}
.holes i{{width:12px;height:12px;border-radius:50%;background:var(--cream);border:1.5px solid var(--line);display:block}}
.kicker{{font-size:10.5px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--rose)}}
h3{{font-family:RoadFraunces,Georgia,serif;font-size:21px;margin:2px 0 12px;color:var(--ink)}}
.gauges{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px}}
.g-box{{
  padding:12px;border-radius:18px;background:var(--cream);border:1.5px solid var(--line);
  text-align:center;transition:transform .2s ease;
}}
.g-box:hover{{transform:translateY(-3px)}}
.g-box svg{{width:86px;height:86px;display:block;margin:0 auto 6px}}
.g-bg{{fill:none;stroke:color-mix(in srgb,var(--line) 70%,#fff);stroke-width:9}}
.g-arc{{fill:none;stroke-width:9;stroke-linecap:round;transform:rotate(-90deg);transform-origin:43px 43px;transition:stroke-dashoffset 1s cubic-bezier(.2,.8,.2,1)}}
.g-box strong{{display:block;font:700 22px RoadFraunces,serif;color:var(--ink)}}
.g-box small{{display:block;font-size:11px;font-weight:800;color:var(--muted)}}
.loss-strip{{
  display:flex;justify-content:space-between;align-items:center;padding:10px 14px;
  border-radius:14px;background:color-mix(in srgb,var(--yellow) 52%,var(--paper));
  border:1px dashed var(--line);font-size:12.5px;font-weight:800;
}}
.chart-head{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap}}
.filters{{display:flex;gap:6px}}
.fbtn{{
  cursor:pointer;padding:5px 11px;border-radius:99px;border:1.5px solid var(--line);
  background:var(--paper);color:var(--ink);font:800 11px RoadNunito,sans-serif;transition:all .18s ease;
}}
.fbtn.active{{background:var(--rose);color:#fff;border-color:var(--rose)}}
.bar-group{{margin-bottom:13px}}
.bg-label{{display:flex;justify-content:space-between;font-size:12px;font-weight:800;margin-bottom:5px}}
.pair{{display:grid;gap:5px}}
.track-row{{display:grid;grid-template-columns:84px 1fr 48px;align-items:center;gap:8px;cursor:pointer;padding:2px 4px;border-radius:8px;transition:background .15s}}
.track-row:hover{{background:color-mix(in srgb,var(--pink) 34%,transparent)}}
.track-row span{{font-size:11.5px;font-weight:700;color:var(--muted)}}
.track{{height:12px;border-radius:99px;background:color-mix(in srgb,var(--line) 46%,var(--cream));overflow:hidden;padding:2px}}
.fill{{height:100%;border-radius:99px;width:0;transition:width .9s cubic-bezier(.2,.78,.2,1)}}
.fill.cnn{{background:#ce80a4}}.fill.mob{{background:#7ea66b}}
.track-row b{{font-size:12px;text-align:right;font-variant-numeric:tabular-nums}}
.tip{{
  margin-top:8px;padding:9px 13px;border-radius:13px;background:var(--cream);
  border:1.5px dashed var(--rose);font-size:12px;line-height:1.45;color:var(--ink);
}}
.tip b{{color:var(--rose)}}
.hidden{{display:none}}
@media(max-width:740px){{
  .board{{height:auto;min-height:392px;grid-template-columns:1fr;padding:16px 14px 16px 18px;background-image:none}}
  .holes{{display:none}}
}}
</style></head><body>
<div class="board">
  <div class="holes" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
  <div>
    <div class="kicker">✦ Test Set · 1.351 Citra</div>
    <h3>Akurasi &amp; Loss Model</h3>
    <div class="gauges">
      <div class="g-box">
        <svg viewBox="0 0 86 86"><circle class="g-bg" cx="43" cy="43" r="34"/><circle class="g-arc" id="arcCnn" cx="43" cy="43" r="34" stroke="#ce80a4" stroke-dasharray="213.6" stroke-dashoffset="213.6"/></svg>
        <small>CNN (dari awal)</small><strong>78,46%</strong><small>Macro-F1 78,09%</small>
      </div>
      <div class="g-box">
        <svg viewBox="0 0 86 86"><circle class="g-bg" cx="43" cy="43" r="34"/><circle class="g-arc" id="arcMob" cx="43" cy="43" r="34" stroke="#7ea66b" stroke-dasharray="213.6" stroke-dashoffset="213.6"/></svg>
        <small>MobileNetV2 ✦</small><strong>80,90%</strong><small>Macro-F1 80,94%</small>
      </div>
    </div>
    <div class="loss-strip"><span>Test Loss</span><span>CNN: 0,4797 · MobileNetV2: <b>0,4300</b></span></div>
  </div>
  <div>
    <div class="chart-head">
      <div><div class="kicker">✦ Perbandingan F1 per Kelas</div><h3 style="margin-bottom:0">Detail Interaktif</h3></div>
      <div class="filters">
        <button class="fbtn active" data-f="all">Semua</button>
        <button class="fbtn" data-f="cnn">CNN</button>
        <button class="fbtn" data-f="mob">MobileNetV2</button>
      </div>
    </div>
    <div id="barsMount"></div>
    <div class="tip" id="tipBox">Arahkan kursor atau klik baris di atas untuk melihat <b>Precision, Recall, F1, dan Support</b> asli.</div>
  </div>
</div>
<script>
const MOTION = {motion_js};
const DATA = [
  {{cls:"Kering", support:450, cnn:{{p:"0.7311",r:"0.6222",f:67.23}}, mob:{{p:"0.6996",r:"0.7867",f:74.06}}}},
  {{cls:"Basah", support:450, cnn:{{p:"0.7271",r:"0.7933",f:75.88}}, mob:{{p:"0.8010",r:"0.7067",f:75.09}}}},
  {{cls:"Salju baru", support:451, cnn:{{p:"0.8868",r:"0.9379",f:91.16}}, mob:{{p:"0.9397",r:"0.9335",f:93.66}}}}
];
const mount = document.getElementById("barsMount");
const tip = document.getElementById("tipBox");
function renderBars(filter) {{
  mount.innerHTML = DATA.map(d => `
    <div class="bar-group">
      <div class="bg-label"><span>${{d.cls}}</span><span style="color:var(--muted)">Support: ${{d.support}}</span></div>
      <div class="pair">
        <div class="track-row ${{filter==='mob'?'hidden':''}}" data-info="<b>CNN · ${{d.cls}}</b> — Precision ${{d.cnn.p}} · Recall ${{d.cnn.r}} · F1 ${{(d.cnn.f/100).toFixed(4)}} (Support ${{d.support}})">
          <span>CNN</span><div class="track"><div class="fill cnn" data-w="${{d.cnn.f}}%"></div></div><b>${{d.cnn.f.toFixed(2)}}%</b>
        </div>
        <div class="track-row ${{filter==='cnn'?'hidden':''}}" data-info="<b>MobileNetV2 · ${{d.cls}}</b> — Precision ${{d.mob.p}} · Recall ${{d.mob.r}} · F1 ${{(d.mob.f/100).toFixed(4)}} (Support ${{d.support}})">
          <span>MobileNetV2</span><div class="track"><div class="fill mob" data-w="${{d.mob.f}}%"></div></div><b>${{d.mob.f.toFixed(2)}}%</b>
        </div>
      </div>
    </div>`).join("");
  mount.querySelectorAll(".track-row").forEach(row => {{
    const show = () => tip.innerHTML = row.dataset.info;
    row.addEventListener("mouseenter", show);
    row.addEventListener("click", show);
  }});
  requestAnimationFrame(() => {{
    mount.querySelectorAll(".fill").forEach(el => {{
      if (!MOTION) el.style.transition = "none";
      el.style.width = el.dataset.w;
    }});
  }});
}}
document.querySelectorAll(".fbtn").forEach(b => b.addEventListener("click", () => {{
  document.querySelectorAll(".fbtn").forEach(x => x.classList.remove("active"));
  b.classList.add("active");
  renderBars(b.dataset.f);
}}));
renderBars("all");
const circ = 213.6;
setTimeout(() => {{
  if (!MOTION) {{
    document.getElementById("arcCnn").style.transition = "none";
    document.getElementById("arcMob").style.transition = "none";
  }}
  document.getElementById("arcCnn").style.strokeDashoffset = (circ * (1 - 0.7846)).toFixed(1);
  document.getElementById("arcMob").style.strokeDashoffset = (circ * (1 - 0.8090)).toFixed(1);
}}, MOTION ? 80 : 0);
</script>
</body></html>"""
    components.html(board_html, height=404, scrolling=False)


def render_methodology_map_stage():
    """Interactive 4-stop road trip map where a kawaii car cruises smoothly along the exact SVG spline."""
    motion_js = "true" if st.session_state.motion else "false"
    fonts = font_faces_css()
    map_html = f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><style>
{fonts}
:root{{
  --ink:{ink};--muted:{muted};--rose:{rose};--rose-deep:{rose_deep};
  --pink:{pink};--pink-soft:{pink_soft};--cream:{cream};--paper:{paper};
  --lilac:{lilac};--mint:{mint};--yellow:{yellow};--line:{line};
}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:RoadNunito,Arial,sans-serif;color:var(--ink);background:transparent;overflow:hidden}}
.map-box{{
  position:relative;width:100%;height:420px;border-radius:28px;overflow:hidden;padding:18px 22px 18px;
  background:
    radial-gradient(circle at 12% 16%,color-mix(in srgb,var(--yellow) 48%,transparent) 0%,transparent 42%),
    radial-gradient(circle at 88% 76%,color-mix(in srgb,var(--lilac) 48%,transparent) 0%,transparent 44%),
    linear-gradient(155deg,var(--paper),var(--cream));
  border:1.5px solid var(--line);box-shadow:0 16px 34px rgba(84,34,65,0.1);
  display:flex;flex-direction:column;justify-content:space-between;
}}
.map-top{{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}}
.map-kicker{{font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--rose)}}
.controls{{display:flex;gap:6px;flex-wrap:wrap}}
.stop-btn{{
  cursor:pointer;padding:6px 12px;border-radius:999px;border:1.5px solid var(--line);
  background:var(--paper);color:var(--ink);font:800 11.5px RoadNunito,sans-serif;transition:all .18s ease;
}}
.stop-btn:hover{{border-color:var(--rose);transform:translateY(-2px)}}
.stop-btn.active{{background:var(--rose);color:#fff;border-color:var(--rose)}}
.svg-wrap{{position:relative;flex:1;display:flex;align-items:center;min-height:180px}}
svg{{width:100%;height:190px;display:block}}
.road-dash{{stroke-dasharray:12 10;animation:dash 1.3s linear infinite}}
@keyframes dash{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-44}}}}
.wp{{cursor:pointer}}
.wp-ring{{transition:r .25s ease,opacity .25s ease}}
.detail-bar{{
  display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:16px;
  padding:14px 18px;border-radius:18px;background:var(--paper);border:1.5px dashed var(--rose);
  box-shadow:0 8px 20px rgba(84,34,65,0.08);
}}
.detail-badge{{
  padding:7px 14px;border-radius:12px;background:var(--pink-soft);border:1.5px solid var(--rose);
  font:800 12px RoadNunito,sans-serif;color:var(--rose-deep);text-transform:uppercase;letter-spacing:.08em;
}}
.detail-body h4{{font-family:RoadFraunces,Georgia,serif;font-size:19px;color:var(--ink);margin-bottom:2px}}
.detail-body p{{font-size:13px;color:var(--muted);line-height:1.45}}
.detail-meta{{font-size:11.5px;font-weight:800;color:var(--rose);background:var(--cream);padding:6px 12px;border-radius:99px;border:1px solid var(--line);white-space:nowrap}}
.no-motion .road-dash{{animation:none!important}}
@media(max-width:720px){{
  .map-box{{height:420px;padding:14px}}
  svg{{height:150px}}
  .detail-bar{{grid-template-columns:1fr;gap:8px;padding:12px}}
  .detail-meta{{justify-self:start}}
}}
</style></head>
<body class="{'' if st.session_state.motion else 'no-motion'}">
<div class="map-box">
  <div class="map-top">
    <span class="map-kicker">✦ Peta Perjalanan Sistem · Klik Pemberhentian</span>
    <div class="controls">
      <button class="stop-btn active" data-i="0">01 · Guard</button>
      <button class="stop-btn" data-i="1">02 · Resize</button>
      <button class="stop-btn" data-i="2">03 · Model</button>
      <button class="stop-btn" data-i="3">04 · Hasil</button>
      <button class="stop-btn" id="autoBtn">⏯ Auto</button>
    </div>
  </div>
  <div class="svg-wrap">
    <svg viewBox="0 0 920 190" preserveAspectRatio="xMidYMid meet" aria-hidden="true">
      <!-- Topographic Pastel Accents & Hills -->
      <path d="M40 165 Q210 95 420 140 T880 125" fill="none" stroke="{line}" stroke-width="1.5" stroke-dasharray="4 6"/>
      <circle cx="150" cy="146" r="28" fill="{mint}" opacity="0.52"/>
      <circle cx="460" cy="42" r="26" fill="{lilac}" opacity="0.50"/>
      <circle cx="760" cy="148" r="30" fill="{pink}" opacity="0.52"/>
      <circle cx="290" cy="40" r="10" fill="{yellow}" stroke="#3b2038" stroke-width="1.4"/>
      <circle cx="635" cy="150" r="9" fill="{mint}" stroke="#3b2038" stroke-width="1.4"/>
      <!-- Winding Road -->
      <path d="M72 126 C210 126, 240 46, 366 68 C490 90, 520 142, 646 106 C748 76, 796 52, 856 76" fill="none" stroke="#fffdf9" stroke-width="34" stroke-linecap="round" opacity="0.8"/>
      <path id="methRoad" d="M72 126 C210 126, 240 46, 366 68 C490 90, 520 142, 646 106 C748 76, 796 52, 856 76" fill="none" stroke="#553e52" stroke-width="24" stroke-linecap="round"/>
      <path class="road-dash" d="M72 126 C210 126, 240 46, 366 68 C490 90, 520 142, 646 106 C748 76, 796 52, 856 76" fill="none" stroke="#fff7ee" stroke-width="3" stroke-linecap="round"/>
      <!-- 4 Waypoints -->
      <g id="wpGroup"></g>
      <!-- Moving Kawaii Car -->
      <g id="methCar" transform="translate(96,124)">
        <g transform="translate(-36,-32) scale(0.86)">
          <circle cx="4" cy="28" r="4" fill="#ffffff" opacity="0.85"/>
          <path d="M16 29 Q16 14 31 11 L48 11 Q60 11 66 21 L75 23 Q79 24 79 30 L79 35 Q79 37 76 37 L14 37 Q12 37 12 34 Z" fill="{pink}" stroke="#3b2038" stroke-width="2.3" stroke-linejoin="round"/>
          <path d="M30 14 L46 14 Q54 14 58 22 L24 22 Q25 16 30 14 Z" fill="#fffdf9" stroke="#3b2038" stroke-width="1.8"/>
          <circle cx="74" cy="29" r="3" fill="{yellow}" stroke="#3b2038" stroke-width="1.4"/>
          <path d="M36 28.5 C36 26.5 39 25.5 40 27.5 C41 25.5 44 26.5 44 28.5 C44 31 40 33 40 33 C40 33 36 31 36 28.5 Z" fill="{rose}"/>
          <circle cx="26" cy="37" r="6.8" fill="#3b2038"/><circle cx="26" cy="37" r="2.8" fill="#fffdf9"/>
          <circle cx="62" cy="37" r="6.8" fill="#3b2038"/><circle cx="62" cy="37" r="2.8" fill="#fffdf9"/>
        </g>
      </g>
    </svg>
  </div>
  <div class="detail-bar">
    <div class="detail-badge" id="dBadge">Stop 01</div>
    <div class="detail-body">
      <h4 id="dTitle">Pemeriksaan awal</h4>
      <p id="dDesc">Validasi format (JPG/PNG/WEBP), resolusi, tekstur, pola screenshot/dokumen, serta jarak ke 1.500 referensi jalan.</p>
    </div>
    <div class="detail-meta" id="dMeta">road_guard.py</div>
  </div>
</div>
<script>
const MOTION = {motion_js};
const STOPS = [
  {{frac:0.05, badge:"Stop 01", title:"Pemeriksaan awal", desc:"Validasi format (JPG/PNG/WEBP), resolusi, tekstur, pola screenshot/dokumen, serta jarak Euclidean ke 1.500 referensi jalan.", meta:"road_guard.py"}},
  {{frac:0.35, badge:"Stop 02", title:"Preprocessing", desc:"EXIF transpose ke RGB lalu resize bilinear TensorFlow menjadi 160 × 160 piksel tanpa augmentasi acak saat inferensi.", meta:"160 × 160 RGB"}},
  {{frac:0.68, badge:"Stop 03", title:"Inferensi dua model", desc:"Menjalankan CNN (dari awal) dan MobileNetV2 (transfer learning) dengan bobot asli yang dimuat menggunakan cache.", meta:"CNN + MobileNetV2"}},
  {{frac:0.95, badge:"Stop 04", title:"Hasil & status", desc:"Menghitung probabilitas Softmax 3 kelas, membandingkan kesepakatan model (agree / uncertain / disagree), dan ekspor JSON.", meta:"Softmax 3 Kelas"}}
];
const road = document.getElementById("methRoad");
const total = road.getTotalLength();
const wpGroup = document.getElementById("wpGroup");
const car = document.getElementById("methCar");
let active = 0;
let autoDrive = MOTION;
let progress = STOPS[0].frac;
let target = STOPS[0].frac;

// Draw 4 interactive waypoints directly on the curve
STOPS.forEach((s, idx) => {{
  const pt = road.getPointAtLength(s.frac * total);
  const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
  g.setAttribute("class", "wp");
  g.innerHTML = `<circle class="wp-ring" id="ring${{idx}}" cx="${{pt.x.toFixed(1)}}" cy="${{pt.y.toFixed(1)}}" r="20" fill="{rose}" opacity="0.22"/>
    <circle id="dot${{idx}}" cx="${{pt.x.toFixed(1)}}" cy="${{pt.y.toFixed(1)}}" r="15" fill="{rose}" stroke="#fffdf9" stroke-width="3"/>
    <text x="${{pt.x.toFixed(1)}}" y="${{(pt.y+4.5).toFixed(1)}}" fill="#ffffff" font-family="RoadNunito,sans-serif" font-size="12" font-weight="800" text-anchor="middle">0${{idx+1}}</text>`;
  g.addEventListener("click", () => selectStop(idx, false));
  wpGroup.appendChild(g);
}});

function setCar(frac) {{
  const d = Math.max(0, Math.min(1, frac)) * total;
  const pt = road.getPointAtLength(d);
  const pt2 = road.getPointAtLength(Math.min(total, d + 4));
  const ang = Math.atan2(pt2.y - pt.y, pt2.x - pt.x) * 180 / Math.PI;
  car.setAttribute("transform", `translate(${{pt.x.toFixed(1)}},${{pt.y.toFixed(1)}}) rotate(${{ang.toFixed(1)}})`);
}}

function highlight(idx) {{
  active = idx;
  const s = STOPS[idx];
  document.getElementById("dBadge").textContent = s.badge;
  document.getElementById("dTitle").textContent = s.title;
  document.getElementById("dDesc").textContent = s.desc;
  document.getElementById("dMeta").textContent = s.meta;
  document.querySelectorAll(".stop-btn[data-i]").forEach(b => b.classList.toggle("active", Number(b.dataset.i) === idx));
  STOPS.forEach((_, i) => {{
    document.getElementById("ring"+i).setAttribute("r", i === idx ? "24" : "18");
    document.getElementById("ring"+i).setAttribute("opacity", i === idx ? "0.34" : "0.10");
  }});
}}

function selectStop(idx, keepAuto) {{
  autoDrive = !!keepAuto;
  target = STOPS[idx].frac;
  highlight(idx);
  if (!MOTION) {{ progress = target; setCar(progress); }}
  updateAutoLabel();
}}

const autoBtn = document.getElementById("autoBtn");
function updateAutoLabel() {{ autoBtn.textContent = autoDrive ? "⏸ Pause" : "▶ Auto"; }}
autoBtn.addEventListener("click", () => {{ if (!MOTION) return; autoDrive = !autoDrive; updateAutoLabel(); }});
document.querySelectorAll(".stop-btn[data-i]").forEach(b => b.addEventListener("click", () => selectStop(Number(b.dataset.i), false)));

highlight(0);
setCar(progress);
updateAutoLabel();

if (MOTION) {{
  let last = performance.now();
  function loop(now) {{
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (autoDrive) {{
      progress += dt * 0.085;
      if (progress > 1.0) progress = 0.02;
      let nearest = 0, best = 9;
      STOPS.forEach((s, i) => {{ const diff = Math.abs(progress - s.frac); if (diff < best) {{ best = diff; nearest = i; }} }});
      if (nearest !== active) highlight(nearest);
    }} else {{
      progress += (target - progress) * Math.min(1, dt * 5.2);
    }}
    setCar(progress);
    requestAnimationFrame(loop);
  }}
  requestAnimationFrame(loop);
}}
</script>
</body></html>"""
    components.html(map_html, height=432, scrolling=False)


# ---------- Page 1: Ringkasan (Immersive Scenic Road-Trip World) ----------
def overview():
    render_scenic_hero_stage()
    raw('<div class="trapezoid-cue"><span>↓ Mulai Perjalanan Eksperimen</span></div>')

    c1, c2 = st.columns([1, 1], gap="medium")
    with c1:
        st.button("Mulai analisis foto  →", type="primary", use_container_width=True, on_click=go, args=("Analisis foto",))
    with c2:
        st.button("Jelajahi hasil eksperimen  →", use_container_width=True, on_click=go, args=("Evaluasi model",))

    editorial_divider("Catatan Lapangan", "Eksperimen dalam angka & temuan kunci", "Test set · 1.351 citra")
    left_s, right_s = st.columns([1.35, 1], gap="large")
    with left_s:
        raw(
            '<div class="stamp-mosaic">'
            + stat_stamp_html("Citra bersih", "8.999", "1 duplikat dihapus", "butter", "tilt-a")
            + stat_stamp_html("Data uji", "1.351", "Tidak dipakai saat training", "lilac", "tilt-b")
            + stat_stamp_html("Akurasi CNN", "78,46%", "Model dari awal", "rose", "tilt-c")
            + stat_stamp_html("Akurasi MobileNetV2", "80,90%", "Transfer learning", "mint", "tilt-d")
            + '</div>'
        )
    with right_s:
        raw(
            '<div class="dispatch-card">'
            '<i class="washi mint-tape"></i>'
            '<div class="chapter-pill" style="margin-bottom:6px">✦ Field Dispatch</div>'
            '<h3>Model terbaik pada data uji: MobileNetV2</h3>'
            '<p>Transfer learning memperoleh akurasi <b>80,90%</b> (+2,44 poin persentase dibanding CNN) dan Macro-F1 <b>80,94%</b> (+2,85 poin) dengan test loss lebih rendah (<b>0,4300</b>).</p>'
            '<p style="color:var(--muted);font-size:0.86rem">Kedua model masih dapat keliru, terutama saat membedakan tekstur permukaan jalan kering dan basah.</p>'
            '<div class="dispatch-seal">✦ +2,44 pp Akurasi · −0,0497 Loss</div>'
            '</div>'
        )

    editorial_divider("Kartu Pos Medan Jalan", "Pilih contoh permukaan untuk diuji", "Klik langsung ke Stasiun Inspeksi")
    card_specs = [
        ("dry", "asym-1", "butter-tape"),
        ("wet", "asym-2", "mint-tape"),
        ("fresh_snow", "asym-3", "lilac-tape"),
    ]
    for c, (k, asym, tape) in zip(st.columns(3, gap="medium"), card_specs):
        with c:
            raw(scrap_polaroid(k, asym_cls=asym, tape_cls=tape))
            st.button("Analisis " + LABELS[k] + "  ✦", key="home_" + k, use_container_width=True, on_click=go, args=("Analisis foto", k))


# ---------- Page 2: Analisis Foto (Stasiun Inspeksi Viewfinder + Cuaca) ----------
def preview_uri(image):
    thumbnail = image.copy()
    thumbnail.thumbnail((1200, 1200))
    buf = io.BytesIO()
    thumbnail.save(buf, format="JPEG", quality=87)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def photo_preview(image=None, uri=None, filename="", stage="", progress=0, result_note=""):
    if image is None:
        return '<div class="road-photo-note">Tarik foto ke bingkai viewfinder di atas atau klik Upload untuk memulai inspeksi.</div>'
    target = '[data-testid="stFileUploaderDropzone"]'
    ratio = image.width / image.height
    fit_width = min(100.0, 100.0 * ratio / (16 / 10))
    fit_height = min(100.0, 100.0 * (16 / 10) / ratio)
    css = (
        f"{target}{{background-image:url({json.dumps(uri)})!important;"
        f"--scan-width:{fit_width:.6f}%;--scan-top:{(100 - fit_height) / 2:.6f}%;"
        f"--scan-bottom:{(100 + fit_height) / 2:.6f}%;}}"
        f'{target} [data-testid="stFileUploaderDropzoneInstructions"]{{visibility:hidden!important;}}'
        f'{target} button{{position:absolute!important;top:12px!important;left:12px!important;z-index:5;'
        'background:var(--paper)!important;color:var(--ink)!important;box-shadow:0 4px 12px rgba(59,32,56,0.22);}'
    )
    loader_html = ""
    if stage:
        css += (
            f"{target}{{animation:scan-pulse-ring 1.3s ease-in-out infinite!important;}}"
            f'{target}::before{{content:"";display:block;position:absolute;'
            'left:50%;transform:translateX(-50%);top:var(--scan-top);width:var(--scan-width);'
            'height:4px;z-index:3;border-radius:99px;background:linear-gradient(90deg,transparent,#fff8fb,var(--rose),#fff8fb,transparent);'
            'box-shadow:0 0 10px 3px var(--rose),0 0 28px 8px color-mix(in srgb,var(--pink) 85%,var(--rose));'
            'animation:native-photo-scan 1.4s ease-in-out infinite alternate;pointer-events:none;}'
            f'{target}::after{{content:{json.dumps("✦ " + stage, ensure_ascii=False)};position:absolute;'
            'left:50%;bottom:12px;transform:translateX(-50%);z-index:4;max-width:calc(100% - 24px);'
            'background:var(--paper);color:var(--ink);border:1.5px dashed var(--rose);border-radius:999px;'
            'padding:7px 15px;font-size:12px;font-weight:800;text-align:center;'
            'box-shadow:0 6px 16px rgba(59,32,56,0.2);pointer-events:none;}'
        )
        loader_html = (
            '<div class="scan-road-loader" aria-hidden="true">'
            f'<div class="scan-loader-top"><span>{esc(stage)}</span><em>{progress}%</em></div>'
            f'<div class="scan-track"><div class="scan-track-fill" style="--prog:{progress}%"></div></div>'
            '</div>'
        )
    caption = (
        f'<div class="road-photo-caption"><span title="{esc(filename)}">{esc(filename)}</span>'
        f'<small>{image.width} × {image.height} piksel · RGB</small></div>'
    )
    note = f'<div class="road-photo-note" role="status">{esc(result_note)}</div>' if result_note else ""
    status = f'<span class="road-sr-only" role="status">{esc(stage)}</span>' if stage else ""
    return "<style>" + css + "</style>" + caption + loader_html + note + status


def render_weather_banner(result):
    status = result["status"]
    cnn_r = result["results"]["CNN"]
    mob_r = result["results"]["MobileNetV2"]

    if status == "disagree":
        cnn_lbl = cnn_r["label"]
        mob_lbl = mob_r["label"]
        raw(
            '<div class="weather-stage weather-split">'
            '<div class="weather-copy">'
            '<b>Model berbeda — tanpa kesimpulan tunggal</b>'
            '<p>Kedua model memilih kelas permukaan yang berbeda. Tinjau kondisi masing-masing model di bawah dan periksa foto secara manual.</p>'
            '</div>'
            '<div class="split-compare-row">'
            f'<div class="split-pill">{svg_weather_icon(cnn_lbl, 30)}<span>CNN: {LABELS[cnn_lbl]} ({cnn_r["confidence"]*100:.1f}%)</span></div>'
            '<span class="split-vs">vs</span>'
            f'<div class="split-pill">{svg_weather_icon(mob_lbl, 30)}<span>MobileNetV2: {LABELS[mob_lbl]} ({mob_r["confidence"]*100:.1f}%)</span></div>'
            '</div>'
            '</div>'
        )
        return

    shared_cls = mob_r["label"]
    soft = status == "uncertain"
    weather_titles = {
        "dry": "Permukaan Kering · Suasana Cerah",
        "wet": "Permukaan Basah · Suasana Hujan",
        "fresh_snow": "Permukaan Salju Baru · Suasana Bersalju",
    }
    if status == "agree":
        heading = f"Model sepakat — {weather_titles[shared_cls]}"
        detail = "Kedua model memprediksi kelas yang sama. Bukan jaminan benar."
    else:
        heading = f"Confidence rendah — cenderung {LABELS[shared_cls]}"
        detail = "Setidaknya satu model di bawah 60%. Periksa kembali foto."

    soft_cls = " weather-soft" if soft else ""
    raw(
        f'<div class="weather-stage weather-{shared_cls}{soft_cls}">'
        + weather_particles_html(shared_cls, soft=soft)
        + '<div class="weather-content">'
        + f'<div class="weather-copy"><b>{esc(heading)}</b><p>{esc(detail)}</p></div>'
        + f'<div class="weather-emblem">{svg_weather_icon(shared_cls, 48)}</div>'
        + '</div></div>'
    )


def analysis():
    chapter_banner(
        "02",
        "Stasiun inspeksi foto",
        "Unggah foto permukaan jalan ke viewfinder scrapbook atau pilih sampel uji untuk inspeksi langsung CNN & MobileNetV2.",
        "inspect",
    )
    left, right = st.columns([1, 1.08], gap="large")
    image = None

    with left:
        with st.container(border=True):
            raw('<div class="viewfinder-bar"><span class="vf-rec"><i></i>VIEWFINDER · 16:10</span><span>RGB · TANPA CROP</span></div>')
            st.file_uploader(
                "Tarik foto ke bingkai atau klik Upload · JPG, PNG, WEBP (maks. 12 MB)",
                type=["jpg", "jpeg", "png", "webp"],
                key="upload_" + str(st.session_state.upload_version),
                on_change=receive_upload,
            )
            preview = st.empty()
            uri = None
            filename = st.session_state.filename
            if st.session_state.photo:
                try:
                    image = decode(st.session_state.photo)
                    uri = preview_uri(image)
                except ValueError as exc:
                    st.error(str(exc))

            def render_preview(stage="", progress=0, result_note=""):
                preview.markdown(
                    photo_preview(image, uri, filename, stage, progress, result_note),
                    unsafe_allow_html=True,
                )

            done_note = (
                "Pemeriksaan selesai."
                if st.session_state.result and st.session_state.result["status"] == "rejected"
                else "Analisis selesai."
                if st.session_state.result is not None
                else ""
            )
            render_preview(result_note=done_note)

            st.caption("Strip sampel dari dataset uji")
            for c, k in zip(st.columns(3), ("dry", "wet", "fresh_snow")):
                with c:
                    st.button(LABELS[k], key="sample_" + k, use_container_width=True, on_click=choose_example, args=(k,))

            a, b = st.columns([1, 2])
            with a:
                st.button("Reset", use_container_width=True, on_click=reset_photo)
            with b:
                run = st.button("Analisis kedua model ✦", type="primary", disabled=image is None, use_container_width=True)

            if run and image is not None:
                st.session_state.result = None
                render_preview(stage="Memeriksa karakteristik citra…", progress=42)

                def validated():
                    render_preview(stage="Menjalankan CNN + MobileNetV2…", progress=84)

                try:
                    result = predict(image, on_validated=validated)
                    st.session_state.result = result
                    if result["status"] == "agree" and st.session_state.motion:
                        pieces = "".join(
                            f'<i style="--x:{(i * 37) % 100}%;--delay:{(i % 7) * 0.075:.3f}s;'
                            f'--spin:{180 + (i % 5) * 80}deg;--confetti:{(pink, lilac, mint, yellow, rose)[i % 5]}"></i>'
                            for i in range(28)
                        )
                        raw('<div class="confetti" aria-hidden="true">' + pieces + '</div>')
                except Exception:
                    logging.exception("RoadScope inference failed")
                    st.error("Prediksi gagal. Periksa dependensi, file model, dan log terminal.")
                finally:
                    final_note = (
                        "Pemeriksaan selesai."
                        if st.session_state.result and st.session_state.result["status"] == "rejected"
                        else "Analisis selesai."
                        if st.session_state.result is not None
                        else ""
                    )
                    render_preview(result_note=final_note)

    with right:
        with st.container(border=True):
            raw('<div class="viewfinder-bar"><span>LAPORAN PEMBACAAN MODEL</span><span>CNN · MOBILENETV2</span></div>')
            result = st.session_state.result
            if result is None:
                raw(
                    '<div class="empty-log-card">'
                    '<div style="width:86px;height:50px;margin:0 auto">' + svg_car(pink, rose, puff=False) + '</div>'
                    '<h4>Siap membaca kondisi permukaan jalan</h4>'
                    '<p>Probabilitas Softmax, suasana cuaca sesuai kelas, dan perbandingan CNN vs MobileNetV2 akan muncul di sini setelah analisis dijalankan.</p>'
                    '<div class="class-legend-pills">'
                    '<span class="weather-chip dry">☀ Kering</span>'
                    '<span class="weather-chip wet">☂ Basah</span>'
                    '<span class="weather-chip fresh_snow">❄ Salju baru</span>'
                    '</div></div>'
                )
            elif result["status"] == "rejected":
                raw(
                    '<div class="rejected-stamp-card">'
                    + svg_roadblock()
                    + '<div><b>Citra tidak diteruskan ke model.</b>'
                    f'<p>{esc(result["validation"]["reason"])}</p></div>'
                    '</div>'
                )
                st.caption("Tidak ada prediksi kelas untuk gambar ini.")
            else:
                render_weather_banner(result)
                is_disagree = result["status"] == "disagree"
                for name, r in result["results"].items():
                    lbl = r["label"]
                    rows = [(LABELS[k], r["scores"][k] * 100, COLORS[k]) for k in ("dry", "wet", "fresh_snow")]
                    card_fx = weather_particles_html(lbl, soft=True) if is_disagree else ""
                    chip_icon = {"dry": "☀", "wet": "☂", "fresh_snow": "❄"}[lbl]
                    raw(
                        f'<div class="model-report-card card-fx-{lbl}">'
                        + card_fx
                        + f'<div class="model-card-head"><h3>{esc(name)}</h3><span class="acc-pill">Akurasi uji {METRICS[name][0]:.2f}%</span></div>'
                        + '<div class="verdict-row">'
                        + f'<div class="verdict-left"><span class="verdict-word">{LABELS[lbl]}</span><span class="weather-chip {lbl}">{chip_icon} {LABELS[lbl]}</span></div>'
                        + f'<span class="verdict-score">{100 * r["confidence"]:.2f}%</span>'
                        + '</div>'
                        + bars(rows)
                        + '</div>'
                    )
                st.caption("Confidence adalah skor keluaran model untuk foto ini, bukan akurasi pada foto tersebut.")
                st.download_button(
                    "Unduh hasil JSON",
                    json.dumps(result, ensure_ascii=False, indent=2),
                    "hasil_roadscope.json",
                    "application/json",
                    use_container_width=True,
                )
            st.caption("Pemeriksaan awal adalah heuristik, bukan jaminan semua objek asing akan ditolak. RoadScope bukan alat penentu keselamatan berkendara.")


# ---------- Page 3: Evaluasi Model (Open Academic Research Notebook) ----------
def evaluation():
    chapter_banner(
        "03",
        "Buku catatan evaluasi model",
        "Perbandingan kinerja CNN dan MobileNetV2 pada 1.351 citra test set yang sama dengan visualisasi interaktif & grafik asli notebook.",
        "eval",
        tone="lilac",
    )
    render_eval_interactive_board()

    editorial_divider("Analisis Eksperimen", "Ringkasan metrik & catatan penelitian", "Selisih akurasi +2,44 pp")
    a, b = st.columns([1.25, 1], gap="large")
    with a:
        raw(
            '<div class="notebook-paper">'
            '<h3 style="margin-top:0">Tabel Ringkas Test Set</h3>'
            + journal_table(
                ["Model", "Akurasi", "Macro-F1", "Test Loss"],
                [
                    ("CNN (dari awal)", "78,46%", "78,09%", "0,4797"),
                    ("MobileNetV2 (transfer)", "80,90%", "80,94%", "0,4300"),
                ],
                numeric_cols=(1, 2, 3),
            )
            + '</div>'
        )
    with b:
        raw(
            '<div class="torn-note good">'
            '<b>✦ MobileNetV2 lebih unggul.</b><br>'
            'Transfer learning memperoleh akurasi (+2,44 pp) dan Macro-F1 (+2,85 pp) lebih tinggi serta test loss lebih rendah. '
            'Selisih akurasi ini belum membuktikan signifikansi statistik.'
            '</div>'
            '<div class="torn-note neutral">'
            '<b>✧ Catatan eksperimen:</b> Kedua model lebih sulit membedakan jalan kering dan basah daripada salju baru.'
            '</div>'
        )

    editorial_divider("Lampiran Notebook Asli", "Grafik pelatihan & confusion matrix", "PNG asli · dapat diunduh")
    tabs = st.tabs(["Accuracy", "Loss", "Confusion matrix"])
    for tab, suffix in zip(tabs, ("accuracy", "loss", "matrix")):
        with tab:
            for c, model, prefix in zip(st.columns(2), METRICS, ("cnn", "mobile")):
                with c:
                    with st.container(border=True):
                        raw(f'<div class="plot-header"><span>{esc(model)}</span><span>{esc(suffix.title())}</span></div>')
                        path = STATIC / "evaluation" / (prefix + "_" + suffix + ".png")
                        st.image(str(path), use_container_width=True)
                        st.download_button(
                            "Simpan grafik " + model,
                            path.read_bytes(),
                            path.name,
                            "image/png",
                            key="plot_" + prefix + suffix,
                            use_container_width=True,
                        )
    st.caption("Grafik asli dari notebook, bukan grafik simulasi.")

    with st.expander("Classification report per kelas"):
        rows = {
            "CNN": [
                ("Kering", "0.7311", "0.6222", "0.6723", "450"),
                ("Salju baru", "0.8868", "0.9379", "0.9116", "451"),
                ("Basah", "0.7271", "0.7933", "0.7588", "450"),
            ],
            "MobileNetV2": [
                ("Kering", "0.6996", "0.7867", "0.7406", "450"),
                ("Salju baru", "0.9397", "0.9335", "0.9366", "451"),
                ("Basah", "0.8010", "0.7067", "0.7509", "450"),
            ],
        }
        for name, values in rows.items():
            st.markdown("**" + name + "**")
            raw(journal_table(["Kelas", "Precision", "Recall", "F1", "Support"], values, numeric_cols=(1, 2, 3, 4)))


# ---------- Page 4: Dataset (Asymmetric Scrapbook Photo Album) ----------
def dataset():
    chapter_banner(
        "04",
        "Album perjalanan dataset",
        "Road Surface Image Dataset with Detailed Annotations · Mendeley Data v3 (8.999 citra bersih teraudit).",
        "album",
        tone="mint",
    )
    st.link_button("Buka sumber dataset Mendeley ↗", "https://data.mendeley.com/datasets/w86hvkrzc5/3")

    editorial_divider("Album Foto Scrapbook", "Tiga kelas kondisi permukaan jalan", "Komposisi asimetris")
    album_specs = [
        ("dry", "asym-1", "butter-tape", "3.000 citra"),
        ("wet", "asym-2", "mint-tape", "3.000 citra"),
        ("fresh_snow", "asym-3", "lilac-tape", "2.999 citra"),
    ]
    for c, (k, asym, tape, badge) in zip(st.columns(3, gap="medium"), album_specs):
        with c:
            raw(scrap_polaroid(k, asym_cls=asym, tape_cls=tape, count_badge=badge))
            st.button("Coba foto " + LABELS[k] + "  ✦", key="data_" + k, use_container_width=True, on_click=go, args=("Analisis foto", k))

    editorial_divider("Tiket Distribusi", "Pembagian stratified & audit kualitas", "70% / 15% / 15%")
    raw(
        '<div class="boarding-ticket scroll-glide">'
        '<div class="ticket-head"><b>Boarding Pass · Proporsi Stratified Split</b><span>Total 8.999 citra bersih</span></div>'
        '<div class="split-ribbon"><span>70%</span><span>15%</span><span>15%</span></div>'
        '<div class="split-legend">'
        f'<span><i class="split-dot" style="background:{mint}"></i>Latih · 6.299 (70%)</span>'
        f'<span><i class="split-dot" style="background:{lilac}"></i>Validasi · 1.349 (15%)</span>'
        f'<span><i class="split-dot" style="background:{pink}"></i>Uji · 1.351 (15%)</span>'
        '</div>'
        '<div class="balance-ribbon">'
        '<div class="balance-chip b-dry"><span>☀ Kering</span><b>3.000 (33,34%)</b></div>'
        '<div class="balance-chip b-wet"><span>☂ Basah</span><b>3.000 (33,34%)</b></div>'
        '<div class="balance-chip b-snow"><span>❄ Salju baru</span><b>2.999 (33,33%)</b></div>'
        '</div></div>'
    )

    col_tbl, col_audit = st.columns([1.15, 1], gap="large")
    with col_tbl:
        raw(
            journal_table(
                ["Kelas", "Latih", "Validasi", "Uji", "Total"],
                [
                    ("Kering", "2.100", "450", "450", "3.000"),
                    ("Basah", "2.100", "450", "450", "3.000"),
                    ("Salju baru", "2.099", "449", "451", "2.999"),
                    ("Total", "6.299", "1.349", "1.351", "8.999"),
                ],
                numeric_cols=(1, 2, 3, 4),
                total_last=True,
            )
        )
        raw(
            '<div class="torn-note scroll-glide">'
            '<b>✦ Audit SHA-256:</b> satu file identik dari kelas salju baru dihapus sebelum pembagian data. '
            'Notebook juga mengecek keterbacaan dan tidak adanya overlap filepath antar-split. '
            'Hash biner tidak mendeteksi semua gambar mirip atau hasil kompresi ulang.'
            '</div>'
        )
    with col_audit:
        raw(
            '<div class="stamp-mosaic">'
            + stat_stamp_html("Subset awal", "9.000", "3 kelas seimbang", "butter", "tilt-a")
            + stat_stamp_html("Citra rusak", "0", "Pemeriksaan file", "mint", "tilt-b")
            + stat_stamp_html("Duplikat", "1", "Dihapus sebelum split", "rose", "tilt-c")
            + stat_stamp_html("Data valid", "8.999", "Siap dilatih & diuji", "lilac", "tilt-d")
            + '</div>'
        )
    st.caption("Sumber: Tong Zhao dan Yintao Wei · DOI 10.17632/w86hvkrzc5.3 · CC BY 4.0")


# ---------- Page 5: Metodologi (Interactive 4-Stop Animated Road-Trip Map) ----------
def methodology():
    chapter_banner(
        "05",
        "Peta metodologi perjalanan",
        "Ikuti perjalanan citra jalan melewati empat pemberhentian sistem, dari penyaring input hingga perbandingan probabilitas.",
        "map",
        tone="butter",
    )
    render_methodology_map_stage()

    editorial_divider("Cetak Biru Arsitektur", "CNN dari awal vs MobileNetV2", "Tanpa training ulang")
    archs = [
        (
            "CNN dari awal",
            "cnn",
            "From scratch",
            [
                "Rescaling [0, 1]",
                "Conv2D 32, 64, 128 + MaxPooling",
                "Conv2D 256 + Global Average Pooling",
                "Dense 128 ReLU + Dropout 0,30",
                "Dense 3 + Softmax",
            ],
            "421.699 parameter dilatih",
        ),
        (
            "MobileNetV2",
            "mobile",
            "Transfer learning",
            [
                "Rescaling [−1, 1]",
                "Backbone ImageNet (frozen)",
                "Global Average Pooling",
                "Dropout 0,30",
                "Dense 3 + Softmax",
            ],
            "3.843 dari 2.261.827 parameter dilatih",
        ),
    ]
    for col, (title, kind, tag, nodes, desc) in zip(st.columns(2, gap="large"), archs):
        with col:
            raw(
                f'<div class="blueprint-card {kind} scroll-glide">'
                f'<div class="blueprint-head"><h3>{esc(title)}</h3><span class="blueprint-tag">{esc(tag)}</span></div>'
                '<ul>' + "".join(f'<li>{esc(n)}</li>' for n in nodes) + '</ul>'
                f'<span class="blueprint-foot">✦ {esc(desc)}</span>'
                '</div>'
            )

    editorial_divider("Konfigurasi & Penyaring", "Parameter pelatihan & gerbang validasi", "Seed 42 · Adam")
    c_cfg, c_guard = st.columns([1.25, 1], gap="large")
    with c_cfg:
        raw(
            journal_table(
                ["Parameter", "Nilai"],
                [
                    ("Ukuran input", "160 × 160 RGB"),
                    ("Batch size", "32"),
                    ("Seed", "42"),
                    ("Optimizer", "Adam · LR 0,001"),
                    ("Epoch", "Maksimum 15 · CNN 15, MobileNetV2 9"),
                    ("Early stopping", "val_loss · patience 3 · restore best weights"),
                    ("Augmentasi", "Flip horizontal, rotasi 0,03, zoom 0,10"),
                    ("Loss", "Sparse categorical cross-entropy"),
                ],
            )
        )
    with c_guard:
        raw(
            '<div class="torn-note neutral">'
            '<b>✦ Validator asli RoadScope (road_guard.py):</b> 1.500 referensi data latih; ambang jarak ditentukan dari data validasi. '
            'Pemeriksaan pola screenshot, dokumen, citra seragam, warna dan tekstur dilakukan sebelum model. '
            'Ini bukan model pengenal objek dan tidak menjamin semua gambar non-jalan ditolak.'
            '</div>'
        )
        with st.expander("Bagaimana aplikasi Streamlit bekerja?"):
            st.write(
                "Streamlit menerima file, Python memanggil validator dan resize TensorFlow, lalu memuat dua model Keras dengan cache. "
                "Hasil ditampilkan langsung di halaman tanpa API Flask. CSS, SVG, dan komponen HTML/JS ringan mengatur tampilan interaktif serta animasi."
            )
        st.button("Kunjungi album dataset  →", use_container_width=True, on_click=go, args=("Dataset",))


{
    "Ringkasan": overview,
    "Analisis foto": analysis,
    "Evaluasi model": evaluation,
    "Dataset": dataset,
    "Metodologi": methodology,
}[st.session_state.page]()

raw(
    '<div class="journal-footer">'
    '<span><b>RoadScope · An Interactive Road Trip Experience</b> — Asa Saila Rahma (202310370311201)</span>'
    '<span>UAP Pembelajaran Mesin 2026 · Informatika UMM</span>'
    '</div>'
)
