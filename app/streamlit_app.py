"""
Streamlit UI for the AI Break Resolution Agent.

Run with: streamlit run app/streamlit_app.py
"""

import html
import sys
import os

# Allow running from the app/ directory while importing from src/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from dotenv import load_dotenv
from src.agent import resolve_break

load_dotenv()

NAVY = "#0B1F3A"
NAVY_DEEP = "#081527"
GOLD = "#B8965B"
GOLD_LIGHT = "#D9C39B"
PARCHMENT = "#F7F5F0"
INK = "#1C2733"

st.set_page_config(page_title="AI Break Resolution Agent", page_icon="🏛️", layout="centered")

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&family=IBM+Plex+Mono:wght@500;600&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Source Serif 4', Georgia, 'Times New Roman', serif;
        color: {INK};
    }}
    .stApp {{
        background: {PARCHMENT};
    }}
    .block-container {{
        max-width: 840px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }}
    #MainMenu, footer {{visibility: hidden;}}

    /* Letterhead */
    .desk-letterhead {{
        background: linear-gradient(160deg, {NAVY} 0%, {NAVY_DEEP} 100%);
        border: 1px solid {GOLD};
        border-radius: 4px;
        padding: 1.6rem 2rem;
        margin-bottom: 1.6rem;
    }}
    .desk-letterhead .eyebrow {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.22em;
        text-transform: uppercase;
        color: {GOLD_LIGHT};
        margin-bottom: 0.35rem;
    }}
    .desk-letterhead h1 {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.9rem;
        font-weight: 700;
        color: #F5F0E6;
        margin: 0 0 0.4rem 0;
        letter-spacing: 0.01em;
    }}
    .desk-letterhead p {{
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 0.92rem;
        color: #C9D1DE;
        margin: 0;
        line-height: 1.5;
    }}

    /* Section headings */
    .section-heading {{
        font-family: 'Playfair Display', Georgia, serif;
        font-weight: 700;
        font-size: 1.15rem;
        color: {NAVY};
        border-bottom: 2px solid {GOLD};
        padding-bottom: 0.4rem;
        margin: 1.8rem 0 1rem 0;
    }}

    /* Inputs */
    div[data-testid="stTextArea"] textarea {{
        font-family: 'Source Serif 4', Georgia, serif;
        border: 1px solid #C9BFA8;
        border-radius: 3px;
        background: #FFFFFF;
    }}
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        border: 1px solid #C9BFA8;
        border-radius: 3px;
        font-family: 'Source Serif 4', Georgia, serif;
    }}
    label {{
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 0.72rem !important;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: {NAVY} !important;
    }}

    /* Button */
    div.stButton > button {{
        font-family: 'IBM Plex Mono', monospace;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        font-size: 0.78rem;
        background: {NAVY};
        color: {GOLD_LIGHT};
        border: 1px solid {GOLD};
        border-radius: 3px;
        padding: 0.55rem 1.4rem;
        transition: all 0.15s ease;
    }}
    div.stButton > button:hover {{
        background: {GOLD};
        color: {NAVY_DEEP};
        border-color: {NAVY};
    }}
    div.stButton > button p {{
        font-family: 'IBM Plex Mono', monospace;
    }}

    /* Stat panels */
    .stat-row {{
        display: flex;
        gap: 1rem;
        margin-bottom: 0.5rem;
    }}
    .stat-panel {{
        flex: 1;
        background: #FFFFFF;
        border: 1px solid #DCD3BE;
        border-left: 4px solid {GOLD};
        border-radius: 2px;
        padding: 0.9rem 1.1rem;
    }}
    .stat-label {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.65rem;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        color: #7A7360;
        margin-bottom: 0.35rem;
    }}
    .stat-value {{
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 1.3rem;
        font-weight: 700;
        color: {NAVY};
    }}

    /* Confidence tier badges */
    .tier-badge {{
        display: inline-block;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.95rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        padding: 0.15rem 0.6rem;
        border-radius: 2px;
    }}
    .tier-high {{ background: {GOLD}; color: {NAVY_DEEP}; }}
    .tier-moderate {{ background: #FFFFFF; color: {GOLD}; border: 1.5px solid {GOLD}; }}
    .tier-low {{ background: #FFFFFF; color: #6B7280; border: 1.5px solid #B0B7C3; }}
    .tier-score {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.72rem;
        color: #8A8370;
        margin-left: 0.5rem;
    }}

    /* Recommendation memo (native st.markdown container, targeted via key) */
    .st-key-memo-panel {{
        border: 1px solid #DCD3BE !important;
        border-left: 4px solid {NAVY} !important;
        background: #FFFFFF !important;
        border-radius: 2px !important;
    }}
    .st-key-memo-panel p {{
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 0.98rem;
        line-height: 1.65;
        color: {INK};
        margin: 0;
    }}

    /* Precedent / citation cards */
    .precedent-card {{
        background: #FFFFFF;
        border: 1px solid #DCD3BE;
        border-radius: 2px;
        padding: 1rem 1.3rem;
        margin-bottom: 0.9rem;
    }}
    .precedent-header {{
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        border-bottom: 1px solid #EDE7D9;
        padding-bottom: 0.5rem;
        margin-bottom: 0.6rem;
    }}
    .precedent-id {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.72rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: {GOLD};
        font-weight: 600;
    }}
    .precedent-distance {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.75rem;
        color: #8A8370;
    }}
    .precedent-category {{
        display: inline-block;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
        color: {NAVY};
        background: {PARCHMENT};
        border: 1px solid #DCD3BE;
        padding: 0.1rem 0.5rem;
        border-radius: 2px;
        margin-bottom: 0.6rem;
    }}
    .precedent-field-label {{
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.62rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #A39B84;
        margin-top: 0.6rem;
    }}
    .precedent-field-value {{
        font-family: 'Source Serif 4', Georgia, serif;
        font-size: 0.9rem;
        line-height: 1.5;
        color: {INK};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="desk-letterhead">
        <div class="eyebrow">Reconciliation &amp; Control</div>
        <h1>Break Resolution Desk</h1>
        <p>RAG-powered classification and resolution recommendation for reconciliation breaks.
        All data shown is synthetic, for demonstration purposes only.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

sample_breaks = {
    "-- Select a sample or write your own --": "",
    "Quantity mismatch": "Quantity in System A (2,100) does not match System B (1,875) for the same trade ID -- likely manual entry error.",
    "Timing gap": "Trade booked in System A on 2026-08-10 but not yet reflected in System B as of reconciliation run.",
    "FX mismatch": "Currency conversion discrepancy of $6,300 between systems using different FX rate sources.",
    "Missing confirmation": "No matching confirmation on file for this settlement, awaiting custodian response.",
}

selected_sample = st.selectbox("Try a sample break, or write your own below:", list(sample_breaks.keys()))
default_text = sample_breaks[selected_sample]

description = st.text_area(
    "Break description",
    value=default_text,
    height=100,
    placeholder="Describe the reconciliation break...",
)


def confidence_tier(confidence):
    """Map a raw 0-1 confidence score to an institutional High/Moderate/Low tier."""
    if confidence >= 0.80:
        return "High", "tier-high"
    elif confidence >= 0.55:
        return "Moderate", "tier-moderate"
    return "Low", "tier-low"


if st.button("Resolve Break", type="primary") and description.strip():
    with st.spinner("Classifying and retrieving similar past cases..."):
        try:
            result = resolve_break(description)
        except RuntimeError as e:
            st.error(str(e))
            st.stop()

    tier_label, tier_class = confidence_tier(result["confidence"])

    st.markdown(
        f"""
        <div class="stat-row">
            <div class="stat-panel">
                <div class="stat-label">Predicted Category</div>
                <div class="stat-value">{html.escape(result['category'])}</div>
            </div>
            <div class="stat-panel">
                <div class="stat-label">Confidence</div>
                <div>
                    <span class="tier-badge {tier_class}">{tier_label}</span>
                    <span class="tier-score">score {result['confidence']:.2f}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-heading">Recommended Resolution</div>', unsafe_allow_html=True)
    # Safety net: strip any leading markdown header the model might still add,
    # so it never duplicates the section heading above.
    recommendation_text = result["recommendation"]
    for prefix in ("## Recommended Resolution", "# Recommended Resolution", "**Recommended Resolution**"):
        if recommendation_text.lstrip().startswith(prefix):
            recommendation_text = recommendation_text.lstrip()[len(prefix):].lstrip(": \n")
    with st.container(border=True, key="memo-panel"):
        st.markdown(recommendation_text)

    st.markdown('<div class="section-heading">Grounded In &mdash; Precedent Cases</div>', unsafe_allow_html=True)
    for i, case in enumerate(result["retrieved_cases"], start=1):
        st.markdown(
            f"""
            <div class="precedent-card">
                <div class="precedent-header">
                    <span class="precedent-id">Precedent No. {i:02d}</span>
                    <span class="precedent-distance">match distance {case['distance']:.3f}</span>
                </div>
                <div class="precedent-category">{html.escape(case['category'])}</div>
                <div class="precedent-field-label">Description</div>
                <div class="precedent-field-value">{html.escape(case['description'])}</div>
                <div class="precedent-field-label">Resolution Taken</div>
                <div class="precedent-field-value">{html.escape(case['resolution_taken'])}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

elif description.strip() == "":
    st.info("Enter or select a break description above, then click Resolve Break.")
