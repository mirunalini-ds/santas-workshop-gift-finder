import json
import os
import random
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="Santa's Workshop Gift Finder 🎅",
    page_icon="🎄",
    layout="wide",
)

FESTIVE_CSS = """
<style>
.stApp {
    background: radial-gradient(circle at top, #1b3b2b 0%, #0d1b2a 55%, #070d17 100%);
    color: #f8fafc;
}
section[data-testid="stSidebar"] {
    background-color: rgba(13, 27, 42, 0.94);
    border-right: 1px solid rgba(250, 204, 21, 0.25);
}
.stButton>button {
    width: 100%;
    border-radius: 12px;
    font-weight: 700;
    background: linear-gradient(90deg, #dc2626, #b91c1c);
    color: white;
    border: 1px solid #facc15;
    padding: 10px 16px;
}
@keyframes snow {
    0% { transform: translateY(-10vh); opacity: 0.9; }
    100% { transform: translateY(105vh); opacity: 0.2; }
}
.snowflake {
    position: fixed;
    top: -5vh;
    color: #ffffff;
    font-size: 1.1rem;
    user-select: none;
    pointer-events: none;
    z-index: 9999;
    animation: snow linear infinite;
}
</style>
<div class="snowflake" style="left:8%; animation-duration:9s;">❄️</div>
<div class="snowflake" style="left:22%; animation-duration:12s; animation-delay:2s;">❅</div>
<div class="snowflake" style="left:38%; animation-duration:10s; animation-delay:4s;">❄️</div>
<div class="snowflake" style="left:55%; animation-duration:13s; animation-delay:1s;">❆</div>
<div class="snowflake" style="left:72%; animation-duration:9.5s; animation-delay:3s;">❄️</div>
<div class="snowflake" style="left:88%; animation-duration:11.5s; animation-delay:5s;">❅</div>
"""
st.markdown(FESTIVE_CSS, unsafe_allow_html=True)

if "saved_gifts" not in st.session_state:
    st.session_state.saved_gifts = []
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "reroll_count" not in st.session_state:
    st.session_state.reroll_count = 0

SAMPLES = {
    "Custom Recipient": ("", "", 50, "USD ($)"),
    "🎮 Tech-Obsessed Best Friend": ("Alex", "Gaming, mechanical keyboards, late-night coding, iced coffee", 60, "USD ($)"),
    "💐 Hardworking Mom": ("Mom", "Gardening, mystery novels, herbal tea, cozy evenings", 75, "USD ($)"),
    "🎸 Chaotic Little Brother": ("Leo", "Skateboarding, electric guitar, spicy noodles, pranks", 35, "USD ($)"),
    "📚 Aesthetic Bookworm": ("Maya", "Journaling, indie music, matcha lattes, vintage films", 45, "USD ($)"),
}

api_key = st.secrets.get("GEMINI_API_KEY", os.environ.get("GEMINI_API_KEY", ""))

with st.sidebar:
    st.header("🎄 North Pole Control Room")
    if not api_key:
        api_key = st.text_input("Enter Gemini API Key", type="password")
    else:
        st.success("Workshop Magic Online ✨")

    st.divider()
    st.subheader("⚡ Quick Test Profiles")
    chosen_sample = st.selectbox("Autofill a Sample Person:", list(SAMPLES.keys()))

    st.divider()
    st.subheader(f"📜 Santa's Saved List ({len(st.session_state.saved_gifts)})")
    if not st.session_state.saved_gifts:
        st.caption("No gifts saved yet. Run a search and click 'Save to Nice List'!")
    else:
        for idx, item in enumerate(st.session_state.saved_gifts, 1):
            st.success(f"**{idx}. {item['person']}** — {item['gift']} ({item['price']})")
        if st.button("🗑️ Clear Saved List"):
            st.session_state.saved_gifts = []
            st.rerun()

st.title("🎅 Santa's Workshop Gift Finder")
st.caption("Three Arguing Elves • One Final Verdict from Santa • Powered by Gemini AI")

s_name, s_interests, s_budget, s_curr = SAMPLES[chosen_sample]

c_in1, c_in2, c_in3 = st.columns([2, 1, 1])
with c_in1:
    recipient_name = st.text_input("Recipient Name or Relationship:", value=s_name, placeholder="e.g., My Best Friend Sam")
with c_in2:
    currency = st.selectbox("Currency:", ["USD ($)", "INR (₹)", "EUR (€)", "GBP (£)"], index=["USD ($)", "INR (₹)", "EUR (€)", "GBP (£)"].index(s_curr))
with c_in3:
    budget = st.number_input("Max Budget:", min_value=5, max_value=100000, value=s_budget, step=5)

interests = st.text_area(
    "Recipient's Interests, Hobbies & Vibe:",
    value=s_interests,
    height=95,
    placeholder="e.g., Loves sci-fi movies, cooking pasta, cats, and hates clutter...",
)

b1, b2 = st.columns(2)
with b1:
    summon_btn = st.button("🎁 Summon the Elves & Santa!", type="primary")
with b2:
    reroll_btn = st.button("🔄 Ask the Elves Again (Fresh Ideas)")

if summon_btn or reroll_btn:
    if reroll_btn:
        st.session_state.reroll_count += 1
    else:
        st.session_state.reroll_count = 0

    if not api_key:
        st.error("Please add GEMINI_API_KEY in Streamlit Secrets or the left sidebar.")
    elif not interests.strip():
        st.warning("Please enter at least one interest or hobby so the elves have something to argue about!")
    else:
        person_label = recipient_name.strip() if recipient_name.strip() else "This Recipient"
        twist_seed = random.randint(100, 999) + st.session_state.reroll_count

        with st.spinner("🧝‍♂️ Barnaby, 🧝‍♀️ Holly, and 🧝 Pip are loudly arguing in the workshop..."):
            try:
                client = genai.Client(api_key=api_key)
                prompt = (
                    f"You are running Santa's Workshop Gift Finder. Recipient: {person_label}. Interests: {interests}. "
                    f"Strict Max Budget: {budget} {currency}. Variation seed #{twist_seed} (make every gift idea distinct and creative). "
                    "Three elves must pitch ONE specific real-world gift within budget and argue with each other in lively, funny dialogue: "
                    "1) Barnaby (Practical Elf: loves usefulness, durability, value for money), "
                    "2) Holly (Sentimental Elf: loves emotional meaning, nostalgia, personal touches), "
                    "3) Pip (Chaotic Elf: loves weird, hilarious, unexpected wild-card gifts and teases Barnaby & Holly). "
                    "Then Santa Claus makes the final executive decision—picking either one elf's gift or a clever combo within budget—with a warm, jolly 2-sentence explanation. "
                    "Return ONLY valid JSON with keys: "
                    "practical_elf (dict: gift_name, estimated_price, argument), "
                    "sentimental_elf (dict: gift_name, estimated_price, argument), "
                    "chaotic_elf (dict: gift_name, estimated_price, argument), "
                    "debate_banter (list of 3 short back-and-forth banter lines between Barnaby, Holly, and Pip), "
                    "santa_verdict (dict: winning_gift, estimated_price, winning_elf, reason)."
                )

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.85,
                    ),
                )
                data = json.loads(response.text)
                data["person"] = person_label
                st.session_state.last_result = data
            except Exception as e:
                st.error(f"Workshop sleigh hiccup: {e}")

if st.session_state.last_result:
    res = st.session_state.last_result
    st.divider()
    st.subheader(f"🗣️ The Great Elf Debate for {res.get('person', 'Your Recipient')}")

    e1, e2, e3 = st.columns(3)

    with e1:
        p_elf = res.get("practical_elf", {})
        st.info(
            f"### 🧝‍♂️ Barnaby (Practical)\n"
            f"**Pitch:** {p_elf.get('gift_name', '')}\n\n"
            f"**Est. Price:** {p_elf.get('estimated_price', '')}\n\n"
            f"\"{p_elf.get('argument', '')}\""
        )

    with e2:
        s_elf = res.get("sentimental_elf", {})
        st.success(
            f"### 🧝‍♀️ Holly (Sentimental)\n"
            f"**Pitch:** {s_elf.get('gift_name', '')}\n\n"
            f"**Est. Price:** {s_elf.get('estimated_price', '')}\n\n"
            f"\"{s_elf.get('argument', '')}\""
        )

    with e3:
        c_elf = res.get("chaotic_elf", {})
        st.warning(
            f"### 🧝 Pip (Chaotic)\n"
            f"**Pitch:** {c_elf.get('gift_name', '')}\n\n"
            f"**Est. Price:** {c_elf.get('estimated_price', '')}\n\n"
            f"\"{c_elf.get('argument', '')}\""
        )

    banter = res.get("debate_banter", [])
    if banter:
        with st.expander("🔥 Live Workshop Cross-Talk (Read the Elves Roast Each Other)", expanded=True):
            for line in banter:
                st.write(f"• {line}")

    santa = res.get("santa_verdict", {})
    st.subheader("🎅 Santa's Final Official Verdict")
    st.error(
        f"### 🏆 Winning Gift: {santa.get('winning_gift', '')} ({santa.get('estimated_price', '')})\n"
        f"**Backed By:** {santa.get('winning_elf', 'Santa Claus')}\n\n"
        f"**Santa's Reason:** {santa.get('reason', '')}"
    )

    if st.button("📌 Save This Gift to Santa's Nice List"):
        st.session_state.saved_gifts.append(
            {
                "person": res.get("person", "Recipient"),
                "gift": santa.get("winning_gift", "Mystery Gift"),
                "price": santa.get("estimated_price", ""),
            }
        )
        st.rerun()
