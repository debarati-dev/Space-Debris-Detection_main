from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

import streamlit as st


DATA_PATH = Path(__file__).with_name("space_debris_uncleaned.csv")

LOW_THRESHOLD = 0.11076287915701526
HIGH_THRESHOLD = 0.14393594866075193

NUMERIC_FIELDS = {
    "Altitude_km": {"label": "Altitude (km)", "min": 200.0, "default": 854.7371872097834, "max": 1980.1983530234575},
    "Inclination_deg": {"label": "Inclination (deg)", "min": 0.0, "default": 90.54804725812772, "max": 180.0},
    "Eccentricity": {"label": "Eccentricity", "min": 0.0, "default": 0.2500195210788495, "max": 0.5},
    "Perigee_km": {"label": "Perigee (km)", "min": 100.0, "default": 797.6179856355245, "max": 1801.4711975280889},
    "Apogee_km": {"label": "Apogee (km)", "min": 150.0, "default": 898.8082880215975, "max": 2306.7966840069885},
    "Size_m": {"label": "Size (m)", "min": 0.0036952920506893956, "default": 0.9841892568081066, "max": 150.0},
    "Radar_Cross_Section_m2": {"label": "Radar Cross Section (m2)", "min": 0.001, "default": 0.04971044132046163, "max": 13.663648612975852},
    "Collision_Probability": {"label": "Collision Probability", "min": 0.0000000133, "default": 0.000695289169611117, "max": 0.011122103348164174},
}

CATEGORICAL_FIELDS = {
    "Operator": ["arianespace", "casc", "cnsa", "esa", "isro", "jaxa", "nasa", "roscosmos", "spacex", "unknown", "ussf"],
    "Country": ["china", "europe", "india", "japan", "russia", "uk", "usa", "ussr"],
    "Status": ["active", "debris", "decayed", "defunct", "manned"],
    "Material": ["aluminium", "composite", "plastic", "steel", "titanium", "unknown"],
    "Debris_Type": ["antenna", "battery", "bolt", "fairing", "fragment", "paint flake", "panel", "rocket body", "tank"],
    "Tracked": ["no", "yes"],
}

RISK_STYLES = {
    "Low": {"color": "#4ade80", "bg": "rgba(34, 197, 94, 0.12)", "border": "rgba(74, 222, 128, 0.48)", "message": "Stable orbital profile"},
    "Medium": {"color": "#fbbf24", "bg": "rgba(245, 158, 11, 0.14)", "border": "rgba(251, 191, 36, 0.48)", "message": "Watch-list candidate"},
    "High": {"color": "#fb7185", "bg": "rgba(244, 63, 94, 0.14)", "border": "rgba(251, 113, 133, 0.48)", "message": "Priority tracking recommended"},
}


st.set_page_config(
    page_title="Space Debris Risk Detection",
    page_icon=":satellite:",
    layout="wide",
)


def inject_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
        :root {
            --ink: #f8fafc;
            --muted: #cbd5e1;
            --soft: #94a3b8;
            --line: rgba(255, 255, 255, 0.10);
            --panel: rgba(255, 255, 255, 0.055);
            --panel-strong: rgba(255, 255, 255, 0.075);
            --cyan: #22d3ee;
            --blue: #60a5fa;
            --violet: #a78bfa;
            --amber: #f59e0b;
            --rose: #fb7185;
        }
        .stApp {
            background:
                linear-gradient(135deg, #050816 0%, #0b1026 48%, #111827 100%);
            color: var(--ink);
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2.4rem;
            max-width: 1320px;
        }
        html, body, [class*="css"], .stApp, button, input, textarea, select {
            font-family: 'Poppins', sans-serif;
        }
        h1, h2, h3, h4, h5, h6, p, label, span {
            letter-spacing: 0;
            color: var(--ink);
        }
        div[data-testid="stMarkdownContainer"] p {
            color: var(--muted);
        }
        div[data-testid="stMetric"] {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1.2rem;
            box-shadow: 0 12px 36px rgba(0, 0, 0, 0.34);
            backdrop-filter: blur(14px);
            transition: 0.25s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-3px);
            border-color: rgba(96, 165, 250, 0.55);
        }
        div[data-testid="stMetricLabel"] p {
            color: var(--soft);
            font-weight: 600;
        }
        div[data-testid="stMetricValue"] {
            color: #ffffff;
            font-weight: 750;
        }
        div[data-testid="stTabs"] {
            margin-top: 1rem;
        }
        div[data-testid="stTabs"] button {
            font-weight: 700;
            color: var(--muted);
        }
        div[data-testid="stTabs"] button[aria-selected="true"] {
            color: #ffffff;
        }
        .stButton > button {
            border: 0;
            border-radius: 8px;
            padding: 0.92rem 1rem;
            font-weight: 750;
            background: linear-gradient(90deg, #2563eb, #7c3aed);
            color: white;
            box-shadow: 0 10px 28px rgba(59, 130, 246, 0.30);
            transition: 0.25s ease;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 14px 34px rgba(124, 58, 237, 0.38);
        }
        div[data-testid="stNumberInput"] input,
        div[data-baseweb="select"] > div {
            border-radius: 8px;
            background: rgba(15, 23, 42, 0.92);
            border: 1px solid rgba(255, 255, 255, 0.10);
            color: #ffffff;
        }
        div[data-testid="stNumberInput"] input:focus {
            border-color: #60a5fa;
            box-shadow: 0 0 0 1px rgba(96, 165, 250, 0.35);
        }
        div[data-baseweb="select"] span {
            color: #ffffff;
        }
        [data-testid="stWidgetLabel"] p {
            color: var(--muted);
            font-size: 0.88rem;
            font-weight: 600;
        }
        .hero {
            position: relative;
            overflow: hidden;
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 2.45rem 2.55rem;
            color: white;
            background:
                linear-gradient(120deg, rgba(255,255,255,0.075), rgba(255,255,255,0.035)),
                repeating-linear-gradient(90deg, rgba(255,255,255,0.035) 0 1px, transparent 1px 74px);
            box-shadow: 0 18px 48px rgba(0, 0, 0, 0.44);
            backdrop-filter: blur(14px);
        }
        .hero:after {
            content: "";
            position: absolute;
            inset: auto -10% -42% 48%;
            height: 170px;
            border-top: 1px solid rgba(255, 255, 255, 0.24);
            transform: rotate(-8deg);
        }
        .eyebrow {
            color: #93c5fd;
            font-size: 0.78rem;
            font-weight: 800;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }
        .hero h1 {
            font-size: 3rem;
            line-height: 1.08;
            margin: 0;
            background: linear-gradient(90deg, #60a5fa, #a78bfa, #22d3ee);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero p {
            max-width: 820px;
            color: #cbd5e1;
            font-size: 1.03rem;
            margin: 1rem 0 0;
        }
        .hero-stats {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 1rem;
            margin-top: 1.7rem;
            max-width: 780px;
        }
        .hero-stat {
            border: 1px solid var(--line);
            background: var(--panel);
            border-radius: 8px;
            padding: 1rem;
            transition: 0.25s ease;
        }
        .hero-stat:hover {
            transform: translateY(-3px);
            border-color: rgba(96, 165, 250, 0.55);
        }
        .hero-stat span {
            display: block;
            color: #94a3b8;
            font-size: 0.78rem;
            font-weight: 700;
        }
        .hero-stat strong {
            color: white;
            font-size: 1.18rem;
        }
        .panel {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 1.25rem;
            box-shadow: 0 12px 36px rgba(0, 0, 0, 0.34);
            margin-bottom: 1rem;
            backdrop-filter: blur(14px);
        }
        .section-title {
            font-size: 0.84rem;
            font-weight: 850;
            color: #93c5fd;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 0.8rem;
        }
        .risk-card {
            border-radius: 8px;
            padding: 1.2rem;
            border: 1px solid;
            margin-top: 1rem;
            box-shadow: 0 16px 44px rgba(0, 0, 0, 0.34);
            backdrop-filter: blur(14px);
        }
        .risk-card h2 {
            margin: 0;
            font-size: 2.35rem;
        }
        .risk-card p {
            margin: 0.35rem 0 0;
            color: #dbeafe;
        }
        .gauge-shell {
            margin-top: 0.9rem;
            height: 13px;
            border-radius: 999px;
            background: linear-gradient(90deg, #22c55e 0 33%, #f59e0b 33% 66%, #ef4444 66% 100%);
            overflow: hidden;
        }
        .gauge-marker {
            height: 100%;
            width: 3px;
            background: #ffffff;
            box-shadow: 0 0 14px rgba(255,255,255,0.95);
        }
        .bar-row {
            display: grid;
            grid-template-columns: minmax(120px, 190px) 1fr 70px;
            gap: 0.8rem;
            align-items: center;
            margin: 0.62rem 0;
        }
        .bar-label {
            color: #e2e8f0;
            font-weight: 700;
            overflow-wrap: anywhere;
        }
        .bar-track {
            height: 12px;
            border-radius: 999px;
            background: rgba(15, 23, 42, 0.86);
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.06);
        }
        .bar-fill {
            height: 12px;
            border-radius: 999px;
            background: linear-gradient(90deg, var(--cyan), var(--blue));
        }
        .bar-value {
            text-align: right;
            color: #cbd5e1;
            font-weight: 700;
            font-size: 0.9rem;
        }
        .note {
            color: #cbd5e1;
            font-size: 0.92rem;
            line-height: 1.55;
        }
        .stDownloadButton > button {
            border-radius: 8px;
            border: 1px solid rgba(96, 165, 250, 0.45);
            background: rgba(15, 23, 42, 0.86);
            color: #ffffff;
        }
        @media (max-width: 800px) {
            .hero {
                padding: 1.35rem;
            }
            .hero h1 {
                font-size: 2rem;
            }
            .hero-stats {
                grid-template-columns: 1fr;
            }
            .bar-row {
                grid-template-columns: 1fr;
                gap: 0.35rem;
            }
            .bar-value {
                text-align: left;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data
def load_dataset_summary() -> dict:
    risk_counts: Counter[str] = Counter()
    debris_counts: Counter[str] = Counter()
    country_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    altitude_values: list[float] = []
    row_count = 0

    with DATA_PATH.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            row_count += 1
            risk_counts[(row.get("Risk_Level") or "Unknown").strip().title()] += 1
            debris_counts[(row.get("Debris_Type") or "Unknown").strip().lower()] += 1
            country_counts[(row.get("Country") or "Unknown").strip().title()] += 1
            status_counts[(row.get("Status") or "Unknown").strip().title()] += 1
            try:
                altitude_values.append(float(row.get("Altitude_km") or ""))
            except ValueError:
                pass

    return {
        "row_count": row_count,
        "risk_counts": dict(risk_counts),
        "debris_counts": dict(debris_counts.most_common(8)),
        "country_counts": dict(country_counts.most_common(8)),
        "status_counts": dict(status_counts.most_common(6)),
        "altitude_min": min(altitude_values),
        "altitude_max": max(altitude_values),
        "altitude_avg": sum(altitude_values) / len(altitude_values),
    }


def calculate_risk_score(values: dict[str, float]) -> float:
    return (
        values["Collision_Probability"] * 0.6
        + values["Radar_Cross_Section_m2"] * 0.2
        + values["Altitude_km"] * 0.0001
        + values["Eccentricity"] * 0.1
    )


def classify_risk(score: float) -> str:
    if score <= LOW_THRESHOLD:
        return "Low"
    if score <= HIGH_THRESHOLD:
        return "Medium"
    return "High"


def confidence_text(score: float) -> str:
    if score <= LOW_THRESHOLD:
        distance = LOW_THRESHOLD - score
    elif score <= HIGH_THRESHOLD:
        distance = min(score - LOW_THRESHOLD, HIGH_THRESHOLD - score)
    else:
        distance = score - HIGH_THRESHOLD

    if distance > 0.02:
        return "High confidence"
    if distance > 0.008:
        return "Moderate confidence"
    return "Near boundary"


def render_hero(summary: dict) -> None:
    st.markdown(
        f"""
        <div class="hero">
            <div class="eyebrow">Orbital risk intelligence</div>
            <h1>Space Debris Risk Detection</h1>
            <p>
                A fast Streamlit dashboard for estimating debris collision risk from orbital,
                radar, and object characteristics. Built to deploy cleanly on Streamlit Cloud.
            </p>
            <div class="hero-stats">
                <div class="hero-stat"><span>Records scanned</span><strong>{summary['row_count']:,}</strong></div>
                <div class="hero-stat"><span>Average altitude</span><strong>{summary['altitude_avg']:.1f} km</strong></div>
                <div class="hero-stat"><span>Risk bands</span><strong>Low / Medium / High</strong></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_bar_chart(title: str, values: dict[str, int], color: str = "blue") -> None:
    palette = {
        "blue": "linear-gradient(90deg, #0891b2, #2563eb)",
        "amber": "linear-gradient(90deg, #f59e0b, #e11d48)",
        "green": "linear-gradient(90deg, #22c55e, #0891b2)",
    }
    max_value = max(values.values()) if values else 1
    rows = []
    for label, value in values.items():
        width = max((value / max_value) * 100, 3)
        rows.append(
            f"""
            <div class="bar-row">
                <div class="bar-label">{label}</div>
                <div class="bar-track"><div class="bar-fill" style="width:{width:.1f}%; background:{palette[color]};"></div></div>
                <div class="bar-value">{value:,}</div>
            </div>
            """
        )
    st.markdown(
        f"""
        <div class="panel">
            <div class="section-title">{title}</div>
            {''.join(rows)}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_risk_card(risk: str, score: float) -> None:
    style = RISK_STYLES[risk]
    marker_position = min(max((score / 0.22) * 100, 0), 100)
    st.markdown(
        f"""
        <div class="risk-card" style="background:{style['bg']}; border-color:{style['border']};">
            <div class="section-title">Prediction result</div>
            <h2 style="color:{style['color']};">{risk} Risk</h2>
            <p>{style['message']} | {confidence_text(score)}</p>
            <div class="gauge-shell">
                <div class="gauge-marker" style="margin-left:{marker_position:.1f}%;"></div>
            </div>
            <p><strong>Risk score:</strong> {score:.6f}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


inject_css()
summary = load_dataset_summary()

render_hero(summary)
st.write("")

top_metrics = st.columns(4)
top_metrics[0].metric("Dataset Rows", f"{summary['row_count']:,}")
top_metrics[1].metric("Average Altitude", f"{summary['altitude_avg']:.1f} km")
top_metrics[2].metric("Low Band Ends", f"{LOW_THRESHOLD:.4f}")
top_metrics[3].metric("High Band Starts", f"{HIGH_THRESHOLD:.4f}")

tab_predict, tab_explore, tab_data = st.tabs(["Predict", "Explore", "Dataset"])

with tab_predict:
    st.subheader("Predict debris risk level")
    st.markdown('<div class="note">Adjust the orbital and object measurements, then run the risk estimate.</div>', unsafe_allow_html=True)
    st.write("")

    left, right = st.columns(2)
    values: dict[str, float] = {}

    with left:
        st.markdown('<div class="panel"><div class="section-title">Orbital measurements</div>', unsafe_allow_html=True)
        for field in list(NUMERIC_FIELDS)[:4]:
            config = NUMERIC_FIELDS[field]
            values[field] = st.number_input(
                config["label"],
                min_value=float(config["min"]),
                max_value=float(config["max"]),
                value=float(config["default"]),
                format="%.6f",
            )
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel"><div class="section-title">Object measurements</div>', unsafe_allow_html=True)
        for field in list(NUMERIC_FIELDS)[4:]:
            config = NUMERIC_FIELDS[field]
            values[field] = st.number_input(
                config["label"],
                min_value=float(config["min"]),
                max_value=float(config["max"]),
                value=float(config["default"]),
                format="%.6f",
            )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel"><div class="section-title">Object profile</div>', unsafe_allow_html=True)
    cat_cols = st.columns(3)
    for index, (field, options) in enumerate(CATEGORICAL_FIELDS.items()):
        cat_cols[index % 3].selectbox(field.replace("_", " "), options)
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("Predict risk", type="primary", use_container_width=True):
        score = calculate_risk_score(values)
        render_risk_card(classify_risk(score), score)

with tab_explore:
    st.subheader("Mission dataset overview")

    col1, col2 = st.columns(2)
    with col1:
        render_bar_chart("Risk level distribution", summary["risk_counts"], "amber")
    with col2:
        render_bar_chart("Top debris types", summary["debris_counts"], "blue")

    col3, col4 = st.columns(2)
    with col3:
        render_bar_chart("Top countries", summary["country_counts"], "green")
    with col4:
        render_bar_chart("Object status mix", summary["status_counts"], "blue")

    st.markdown(
        f"""
        <div class="panel">
            <div class="section-title">Altitude range</div>
            <p class="note">
                Minimum altitude: <strong>{summary['altitude_min']:.1f} km</strong><br>
                Maximum altitude: <strong>{summary['altitude_max']:.1f} km</strong><br>
                Average altitude: <strong>{summary['altitude_avg']:.1f} km</strong>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab_data:
    st.subheader("Dataset file")
    st.markdown(
        f"""
        <div class="panel">
            <div class="section-title">Included source file</div>
            <p class="note">
                <strong>{DATA_PATH.name}</strong> is included with this deployment. The app reads it directly
                and calculates summary statistics at runtime while staying lightweight for Streamlit Cloud.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with DATA_PATH.open("rb") as file:
        st.download_button(
            "Download dataset",
            file,
            file_name="space_debris_uncleaned.csv",
            mime="text/csv",
            use_container_width=True,
        )
