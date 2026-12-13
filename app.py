import json
import os
import random
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Santa's Workshop War Room 🎅✨", page_icon="🎄", layout="wide")

ANIMATED_CSS = """
<style>
@import url('https://googleapis.com');
html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }
.stApp {
    background:
        radial-gradient(circle at 15% 12%, rgba(16, 185, 129, 0.25) 0%, transparent 40%),
        radial-gradient(circle at 85% 18%, rgba(239, 68, 68, 0.28) 0%, transparent 42%),
        radial-gradient(circle at 50% 88%, rgba(250, 204, 21, 0.16) 0%, transparent 45%),
        linear-gradient(165deg, #03050a 0%, #090f1e 48%, #0f172a 100%);
    color: #f8fafc;
}
section[data-testid="stSidebar"] { background: rgba(5, 8, 17, 0.92); backdrop-filter: blur(22px); border-right: 1px solid rgba(250, 204, 21, 0.3); }
@keyframes floatBob { 0%, 100% { transform: translateY(0px) rotate(-3deg) scale(1); } 50% { transform: translateY(-9px) rotate(4deg) scale(1.08); } }
@keyframes borderGlow { 0%, 100% { box-shadow: 0 20px 55px rgba(0,0,0,0.65), 0 0 25px rgba(250, 204, 21, 0.18); border-color: rgba(250, 204, 21, 0.55); } 50% { box-shadow: 0 25px 65px rgba(220, 38, 38, 0.28), 0 0 42px rgba(16, 185, 129, 0.32); border-color: rgba(250, 204, 21, 0.95); } }
@keyframes shimmerSweep { 0% { left: -120%; } 100% { left: 160%; } }
@keyframes cardPopIn { 0% { opacity: 0; transform: translateY(28px) scale(0.95); } 100% { opacity: 1; transform: translateY(0) scale(1); } }
@keyframes snowFall { 0% { transform: translateY(-10vh) rotate(0deg); opacity: 0.95; } 100% { transform: translateY(105vh) rotate(360deg); opacity: 0.15; } }
.hero-shell { position: relative; background: linear-gradient(135deg, rgba(220, 38, 38, 0.24), rgba(15, 23, 42, 0.86), rgba(16, 185, 129, 0.22)); border: 1.5px solid rgba(250, 204, 21, 0.6); border-radius: 26px; padding: 30px 28px; margin-bottom: 22px; text-align: center; overflow: hidden; animation: borderGlow 4s ease-in-out infinite; }
.hero-shell::after { content: ""; position: absolute; top: 0; left: -120%; width: 60%; height: 100%; background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.14), transparent); transform: skewX(-25deg); animation: shimmerSweep 4.5s infinite; }
.hero-pill { display: inline-block; background: rgba(250, 204, 21, 0.18); border: 1px solid #facc15; color: #fef08a; font-family: 'Space Grotesk', sans-serif; font-size: 0.78rem; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; padding: 6px 16px; border-radius: 999px; margin-bottom: 12px; }
.hero-row { display: flex; align-items: center; justify-content: center; gap: 16px; flex-wrap: wrap; }
.hero-emoji { display: inline-block; font-size: 3rem; filter: drop-shadow(0 0 16px rgba(250, 204, 21, 0.7)); animation: floatBob 3s ease-in-out infinite; }
.hero-gradient-text { font-family: 'Cinzel', serif; font-size: 2.75rem; font-weight: 900; background: linear-gradient(90deg, #ffffff 0%, #fde047 50%, #fca5a5 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height: 1.1; }
.hero-sub { color: #cbd5e1; font-size: 1.04rem; margin-top: 10px; font-weight: 500; }
.elf-card { background: linear-gradient(180deg, rgba(15, 23, 42, 0.9) 0%, rgba(9, 13, 24, 0.96) 100%); backdrop-filter: blur(20px); border-radius: 22px; padding: 22px; height: 100%; transition: transform 0.35s ease, box-shadow 0.35s ease; animation: cardPopIn 0.65s ease both; }
.elf-card:hover { transform: translateY(-8px) scale(1.02); }
.elf-practical { border: 1.5px solid #38bdf8; box-shadow: 0 14px 40px rgba(56, 189, 248, 0.24); animation-delay: 0.05s; }
.elf-sentimental { border: 1.5px solid #f472b6; box-shadow: 0 14px 40px rgba(244, 114, 182, 0.24); animation-delay: 0.2s; }
.elf-chaotic { border: 1.5px solid #c084fc; box-shadow: 0 14px 40px rgba(192, 132, 252, 0.28); animation-delay: 0.35s; }
.elf-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
.avatar-ring { font-size: 1.35rem; font-weight: 800; color: #ffffff; }
.elf-tag { font-family: 'Space Grotesk', sans-serif; font-size: 0.72rem; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase; padding: 5px 11px; border-radius: 999px; }
.tag-prac { background: rgba(56, 189, 248, 0.2); color: #7dd3fc; border: 1px solid #38bdf8; }
.tag-sent { background: rgba(244, 114, 182, 0.2); color: #f9a8d4; border: 1px solid #f472b6; }
.tag-chao { background: rgba(192, 132, 252, 0.2); color: #e9d5ff; border: 1px solid #c084fc; }
.gift-tile { background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.14); border-radius: 16px; padding: 14px; margin: 12px 0; }
.price-pill { display: inline-block; background: linear-gradient(90deg, #10b981, #059669); color: #ffffff; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 0.86rem; padding: 4px 12px; border-radius: 999px; margin-top: 8px; }
.pitch-text { color: #e2e8f0; font-size: 0.95rem; line-height: 1.55; border-left: 3px solid #facc15; padding-left: 12px; margin-top: 12px; }
.chat-msg { background: linear-gradient(90deg, rgba(30, 41, 59, 0.92), rgba(15, 23, 42, 0.86)); border: 1px solid rgba(250, 204, 21, 0.28); border-left: 4px solid #ef4444; border-radius: 14px; padding: 13px 16px; margin-bottom: 10px; font-size: 0.96rem; color: #f8fafc; transition: transform 0.2s ease; animation: cardPopIn 0.55s ease both; }
.chat-msg:hover { transform: translateX(6px); border-color: #facc15; }
.santa-box { background: linear-gradient(135deg, rgba(153, 27, 27, 0.82) 0%, rgba(15, 23, 42, 0.96) 52%, rgba(146, 64, 14, 0.82) 100%); border: 2px solid #facc15; border-radius: 26px; padding: 30px; margin-top: 16px; animation: borderGlow 3.5s ease-in-out infinite, cardPopIn 0.75s ease both; }
.decree-badge { display: inline-block; background: linear-gradient(90deg, #ef4444, #b91c1c); border: 1.5px solid #fde047; color: #fef08a; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 0.8rem; letter-spacing: 1.5px; text-transform: uppercase; padding: 6px 15px; border-radius: 999px; }
.stButton>button { width: 100%; border-radius: 14px; font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: 1rem; background: linear-gradient(90deg, #ef4444 0%, #b91c1c 100%); color: #ffffff; border: 1.5px solid #facc15; padding: 13px 18px; box-shadow: 0 8px 25px rgba(239, 68, 68, 0.4); transition: all 0.25s ease; }
.stButton>button:hover { transform: translateY(-3px) scale(1.015); box-shadow: 0 14px 34px rgba(250, 204, 21, 0.5); border-color: #ffffff; }
.snowflake { position: fixed; top: -5vh; color: #ffffff; user-select: none; pointer-events: none; z-index: 9999; animation: snowFall linear infinite; }
</style>
<div class="snowflake" style="left:6%; font-size:1.25rem; animation-duration:9s;">❄️</div>
<div class="snowflake" style="left:22%; font-size:0.9rem; animation-duration:13s; animation-delay:1.5s;">❅</div>
<div class="snowflake" style="left:41%; font-size:1.3rem; animation-duration:10.5s; animation-delay:3.5s;">❄️</div>
<div class="snowflake" style="left:64%; font-size:0.95rem; animation-duration:14s; animation-delay:0.8s;">❆</div>
<div class="snowflake" style="left:85%; font-size:1.2rem; animation-duration:9.8s; animation-delay:2.8s;">❄️</div>
"""
st.markdown(ANIMATED_CSS, unsafe_allow_html=True)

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
                f'<div style="background:rgba(255,255,255,0.07); border:1px solid rgba(250,204,21,0.45); border-radius:14px; padding:11px 13px; margin-bottom:8px;">'
                f'<strong style="color:#fde047;">#{idx} {item["person"]}</strong><br>'
                f'<span style="font-size:0.92rem; color:#ffffff;">🎁 {item["gift"]}</span><br>'
                f'<span style="color:#34d399; font-weight:700; font-size:0.84rem;">{item["price"]}</span></div>',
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
            f'<div class="elf-card elf-practical"><div class="elf-top"><span class="avatar-ring">🧝‍♂️ Barnaby</span>'
            f'<span class="elf-tag tag-prac">Practical</span></div>'
            f'<div class="gift-tile"><div style="font-weight:800; font-size:1.05rem; color:#ffffff;">🎁 {p_elf.get("gift_name", "")}</div>'
            f'<span class="price-pill">{p_elf.get("estimated_price", "")}</span></div>'
            f'<div class="pitch-text">"{p_elf.get("argument", "")}"</div></div>',
            unsafe_allow_html=True,
        )
    with e2:
        s_elf = res.get("sentimental_elf", {})
        st.markdown(
            f'<div class="elf-card elf-sentimental"><div class="elf-top"><span class="avatar-ring">🧝‍♀️ Holly</span>'
            f'<span class="elf-tag tag-sent">Sentimental</span></div>'
            f'<div class="gift-tile"><div style="font-weight:800; font-size:1.05rem; color:#ffffff;">🎁 {s_elf.get("gift_name", "")}</div>'
            f'<span class="price-pill">{s_elf.get("estimated_price", "")}</span></div>'
            f'<div class="pitch-text">"{s_elf.get("argument", "")}"</div></div>',
            unsafe_allow_html=True,
        )
    with e3:
        c_elf = res.get("chaotic_elf", {})
        st.markdown(
            f'<div class="elf-card elf-chaotic"><div class="elf-top"><span class="avatar-ring">🧝 Pip</span>'
            f'<span class="elf-tag tag-chao">Chaotic</span></div>'
            f'<div class="gift-tile"><div style="font-weight:800; font-size:1.05rem; color:#ffffff;">🎁 {c_elf.get("gift_name", "")}</div>'
            f'<span class="price-pill">{c_elf.get("estimated_price", "")}</span></div>'
            f'<div class="pitch-text">"{c_elf.get("argument", "")}"</div></div>',
            unsafe_allow_html=True,
        )
    banter = res.get("debate_banter", [])
    if banter:
        st.markdown("#### 💬 Live Workshop Cross-Talk")
        for line in banter:
            st.markdown(f'<div class="chat-msg">{line}</div>', unsafe_allow_html=True)
    santa = res.get("santa_verdict", {})
    match_score = santa.get("match_score", "99%")
    st.markdown(
        f'<div class="santa-box"><div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">'
        f'<span class="decree-badge">🎅 Official North Pole Decree</span>'
        f'<span style="color:#fde047; font-weight:800; font-size:0.9rem;">✨ Vibe Match: {match_score} • Champion: {santa.get("winning_elf", "Santa")}</span></div>'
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
