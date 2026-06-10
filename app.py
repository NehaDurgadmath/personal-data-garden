import streamlit as st
from utils.sentiment import analyze_mood
from utils.data_manager import save_entry, load_entries, get_stats
import base64
import os

st.set_page_config(
    page_title="🌱 Personal Data Garden",
    page_icon="🌸",
    layout="wide"
)

# Load background video
def get_video_base64(video_path):
    with open(video_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

video_base64 = get_video_base64("bckgd.mp4")

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');
    
    * {{ font-family: 'Nunito', sans-serif; }}
    
    .stApp {{
        background: transparent;
    }}
    
    #video-bg {{
        position: fixed;
        top: 0; left: 0;
        width: 100vw; height: 100vh;
        object-fit: cover;
        z-index: -1;
        opacity: 0.5;
    }}
    
    .glass {{
        background: rgba(255, 240, 245, 0.75);
        backdrop-filter: blur(12px);
        border-radius: 24px;
        padding: 28px;
        border: 2px solid rgba(255, 182, 193, 0.4);
        box-shadow: 0 8px 32px rgba(180, 120, 160, 0.15);
        margin-bottom: 20px;
    }}
    
    .plant-stage {{
        font-size: 100px;
        text-align: center;
        padding: 20px;
        filter: drop-shadow(0 4px 8px rgba(0,0,0,0.1));
        animation: float 3s ease-in-out infinite;
    }}
    
    @keyframes float {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-10px); }}
    }}
    
    .era-label {{
        text-align: center;
        font-size: 18px;
        color: #9b6b8a;
        font-style: italic;
        font-weight: 600;
        margin: 8px 0;
    }}
    
    .stat-pill {{
        background: rgba(255, 182, 193, 0.4);
        border-radius: 20px;
        padding: 8px 16px;
        display: inline-block;
        margin: 4px;
        font-size: 14px;
        color: #7c4f6e;
        font-weight: 700;
        border: 1px solid rgba(255, 182, 193, 0.6);
    }}
    
    .progress-bar-bg {{
        background: rgba(255, 182, 193, 0.3);
        border-radius: 20px;
        height: 16px;
        margin: 8px 0;
        overflow: hidden;
        border: 1px solid rgba(255, 182, 193, 0.5);
    }}
    
    .progress-bar-fill {{
        height: 100%;
        border-radius: 20px;
        background: linear-gradient(90deg, #ffb6c1, #dda0dd);
        transition: width 0.5s ease;
    }}
    
    .title-main {{
        font-size: 42px;
        font-weight: 800;
        color: #7c4f6e;
        text-shadow: 2px 2px 0px rgba(255,182,193,0.5);
        margin: 0;
    }}
    
    .stTextArea textarea {{
        background: rgba(255, 248, 250, 0.9) !important;
        border: 2px solid #ffb6c1 !important;
        border-radius: 16px !important;
        font-family: 'Nunito', sans-serif !important;
        font-size: 15px !important;
        color: #5a3a4a !important;
    }}
    
    .stButton button {{
        background: linear-gradient(135deg, #ffb6c1, #dda0dd) !important;
        color: white !important;
        border: none !important;
        border-radius: 20px !important;
        font-family: 'Nunito', sans-serif !important;
        font-weight: 800 !important;
        font-size: 16px !important;
        padding: 12px 24px !important;
        box-shadow: 0 4px 15px rgba(221, 160, 221, 0.4) !important;
        transition: transform 0.2s !important;
    }}
    
    .stButton button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(221, 160, 221, 0.6) !important;
    }}

    section[data-testid="stSidebar"] {{
        background: rgba(255, 240, 245, 0.85) !important;
        backdrop-filter: blur(12px) !important;
        border-right: 2px solid rgba(255, 182, 193, 0.3) !important;
    }}
    
    .weather-badge {{
        font-size: 32px;
        text-align: center;
        margin: 8px 0;
    }}
</style>

<video id="video-bg" autoplay muted loop playsinline>
    <source src="data:video/mp4;base64,{video_base64}" type="video/mp4">
</video>
""", unsafe_allow_html=True)

# Plant growth stages based on entry count
PLANT_STAGES = {
    0:  {"emoji": "🌰", "name": "Seed",        "desc": "Your journey begins..."},
    1:  {"emoji": "🌱", "name": "Sprout",       "desc": "Something is waking up"},
    2:  {"emoji": "🌿", "name": "Seedling",     "desc": "Growing slowly, surely"},
    3:  {"emoji": "☘️", "name": "Young Plant",  "desc": "Finding your roots"},
    4:  {"emoji": "🍀", "name": "Leafing Out",  "desc": "Reaching for the light"},
    5:  {"emoji": "🌾", "name": "Growing",      "desc": "Strong and steady"},
    6:  {"emoji": "🌺", "name": "Budding",      "desc": "Almost blooming..."},
    7:  {"emoji": "🌸", "name": "Flowering",    "desc": "In full beautiful bloom"},
    8:  {"emoji": "🍓", "name": "Fruiting",     "desc": "Bearing sweet fruits"},
    9:  {"emoji": "🌳", "name": "Full Tree",    "desc": "A whole world of growth"},
}

WEATHER = {
    "sunflower": "☀️ Sunny", "rose": "🌤️ Breezy",
    "daisy": "⛅ Cloudy",    "rainbow": "🌈 After Rain",
    "cherry_blossom": "🌸 Magical", "rain": "🌧️ Rainy",
    "storm": "⛈️ Stormy",   "willow": "🌫️ Misty",
    "mushroom": "🍄 Mysterious"
}

# Load data
df = load_entries()
stats = get_stats(df)
total_entries = len(df) if not df.empty else 0
stage_index = min(total_entries, 9)
stage = PLANT_STAGES[stage_index]
next_stage = PLANT_STAGES[min(stage_index + 1, 9)]
progress = (total_entries % 1) if total_entries >= 9 else total_entries - stage_index + 1

# Sidebar
with st.sidebar:
    st.markdown(f"<p class='title-main' style='font-size:24px'>🌸 My Garden</p>", unsafe_allow_html=True)
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.markdown(f"<div class='plant-stage'>{stage['emoji']}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='era-label'>{stage['name']}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='era-label' style='font-size:14px'>{stage['desc']}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if stats:
        st.markdown("<div class='glass'>", unsafe_allow_html=True)
        st.markdown(f"<span class='stat-pill'>🗓️ {stats['total_days']} days</span>", unsafe_allow_html=True)
        st.markdown(f"<span class='stat-pill'>💫 {stats['avg_mood']} mood</span>", unsafe_allow_html=True)
        st.markdown(f"<span class='stat-pill'>🌟 {stats['top_emotion']}</span>", unsafe_allow_html=True)
        st.markdown(f"<br><div class='era-label'>✨ {stats['current_era']}</div>", unsafe_allow_html=True)
        
        # Progress to next stage
        entries_in_stage = total_entries - stage_index
        pct = min(int((entries_in_stage / 1) * 100), 100) if stage_index < 9 else 100
        st.markdown(f"<p style='color:#9b6b8a;font-size:13px;margin:8px 0'>Next: {next_stage['emoji']} {next_stage['name']}</p>", unsafe_allow_html=True)
        st.markdown(f"<div class='progress-bar-bg'><div class='progress-bar-fill' style='width:{pct}%'></div></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# Main content
st.markdown("<p class='title-main'>🌱 Personal Data Garden</p>", unsafe_allow_html=True)
st.markdown("<p style='color:#b08aa0;font-size:17px;margin-bottom:24px'><i>Your emotions grow something beautiful, one day at a time 🌸</i></p>", unsafe_allow_html=True)

col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.markdown("### 📝 How are you feeling today?")
    journal_input = st.text_area(
        "Write freely. The garden is listening. 🌿",
        height=180,
        placeholder="Today I felt... something shifted... I noticed...",
        label_visibility="visible"
    )
    
    if st.button("🌱 Plant Today's Entry", use_container_width=True):
        if journal_input.strip():
            with st.spinner("Your garden is growing... 🌿"):
                try:
                    mood = analyze_mood(journal_input)
                    save_entry(journal_input, mood)
                    
                    new_stage_index = min(total_entries + 1, 9)
                    new_stage = PLANT_STAGES[new_stage_index]
                    weather = WEATHER.get(mood.get("garden_element", "daisy"), "🌤️")
                    
                    st.success(f"✨ Entry planted! Your garden grows...")
                    
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.metric("Mood", mood["mood_score"])
                    with c2:
                        st.metric("Emotion", mood["primary_emotion"])
                    with c3:
                        st.metric("Weather", weather)
                    
                    st.markdown(f"<div class='era-label' style='font-size:22px'>Today's Era: \"{mood['era_label']}\" {new_stage['emoji']}</div>", unsafe_allow_html=True)
                    
                    if new_stage_index > stage_index:
                        st.balloons()
                        st.success(f"🎉 Your plant leveled up to: {new_stage['emoji']} {new_stage['name']}!")
                        
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
        else:
            st.warning("Write something first 🌸")
    st.markdown("</div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.markdown("### 🌿 Growth Journey")
    for i, (k, v) in enumerate(PLANT_STAGES.items()):
        if i <= stage_index:
            st.markdown(f"<span class='stat-pill'>{v['emoji']} {v['name']}</span>", unsafe_allow_html=True)
        else:
            st.markdown(f"<span style='color:#ccc;font-size:13px;margin:2px 4px;display:inline-block'>🔒 {v['name']}</span>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Recent entries
if not df.empty:
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.markdown("### 🌸 Recent Garden Memories")
    recent = df.tail(5).iloc[::-1]
    for _, row in recent.iterrows():
        weather_icon = WEATHER.get(row.get('garden_element', 'daisy'), '🌤️')
        with st.expander(f"{weather_icon} {row['date']} — *{row['era_label']}*"):
            st.write(row['journal'])
            st.caption(f"Mood: {row['mood_score']} | Feeling: {row['primary_emotion']} | Grew: {row.get('garden_element','?')}")
    st.markdown("</div>", unsafe_allow_html=True)