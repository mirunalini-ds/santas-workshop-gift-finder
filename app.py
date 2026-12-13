import json
import os
import random
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Santa's Workshop War Room 🎅✨",
    page_icon="🎄",
    layout="wide",
    initial_sidebar_state="expanded",
)

GOATED_CSS = """
<style>
@import url('https://googleapis.com');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 15% 15%, rgba(16, 185, 129, 0.18) 0%, transparent 40%),
        radial-gradient(circle at 85% 20%, rgba(220, 38, 38, 0.22) 0%, transparent 42%),
        radial-gradient(circle at 50% 90%, rgba(250, 204, 21, 0.12) 0%, transparent 45%),
        linear-gradient(160deg, #050811 0%, #0b1324 50%, #111827 100%);
    color: #f8fafc;
}

section[data-testid="stSidebar"] {
    background: rgba(7, 11, 22, 0.88);
    backdrop-filter: blur(18px);
    border-right: 1px solid rgba(250, 204, 21, 0.22);
}

.hero-banner {
    background: linear-gradient(135deg, rgba(220, 38, 38, 0.22), rgba(15, 23, 42, 0.78), rgba(16, 185, 129, 0.18));
    border: 1px solid rgba(250, 204, 21, 0.45);
    border-radius: 22px;
    padding: 28px 32px;
    margin-bottom: 22px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.15);
    text-align: center;
}

.hero-pill {
    display: inline-block;
    background: rgba(250, 204, 21, 0.15);
    border: 1px solid rgba(250, 204, 21, 0.55);
    color: #fde047;
    font-size: 0.78rem;
    font-weight: 800;
    letter-spacing: 1.8px;
    text-transform: uppercase;
    padding: 5px 14px;
    border-radius: 999px;
    margin-bottom: 10px;
}

.hero-title {
    font-family: 'Cinzel', serif;
    font-size: 2.75rem;
    font-weight: 900;
    background: linear-gradient(90deg, #ffffff 0%, #fde047 50%, #fca5a5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    line-height: 1.15;
}

.hero-sub {
    color: #cbd5e1;
    font-size: 1.02rem;
    margin-top: 8px;
}

.elf-card {
    background: rgba(15, 23, 42, 0.72);
    backdrop-filter: blur(16px);
    border-radius: 20px;
    padding: 22px;
    height: 100%;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.elf-card:hover {
    transform: translateY(-4px);
}

.elf-practical {
    border: 1px solid rgba(56, 189, 248, 0.45);
    box-shadow: 0 12px 35px rgba(14, 165, 233, 0.15);
}

.elf-sentimental {
    border: 1px solid rgba(244, 114, 182, 0.45);
    box-shadow: 0 12px 35px rgba(236, 72, 153, 0.15);
}

.elf-chaotic {
    border: 1px solid rgba(192, 132, 252, 0.5);
    box-shadow: 0 12px 35px rgba(168, 85, 247, 0.18);
}

.elf-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
}

.elf-badge {
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 4px 10px;
    border-radius: 999px;
}

.badge-practical { background: rgba(56, 189, 248, 0.18); color: #7dd3fc; border: 1px solid rgba(56, 189, 248, 0.4); }
.badge-sentimental { background: rgba(244, 114, 182, 0.18); color: #f9a8d4; border: 1px solid rgba(244, 114, 182, 0.4); }
.badge-chaotic { background: rgba(192, 132, 252, 0.18); color: #d8b4fe; border: 1px solid rgba(192, 132, 252, 0.4); }

.gift-box {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 14px;
    padding: 12px 14px;
    margin: 12px 0;
}

.price-tag {
    display: inline-block;
    background: linear-gradient(90deg, #10b981, #059669);
    color: #ffffff;
    font-weight: 800;
    font-size: 0.85rem;
    padding: 3px 10px;
    border-radius: 8px;
    margin-top: 6px;
}

.elf-quote {
    color: #e2e8f0;
    font-size: 0.94rem;
    line-height: 1.55;
    font-style: italic;
    border-left: 3px solid rgba(250, 204, 21, 0.5);
    padding-left: 12px;
    margin-top: 12px;
}

.banter-bubble {
    background: rgba(30, 41, 59, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 14px;
    padding: 12px 16px;
    margin-bottom: 10px;
    font-size: 0.95rem;
    color: #f1f5f9;
}

.santa-plaque {
    background: linear-gradient(135deg, rgba(127, 29, 29, 0.65) 0%, rgba(15, 23, 42, 0.92) 55%, rgba(120, 53, 15, 0.65) 100%);
    border: 2px solid #facc15;
    border-radius: 24px;
    padding: 28px;
    box-shadow: 0 20px 55px rgba(250, 204, 21, 0.18);
    margin-top: 14px;
}

.wax-seal {
    display: inline-block;
    background: radial-gradient(circle at 30% 30%, #ef4444, #991b1b);
    border: 2px solid #fde047;
    color: #fef08a;
    font-weight: 800;
    font-size: 0.78rem;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 6px 14px;
    border-radius: 999px;
    box-shadow: 0 4px 15px rgba(220, 38, 38, 0.5);
}

.stButton>button {
    width: 100%;
    border-radius: 14px;
    font-weight: 800;
    letter-spacing: 0.4px;
    background: linear-gradient(90deg, #dc2626 0%, #991b1b 100%);
    color: #ffffff;
    border: 1px solid #facc15;
    padding: 12px 18px;
    box-shadow: 0 8px 24px rgba(220, 38, 38, 0.35);
    transition: all 0.2s ease;
}

.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(250, 204, 21, 0.35);
    border-color: #ffffff;
}

@keyframes snow {
    0% { transform: translateY(-10vh) rotate(0deg); opacity: 0.85; }
    100% { transform: translateY(105vh) rotate(360deg); opacity: 0.15; }
}
.snowflake {
    position: fixed;
    top: -5vh;
    color: #ffffff;
    user-select: none;
    pointer-events: none;
    z-index: 9999;
    animation: snow linear infinite;
}
</style>

<div class="snowflake" style="left:6%; font-size:1.1rem; animation-duration:10s;">❄️</div>
<div class="snowflake" style="left:19%; font-size:0.85rem; animation-duration:14s; animation-delay:2s;">❅</div>
<div class="snowflake" style="left:33%; font-size:1.2rem; animation-duration:11s; animation-delay:4s;">❄️</div>
<div class="snowflake" style="left:49%; font-size:0.9rem; animation-duration:15s; animation-delay:1s;">❆</div>
<div class="snowflake" style="left:66%; font-size:1.15rem; animation-duration:9.5s; animation-delay:3s;">❄️</div>
<div class="snowflake" style="left:81%; font-size:0.85rem; animation-duration:13s; animation-delay:5s;">❅</div>
<div class="snowflake" style="left:93%; font-size:1.1rem; animation-duration:12s; animation-delay:1.5s;">❆</div>
"""
st.markdown(GOATED_CSS, unsafe_allow_html=True)

if "saved_gifts" not in st.session_state:
    st.session_state.saved_gifts = []
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "reroll_count" not in st.session_state:
    st.session_state.reroll_count = 0

SAMPLES = {
    "✨ Custom Recipient": ("", "", 50, "USD ($)"),
    "🎮 Tech-Obsessed Best Friend": ("Alex", "Custom mechanical keyboards, late-night coding, iced coffee, sci-fi lore", 60, "USD ($)"),
    "💐 Hardworking Mom": ("Mom", "Indoor plants, mystery thrillers, herbal tea, cozy rainy evenings", 75, "USD ($)"),
    "🎸 Chaotic Little Brother": ("Leo", "Skateboarding, electric guitar, spicy ramen, weird gadgets", 35, "USD ($)"),
    "📚 Aesthetic Bookworm": ("Maya", "Fountain pen journaling, indie vinyls, matcha lattes, vintage film cameras", 45, "USD ($)"),
}

api_key = st.secrets.get("GEMINI_API_KEY", os.environ.get("GEMINI_API_KEY", ""))

with st.sidebar:
    st.markdown("### 🎄 North Pole Command")
    if not api_key:
        api_key = st.text_input("🔑 Gemini API Key", type="password", placeholder="Paste AIzaSy... key")
    else:
        st.success("🟢 Workshop AI Core: ONLINE")

    st.divider()
    st.markdown("### ⚡ Quick-Load Demo Profiles")
    chosen_sample = st.selectbox("Autofill a Persona:", list(SAMPLES.keys()))

    st.divider()
    st.markdown(f"### 📜 Sleigh Manifest ({len(st.session_state.saved_gifts)})")
    if not st.session_state.saved_gifts:
        st.caption("Your manifest is empty. Summon the elves and pin winning gifts here!")
    else:
        for idx, item in enumerate(st.session_state.saved_gifts, 1):
            st.markdown(
                f"<div style='background:rgba(255,255,255,0.06); border:1px solid rgba(250,204,21,0.35); "
                f"border-radius:12px; padding:10px 12px; margin-bottom:8px;'>"
                f"<strong style='color:#fde047;'>#{idx} {item['person']}</strong><br>"
                f"<span style='font-size:0.9rem;'>🎁 {item['gift']}</span><br>"
                f"<span style='color:#34d399; font-weight:700; font-size:0.82rem;'>{item['price']}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        if st.button("🗑️ Clear Sleigh Manifest"):
            st.session_state.saved_gifts = []
            st.rerun()

st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-pill">✨ North Pole Multi-Agent Gift Engine ✨</div>
        <h1 class="hero-title">🎅 Santa's Workshop Gift Finder</h1>
        <p class="hero-sub">Three chaotic elves battle over the ultimate gift idea — Santa drops the final executive verdict.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

s_name, s_interests, s_budget, s_curr = SAMPLES[chosen_sample]

with st.container(border=True):
    c_in1, c_in2, c_in3 = st.columns([2.2, 1, 1])
    with c_in1:
        recipient_name = st.text_input("🎁 Who are we shopping for?", value=s_name, placeholder="e.g., My Best Friend Sam")
    with c_in2:
        currency = st.selectbox(
            "💱 Currency",
            ["USD ($)", "INR (₹)", "EUR (€)", "GBP (£)"],
            index=["USD ($)", "INR (₹)", "EUR (€)", "GBP (£)"].index(s_curr),
        )
    with c_in3:
        budget = st.number_input("💰 Max Budget", min_value=5, max_value=100000, value=s_budget, step=5)

    interests = st.text_area(
        "🧠 Interests, Obsessions & Aesthetic Vibe",
        value=s_interests,
        height=90,
