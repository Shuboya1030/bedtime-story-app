import streamlit as st
from openai import OpenAI
import edge_tts
import asyncio
import tempfile
import os

# --- Page Config ---
st.set_page_config(page_title="Bedtime Story Teller", page_icon="🌙", layout="centered")

st.title("🌙 Bedtime Story Teller")
st.markdown("Generate a personalized bedtime story for your child, read aloud by AI.")

# --- Sidebar: API Key ---
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("OpenAI API Key", type="password", help="Get yours at platform.openai.com")
    if not api_key:
        api_key = os.environ.get("OPENAI_API_KEY", "")
    voice = st.selectbox("Narrator Voice", [
        "en-US-AnaNeural",       # Child-friendly female
        "en-US-AndrewNeural",    # Warm male
        "en-GB-SoniaNeural",     # British female
        "en-AU-WilliamNeural",   # Australian male
    ], help="Choose the narrator's voice")

# --- Main Form ---
col1, col2 = st.columns(2)
with col1:
    age = st.slider("Child's Age", min_value=2, max_value=12, value=5)
with col2:
    theme = st.selectbox("Story Theme", [
        "Dinosaurs",
        "Princess & Castle",
        "Space Adventure",
        "Underwater Ocean",
        "Magical Forest",
        "Friendly Robots",
        "Pirate Treasure",
    ])

extra = st.text_input("Any special requests?", placeholder="e.g. include a golden dragon named Sparky")

generate = st.button("✨ Generate Story", type="primary", use_container_width=True)


# --- Story Generation ---
def generate_story(api_key: str, age: int, theme: str, extra: str) -> str:
    client = OpenAI(api_key=api_key)
    system_prompt = (
        "You are a warm, imaginative storyteller who writes bedtime stories for children. "
        "The story should be age-appropriate, calming toward the end, and around 300-500 words. "
        "Use vivid but simple language. End with the character falling asleep or settling down peacefully."
    )
    user_prompt = f"Write a bedtime story for a {age}-year-old child. Theme: {theme}."
    if extra:
        user_prompt += f" Special request: {extra}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content


async def text_to_speech(text: str, voice: str) -> str:
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tmp.close()
    communicate = edge_tts.Communicate(text, voice, rate="-10%")
    await communicate.save(tmp.name)
    return tmp.name


# --- Run ---
if generate:
    if not api_key:
        st.error("Please enter your OpenAI API key in the sidebar.")
        st.stop()

    with st.spinner("Writing your story..."):
        story = generate_story(api_key, age, theme, extra)

    st.subheader("📖 Your Story")
    st.write(story)

    with st.spinner("Converting to audio..."):
        audio_path = asyncio.run(text_to_speech(story, voice))

    st.subheader("🔊 Listen")
    with open(audio_path, "rb") as f:
        st.audio(f.read(), format="audio/mp3")

    # Clean up temp file
    os.unlink(audio_path)
