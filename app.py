import json
import os
import random
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Santa's Workshop War Room 🎅✨", page_icon="🎄", layout="wide")

ULTRA_UI_CSS = """
<style>
@import url('https://googleapis.com');

html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }

@keyframes auroraShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes floatPulse {
    0%, 100% { transform: translateY(0px) scale(1); filter: drop-shadow(0 0 14px rgba(250, 204, 21, 0.65)); }
    50% { transform: translateY(-7px) scale(1.06); filter: drop-shadow(0 0 24px rgba(239, 68, 68, 0.85)); }
}
@keyframes shimmerBeam {
    0% { transform: translateX(-150%) skewX(-25deg); }
    100% { transform: translateX(250%) skewX(-25deg); }
}
@keyframes slideUpPop {
    0% { opacity: 0; transform: translateY(30px) scale(0.96); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes fillBar {
    0% { width: 0%; }
}
@keyframes snowDrift {
    0% { transform: translateY(-10vh) translateX(0px) rotate(0deg); opacity: 0.9; }
    50% { transform: translateY(48vh) translateX(22px) rotate(180deg); opacity: 0.65; }
    100% { transform: translateY(105vh) translateX(-15px) rotate(360deg); opacity: 0.1; }
}

.stApp {
    background: linear-gradient(-45deg, #03050a, #0b192c, #1a0912, #071b18, #050811);
    background-size: 400% 400%;
    animation: auroraShift 16s ease infinite;
    color: #f8fafc;
}

section[data-testid="stSidebar"] {
    background: rgba(4, 7, 15, 0.92);
    backdrop-filter: blur(24px);
    border-right: 1px solid rgba(250, 204, 21, 0.25);
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(10, 15, 29, 0.72) !important;
    backdrop-filter: blur(22px) !important;
    border: 1px solid rgba(250, 204, 21, 0.35) !important;
    border-radius: 24px !important;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55) !important;
    padding: 8px !important;
}

.hero-arena {
    position: relative;
    background: linear-gradient(135deg, rgba(220, 38, 38, 0.22) 0%, rgba(10, 15, 29, 0.88) 50%, rgba(16, 185, 129, 0.22) 100%);
    border: 1.5px solid rgba(250, 204, 21, 0.6);
    border-radius: 28px;
    padding: 34px 28px;
    margin-bottom: 24px;
    text-align: center;
    overflow: hidden;
    box-shadow: 0 24px 65px rgba(0, 0, 0, 0.7), inset 0 1px 0 rgba(255, 255, 255, 0.18);
}
.hero-arena::before {
    content: "";
    position: absolute;
    top: 0; left: 0; width: 45%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.12), transparent);
    animation: shimmerBeam 4.8s infinite;
}
.live-chip {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(250, 204, 21, 0.15);
    border: 1px solid #facc15;
    color: #fef08a;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 6px 16px;
    border-radius: 999px;
    margin-bottom: 14px;
}
.dot-pulse { width: 8px; height: 8px; background: #10b981; border-radius: 50%; box-shadow: 0 0 10px #10b981; }
.hero-header-flex { display: flex; align-items: center; justify-content: center; gap: 16px; flex-wrap: wrap; }
.hero-crest { animation: floatPulse 3.2s ease-in-out infinite; }
.hero-title-main {
    font-family: 'Cinzel', serif;
    font-size: 2.85rem;
    font-weight: 900;
    background: linear-gradient(90deg, #ffffff 0%, #fde047 52%, #fca5a5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
}
.hero-tagline { color: #cbd5e1; font-size: 1.05rem; margin-top: 10px; letter-spacing: 0.2px; }

.war-card {
    position: relative;
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.88) 0%, rgba(7, 10, 20, 0.96) 100%);
    backdrop-filter: blur(22px);
    border-radius: 24px;
    padding: 24px;
    height: 100%;
    overflow: hidden;
    transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease;
    animation: slideUpPop 0.65s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.war-card:hover { transform: translateY(-8px) scale(1.015); }
.card-prac { border: 1.5px solid #38bdf8; box-shadow: 0 16px 45px rgba(56, 189, 248, 0.22); animation-delay: 0.05s; }
.card-sent { border: 1.5px solid #f472b6; box-shadow: 0 16px 45px rgba(244, 114, 182, 0.22); animation-delay: 0.18s; }
.card-chao { border: 1.5px solid #c084fc; box-shadow: 0 16px 45px rgba(192, 132, 252, 0.26); animation-delay: 0.32s; }

.elf-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
.elf-identity { display: flex; align-items: center; gap: 10px; font-size: 1.32rem; font-weight: 800; color: #ffffff; }
.role-pill { font-family: 'Space Grotesk', sans-serif; font-size: 0.72rem; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase; padding: 5px 12px; border-radius: 999px; }
.pill-prac { background: rgba(56, 189, 248, 0.18); color: #7dd3fc; border: 1px solid #38bdf8; }
.pill-sent { background: rgba(244, 114, 182, 0.18); color: #f9a8d4; border: 1px solid #f472b6; }
.pill-chao { background: rgba(192, 132, 252, 0.18); color: #e9d5ff; border: 1px solid #c084fc; }

.gift-showcase { background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 18px; padding: 15px; margin: 12px 0; }
.price-chip { display: inline-block; background: linear-gradient(90deg, #10b981, #059669); color: #ffffff; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 0.85rem; padding: 4px 12px; border-radius: 999px; margin-top: 8px; }
.stat-track { width: 100%; height: 6px; background: rgba(255,255,255,0.1); border-radius: 999px; overflow: hidden; margin-top: 12px; }
.stat-fill { height: 100%; border-radius: 999px; animation: fillBar 1.1s ease-out both; }
.arg-quote { color: #e2e8f0; font-size: 0.94rem; line-height: 1.58; border-left: 3px solid #facc15; padding-left: 12px; margin-top: 14px; }

.roast-feed { background: linear-gradient(90deg, rgba(22, 30, 49, 0.92), rgba(11, 16, 29, 0.88)); border: 1px solid rgba(250, 204, 21, 0.25); border-left: 4px solid #ef4444; border-radius: 14px; padding: 13px 16px; margin-bottom: 10px; font-size: 0.96rem; color: #f8fafc; transition: transform 0.2s ease; }
.roast-feed:hover { transform: translateX(6px); border-color: #facc15; }

.santa-throne {
    background: linear-gradient(135deg, rgba(153, 27, 27, 0.84) 0%, rgba(10, 15, 29, 0.96) 52%, rgba(146, 64, 14, 0.84) 100%);
    border: 2px solid #facc15;
    border-radius: 28px;
    padding: 30px;
    margin-top: 18px;
    box-shadow: 0 24px 65px rgba(250, 204, 21, 0.25);
    animation: slideUpPop 0.75s ease both;
}
.royal-seal { display: inline-block; background: linear-gradient(90deg, #ef4444, #991b1b); border: 1.5px solid #fde047; color: #fef08a; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 0.8rem; letter-spacing: 1.5px; text-transform: uppercase; padding: 6px 15px; border-radius: 999px; }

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
    box-shadow: 0 8px 25px rgba(239, 68, 68, 0.42);
    transition: all 0.25s ease;
}
.stButton>button:hover { transform: translateY(-3px) scale(1.015); box-shadow: 0 14px 34px rgba(250, 204, 21, 0.52); border-color: #ffffff; }
.snowflake { position: fixed; top: -5vh; color: #ffffff; user-select: none; pointer-events: none; z-index: 9999; animation: snowDrift linear infinite; }
</style>
<div class="snowflake" style="left:6%; font-size:1.25rem; animation-duration:9s;">❄️</div>
<div class="snowflake" style="left:24%; font-size:0.9rem; animation-duration:13s; animation-delay:1.5s;">❅</div>
<div class="snowflake" style="left:45%; font-size:1.3rem; animation-duration:10.5s; animation-delay:3.5s;">❄️</div>
<div class="snowflake" style="left:68%; font-size:0.95rem; animation-duration:14s; animation-delay:0.8s;">❆</div>
<div class="snowflake" style="left:88%; font-size:1.2rem; animation-duration:9.8s; animation-delay:2.8s;">❄️</div>
"""
st.markdown(ULTRA_UI_CSS, unsafe_allow_html=True)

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
        st.markdown("### ⚡ Quick-Load Demo Profiles")
    chosen_sample = st.selectbox("Autofill a Persona:", list(SAMPLES.keys()))
    if st.session_state.get("prev_sample") != chosen_sample:
        st.session_state.prev_sample = chosen_sample
        if chosen_sample == "✨ Custom Recipient":
            st.session_state.last_result = None
    st.divider()
    st.markdown(f"### 📜 Sleigh Manifest ({len(st.session_state.saved_gifts)})")
    if not st.session_state.saved_gifts:
        st.caption("Your manifest is empty. Summon the elves and pin winning gifts here!")
    else:
        for idx, item in enumerate(st.session_state.saved_gifts, 1):
            st.markdown(
                f'<div style="background:rgba(255,255,255,0.07); border:1px solid rgba(250,204,21,0.45); border-radius:14px; padding:11px 13px; margin-bottom:8px;">'
                f'<strong style="color:#fde047;">#{idx} {item["person"]}</strong><br>'
                f'<span style="font-size:0.92rem; color:#ffffff;">🎁 {item["gift"]}</span><br>'
                f'<span style="color:#34d399; font-weight:700; font-size:0.84rem;">{item["price"]}</span></div>',
                unsafe_allow_html=True,
            )
        if st.button("🗑️ Clear Sleigh Manifest"):
            st.session_state.saved_gifts = []
            st.rerun()

HERO_SVG = '<svg class="hero-crest" width="52" height="52" viewBox="0 0 64 64" fill="none"><circle cx="32" cy="32" r="29" fill="url(#g1)" stroke="#FACC15" stroke-width="2.5"/><path d="M32 12L37.5 23.5L50 25.3L41 34L43.1 46.5L32 40.6L20.9 46.5L23 34L14 25.3L26.5 23.5L32 12Z" fill="#FEF08A"/><defs><linearGradient id="g1" x1="0" y1="0" x2="64" y2="64"><stop stop-color="#DC2626"/><stop offset="1" stop-color="#059669"/></linearGradient></defs></svg>'

st.markdown(
    f'<div class="hero-arena">'
    f'<div class="live-chip"><span class="dot-pulse"></span> NORTH POLE MULTI-AGENT WAR ROOM</div>'
    f'<div class="hero-header-flex">{HERO_SVG}<span class="hero-title-main">Santa\'s Workshop Gift Finder</span><span style="font-size:2.7rem;">🎅</span></div>'
    f'<div class="hero-tagline">Three rival elves clash over the ultimate gift idea — Santa drops the final executive verdict.</div>'
    f'</div>',
    unsafe_allow_html=True,
)

s_name, s_interests, s_budget, s_curr = SAMPLES[chosen_sample]

with st.container(border=True):
    c_in1, c_in2, c_in3 = st.columns([2.2, 1, 1])
    with c_in1:
        recipient_name = st.text_input("🎁 Who are we shopping for?", value=s_name, placeholder="e.g., My Best Friend Sam")
    with c_in2:
        currency = st.selectbox("💱 Currency", ["USD ($)", "INR (₹)", "EUR (€)", "GBP (£)"], index=["USD ($)", "INR (₹)", "EUR (€)", "GBP (£)"].index(s_curr))
    with c_in3:
        budget = st.number_input("💰 Max Budget", min_value=5, max_value=100000, value=s_budget, step=5)
    interests = st.text_area("🧠 Interests, Obsessions & Aesthetic Vibe", value=s_interests, height=90, placeholder="e.g., Loves dark academia books, espresso, indie games...")
    b1, b2 = st.columns(2)
    with b1:
        summon_btn = st.button("🔥 Summon the Elves & Start Debate")
    with b2:
        reroll_btn = st.button("🔄 Ask the Elves Again (New Ideas)")

if summon_btn or reroll_btn:
    st.session_state.reroll_count = (st.session_state.reroll_count + 1) if reroll_btn else 0
    if not api_key:
        st.error("Please add GEMINI_API_KEY in Streamlit Secrets or paste it in the left sidebar.")
    elif not interests.strip():
        st.warning("Drop at least one hobby or vibe above so the elves have ammo to argue!")
    else:
        person_label = recipient_name.strip() if recipient_name.strip() else "This Lucky Recipient"
        twist_seed = random.randint(100, 999) + st.session_state.reroll_count
        with st.spinner("🔔 Ringing the Workshop Bell... Barnaby, Holly & Pip are arguing furiously..."):
            try:
                client = genai.Client(api_key=api_key)
                prompt = f"You are running Santa's Workshop Gift Finder. Recipient: {person_label}. Interests: {interests}. Strict Max Budget: {budget} {currency}. Variation seed #{twist_seed}. Three elves must pitch ONE specific real-world gift strictly within budget and defend it with personality: 1) Barnaby (Practical Elf: loves usefulness and value), 2) Holly (Sentimental Elf: loves emotional meaning and nostalgia), 3) Pip (Chaotic Elf: loves hilarious wild-card gifts and roasts Barnaby & Holly). Then Santa makes the final call with a warm 2-sentence explanation. Return ONLY valid JSON with keys: practical_elf (dict: gift_name, estimated_price, argument), sentimental_elf (dict: gift_name, estimated_price, argument), chaotic_elf (dict: gift_name, estimated_price, argument), debate_banter (list of 3 short roast/debate lines prefixed with speaker emoji and name), santa_verdict (dict: winning_gift, estimated_price, winning_elf, match_score, reason)."
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                    config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.88),
                )
                data = json.loads(response.text)
                data["person"] = person_label
                st.session_state.last_result = data
            except Exception as e:
                st.error(f"Workshop sleigh hiccup: {e}")

if st.session_state.last_result:
    res = st.session_state.last_result
    st.markdown(f"### ⚔️ The Workshop Showdown for **{res.get('person', 'Your Recipient')}**")
    e1, e2, e3 = st.columns(3)
    with e1:
        p_elf = res.get("practical_elf", {})
        st.markdown(
            f'<div class="war-card card-prac"><div class="elf-head">🧝‍♂️ Barnaby</span><span class="role-pill pill-prac">Practical • 92%</span></div>'
            f'<div class="gift-showcase"><div style="font-weight:800; font-size:1.06rem; color:#ffffff;">🎁 {p_elf.get("gift_name", "")}</div>'
            f'<span class="price-chip">{p_elf.get("estimated_price", "")}</span>'
            f'<div class="stat-track"><div class="stat-fill" style="width:92%; background:#38bdf8;"></div></div></div>'
            f'<div class="arg-quote">"{p_elf.get("argument", "")}"</div></div>',
            unsafe_allow_html=True,
        )
    with e2:
        s_elf = res.get("sentimental_elf", {})
        st.markdown(
            f'<div class="war-card card-sent"><div class="elf-head">🧝‍♀️ Holly</span><span class="role-pill pill-sent">Heart • 95%</span></div>'
            f'<div class="gift-showcase"><div style="font-weight:800; font-size:1.06rem; color:#ffffff;">🎁 {s_elf.get("gift_name", "")}</div>'
            f'<span class="price-chip">{s_elf.get("estimated_price", "")}</span>'
            f'<div class="stat-track"><div class="stat-fill" style="width:95%; background:#f472b6;"></div></div></div>'
            f'<div class="arg-quote">"{s_elf.get("argument", "")}"</div></div>',
            unsafe_allow_html=True,
        )
    with e3:
        c_elf = res.get("chaotic_elf", {})
        st.markdown(
            f'<div class="war-card card-chao"><div class="elf-head">🧝 Pip</span><span class="role-pill pill-chao">Chaos • 99%</span></div>'
            f'<div class="gift-showcase"><div style="font-weight:800; font-size:1.06rem; color:#ffffff;">🎁 {c_elf.get("gift_name", "")}</div>'
            f'<span class="price-chip">{c_elf.get("estimated_price", "")}</span>'
            f'<div class="stat-track"><div class="stat-fill" style="width:99%; background:#c084fc;"></div></div></div>'
            f'<div class="arg-quote">"{c_elf.get("argument", "")}"</div></div>',
            unsafe_allow_html=True,
        )
    banter = res.get("debate_banter", [])
    if banter:
        st.markdown("#### 💬 Live Workshop Cross-Talk")
        for line in banter:
            st.markdown(f'<div class="roast-feed">{line}</div>', unsafe_allow_html=True)
    santa = res.get("santa_verdict", {})
    match_score = santa.get("match_score", "99%")
    st.markdown(
        f'<div class="santa-throne"><div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">'
        f'<span class="royal-seal">🎅 Official North Pole Decree</span>'
        f'<span style="color:#fde047; font-weight:800; font-size:0.92rem;">✨ Vibe Match: {match_score} • Champion: {santa.get("winning_elf", "Santa")}</span></div>'
        f'<h2 style="font-family:\'Cinzel\', serif; color:#ffffff; margin:16px 0 8px 0;">🏆 {santa.get("winning_gift", "")} ({santa.get("estimated_price", "")})</h2>'
        f'<p style="color:#f1f5f9; font-size:1.05rem; line-height:1.6; margin:0;">{santa.get("reason", "")}</p></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    if st.button("📌 Pin Winning Gift to Sleigh Manifest"):
        st.session_state.saved_gifts.append(
            {"person": res.get("person", "Recipient"), "gift": santa.get("winning_gift", "Mystery Gift"), "price": santa.get("estimated_price", "")}
        )
        st.toast("Pinned to Santa's Sleigh Manifest! 🛷✨")
        st.rerun()
