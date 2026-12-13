import json
import os
import random
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Santa's Workshop War Room 🎅✨", page_icon="🎄", layout="wide")

VIRAL_UI_CSS = """
<style>
@import url('https://googleapis.com');

html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }

.stApp {
    background:
        radial-gradient(circle at 12% 10%, rgba(16, 185, 129, 0.25) 0%, transparent 38%),
        radial-gradient(circle at 88% 15%, rgba(239, 68, 68, 0.28) 0%, transparent 40%),
        radial-gradient(circle at 50% 85%, rgba(250, 204, 21, 0.16) 0%, transparent 45%),
        linear-gradient(165deg, #03050a 0%, #090f1e 48%, #0f172a 100%);
    color: #f8fafc;
}

section[data-testid="stSidebar"] {
    background: rgba(5, 8, 17, 0.92);
    backdrop-filter: blur(22px);
    border-right: 1px solid rgba(250, 204, 21, 0.28);
}

.hero-shell {
    position: relative;
    background: linear-gradient(135deg, rgba(220, 38, 38, 0.24), rgba(15, 23, 42, 0.85), rgba(16, 185, 129, 0.22));
    border: 1.5px solid rgba(250, 204, 21, 0.55);
    border-radius: 26px;
    padding: 32px 28px;
    margin-bottom: 24px;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.65), 0 0 40px rgba(250, 204, 21, 0.12);
    text-align: center;
    overflow: hidden;
}

.hero-pill {
    display: inline-block;
    background: linear-gradient(90deg, rgba(250, 204, 21, 0.2), rgba(239, 68, 68, 0.2));
    border: 1px solid #facc15;
    color: #fef08a;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 6px 16px;
    border-radius: 999px;
    margin-bottom: 12px;
}

.hero-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    flex-wrap: wrap;
}

.hero-emoji {
    font-size: 3rem;
    filter: drop-shadow(0 0 14px rgba(250, 204, 21, 0.65));
}

.hero-gradient-text {
    font-family: 'Cinzel', serif;
    font-size: 2.8rem;
    font-weight: 900;
    background: linear-gradient(90deg, #ffffff 0%, #fde047 50%, #fca5a5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
}

.hero-sub {
    color: #cbd5e1;
    font-size: 1.05rem;
    margin-top: 10px;
    font-weight: 500;
}

.elf-card {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.88) 0%, rgba(9, 13, 24, 0.95) 100%);
    backdrop-filter: blur(20px);
    border-radius: 22px;
    padding: 22px;
    height: 100%;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.elf-card:hover { transform: translateY(-5px); }

.elf-practical { border: 1.5px solid #38bdf8; box-shadow: 0 14px 40px rgba(56, 189, 248, 0.22); }
.elf-sentimental { border: 1.5px solid #f472b6; box-shadow: 0 14px 40px rgba(244, 114, 182, 0.22); }
.elf-chaotic { border: 1.5px solid #c084fc; box-shadow: 0 14px 40px rgba(192, 132, 252, 0.25); }

.elf-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
}

.avatar-ring {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-size: 1.35rem;
    font-weight: 800;
    color: #ffffff;
}

.elf-tag {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    padding: 5px 11px;
    border-radius: 999px;
}

.tag-prac { background: rgba(56, 189, 248, 0.2); color: #7dd3fc; border: 1px solid #38bdf8; }
.tag-sent { background: rgba(244, 114, 182, 0.2); color: #f9a8d4; border: 1px solid #f472b6; }
.tag-chao { background: rgba(192, 132, 252, 0.2); color: #e9d5ff; border: 1px solid #c084fc; }

.gift-tile {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 16px;
    padding: 14px;
    margin: 12px 0;
}

.price-pill {
    display: inline-block;
    background: linear-gradient(90deg, #10b981, #059669);
    color: #ffffff;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 0.86rem;
    padding: 4px 12px;
    border-radius: 999px;
    margin-top: 8px;
    box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
}

.pitch-text {
    color: #e2e8f0;
    font-size: 0.95rem;
    line-height: 1.55;
    border-left: 3px solid #facc15;
    padding-left: 12px;
    margin-top: 12px;
}

.chat-msg {
    background: linear-gradient(90deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.85));
    border: 1px solid rgba(250, 204, 21, 0.25);
    border-left: 4px solid #ef4444;
    border-radius: 14px;
    padding: 13px 16px;
    margin-bottom: 10px;
    font-size: 0.96rem;
    color: #f8fafc;
}

.santa-box {
    background: linear-gradient(135deg, rgba(153, 27, 27, 0.78) 0%, rgba(15, 23, 42, 0.96) 52%, rgba(146, 64, 14, 0.78) 100%);
    border: 2px solid #facc15;
    border-radius: 26px;
    padding: 30px;
    box-shadow: 0 24px 65px rgba(250, 204, 21, 0.25);
    margin-top: 16px;
}

.decree-badge {
    display: inline-block;
    background: linear-gradient(90deg, #ef4444, #b91c1c);
    border: 1.5px solid #fde047;
    color: #fef08a;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 0.8rem;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 6px 15px;
    border-radius: 999px;
}

.stButton>button {
    width: 100%;
    border-radius: 14px;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1rem;
    background: linear-gradient(90deg, #ef4444 0%, #b91c1c 100%);
    color: #ffffff;
    border: 1.5px solid #facc15;
    padding: 13px 18px;
    box-shadow: 0 8px 25px rgba(239, 68, 68, 0.4);
    transition: all 0.2s ease;
}

.stButton>button:hover {
    transform: translateY(-2px) scale(1.01);
    box-shadow: 0 12px 32px rgba(250, 204, 21, 0.45);
    border-color: #ffffff;
}

@keyframes snow {
    0% { transform: translateY(-10vh) rotate(0deg); opacity: 0.9; }
    100% { transform: translateY(105vh) rotate(360deg); opacity: 0.15; }
}
.snowflake { position: fixed; top: -5vh; color: #ffffff; user-select: none; pointer-events: none; z-index: 9999; animation: snow linear infinite; }
</style>
<div class="snowflake" style="left:5%; font-size:1.2rem; animation-duration:9.5s;">❄️</div>
<div class="snowflake" style="left:18%; font-size:0.9rem; animation-duration:13.5s; animation-delay:2s;">❅</div>
<div class="snowflake" style="left:34%; font-size:1.25rem; animation-duration:11s; animation-delay:4s;">❄️</div>
<div class="snowflake" style="left:52%; font-size:0.95rem; animation-duration:14.5s; animation-delay:1s;">❆</div>
<div class="snowflake" style="left:70%; font-size:1.2rem; animation-duration:10s; animation-delay:3s;">❄️</div>
<div class="snowflake" style="left:87%; font-size:0.9rem; animation-duration:12.5s; animation-delay:5s;">❅</div>
"""
st.markdown(VIRAL_UI_CSS, unsafe_allow_html=True)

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
                f"<div style='background:rgba(255,255,255,0.07); border:1px solid rgba(250,204,21,0.45); border-radius:14px; padding:11px 13px; margin-bottom:8px;'>"
                f"<strong style='color:#fde047;'>#{idx} {item['person']}</strong><br>"
                f"<span style='font-size:0.92rem; color:#ffffff;'>🎁 {item['gift']}</span><br>"
                f"<span style='color:#34d399; font-weight:700; font-size:0.84rem;'>{item['price']}</span></div>",
                unsafe_allow_html=True,
            )
        if st.button("🗑️ Clear Sleigh Manifest"):
            st.session_state.saved_gifts = []
            st.rerun()

st.markdown(
    '<div class="hero-shell">'
    '<div class="hero-pill">⚡ North Pole Multi-Agent War Room ⚡</div>'
    '<div class="hero-row"><span class="hero-emoji">🎅</span><span class="hero-gradient-text">Santa\'s Workshop Gift Finder</span><span class="hero-emoji">🎄</span></div>'
    '<div class="hero-sub">Three rival elves battle over the ultimate gift idea — Santa drops the final executive verdict.</div>'
    '</div>',
    unsafe_allow_html=True,
)

s_name, s_interests, s_budget, s_curr = SAMPLES[chosen_sample]

with st.container(border=True):
    c_in1, c_in2, c_in3 = st.columns([2.2, 1, 1])
