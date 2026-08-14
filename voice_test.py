import streamlit as st
from streamlit_mic_recorder import speech_to_text

st.title("🎤 NSE Voice Test")

st.write("Click Start Speaking and say: What is NSE?")

text = speech_to_text(
    language="en-IN",
    start_prompt="🎤 Start Speaking",
    stop_prompt="⏹️ Stop Speaking",
    just_once=True,
    key="voice_test"
)

if text:

    st.success("Voice detected!")

    st.write("You said:")

    st.write(text)

else:

    st.info("Waiting for your voice...")