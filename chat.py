import streamlit as st
from datetime import datetime
import requests
import json
import pyttsx3
import speech_recognition as sr
import base64
from callollama import callOLLAMA  # Your Ollama integration file
import base64

# Initialize TTS engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)

# Page config
st.set_page_config(page_title="Smart Chatbot 🤖", layout="wide")

# Sidebar theme toggle
st.sidebar.title("🌗 Theme")
theme_mode = st.sidebar.radio("Choose Theme", ("🌞 Light", "🌙 Dark"))

# Inject full-page background style with neon text
dark_css = """
    <style>
    html, body, [class*="css"]  {
        background-color: #000000 !important;
        color: #ffffff !important;
    }
    .neon-text {
        color: #39ff14;
        text-shadow: 0 0 5px #39ff14, 0 0 10px #39ff14;
    }
    .stTextInput > div > input {
        background-color: #1e1e1e !important;
        color: #39ff14 !important;
    }
    .stButton>button {
        background-color: #39ff14 !important;
        color: black !important;
        border-radius: 10px;
    }
    .message-bubble {
        padding: 10px 15px;
        border-radius: 15px;
        margin: 5px 0;
        max-width: 90%;
        word-wrap: break-word;
    }
    .user-msg {
        background-color: #005eff;
        color: white;
        align-self: flex-end;
    }
    .bot-msg {
        background-color: #111;
        color: #39ff14;
        align-self: flex-start;
    }
    </style>
"""

light_css = """
    <style>
    html, body, [class*="css"] {
        background-color: #f2f2f2 !important;
        color: black !important;
    }
    .neon-text {
        color: #00c8ff;
        text-shadow: 0 0 5px #00c8ff, 0 0 10px #00c8ff;
    }
    .stTextInput > div > input {
        background-color: #fff !important;
        color: black !important;
    }
    .stButton>button {
        background-color: #00c8ff !important;
        color: white !important;
        border-radius: 10px;
    }
    .message-bubble {
        padding: 10px 15px;
        border-radius: 15px;
        margin: 5px 0;
        max-width: 90%;
        word-wrap: break-word;
    }
    .user-msg {
        background-color: #007BFF;
        color: white;
        align-self: flex-end;
    }
    .bot-msg {
        background-color: #e0e0e0;
        color: black;
        align-self: flex-start;
    }
    </style>
"""

# Apply CSS
st.markdown(dark_css if theme_mode == "🌙 Dark" else light_css, unsafe_allow_html=True)

# Title
st.markdown('<h1 class="neon-text">🤖 Smart Chatbot</h1>', unsafe_allow_html=True)

# Session State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant",
        "content": "🤖 Hello, I am your smart chatbot. How can I help you?",
        "timestamp": datetime.now().strftime("%H:%M:%S")
    }]
if "is_typing" not in st.session_state:
    st.session_state.is_typing = False

# Voice Input Function
def record_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎤 Speak now...")
        audio = recognizer.listen(source)
        try:
            return recognizer.recognize_google(audio)
        except:
            return "Sorry, I couldn't understand."

# Voice Output Function
def speak(text):
    engine.say(text)
    engine.runAndWait()

# Display Chat Messages
for msg in st.session_state.messages:
    role_class = "user-msg" if msg["role"] == "user" else "bot-msg"
    st.markdown(
        f"<div class='message-bubble {role_class}'>[{msg['timestamp']}] {msg['content']}</div>",
        unsafe_allow_html=True
    )

# Typing Indicator
if st.session_state.is_typing:
    with st.spinner("⌛ Bot is typing..."):
        pass

# User Input Area
st.markdown("---")
col1, col2 = st.columns([6, 1])
with col1:
    user_input = st.text_input("💬 Type here or use mic:", placeholder="Ask me anything...")

with col2:
    if st.button("🎤 Mic"):
        user_input = record_voice()
        st.rerun()

# Send Message
if st.button("📤 Send") and user_input.strip():
    st.session_state.messages.append({
        "role": "user",
        "content": user_input.strip(),
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })
    st.session_state.is_typing = True
    st.rerun()

# Bot Response
if st.session_state.is_typing:
    last_msg = st.session_state.messages[-1]["content"]
    response = callOLLAMA(last_msg)
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })
    st.session_state.is_typing = False
    speak(response)
    st.rerun()

# Clear and Export Chat Buttons
col3, col4 = st.columns([1, 1])
with col3:
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = [{
            "role": "assistant",
            "content": "🤖 Hello, I am your smart chatbot. How can I help you?",
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }]
        st.rerun()

with col4:
    if st.button("💾 Export Chat"):
        if len(st.session_state.messages) > 1:
            chat_content = "\n".join(
                f"[{msg['timestamp']}] {'You' if msg['role'] == 'user' else 'Bot'}: {msg['content']}"
                for msg in st.session_state.messages
            )
            b64 = base64.b64encode(chat_content.encode()).decode()
            href = f'<a href="data:file/txt;base64,{b64}" download="chat_history.txt">📄 Click to download chat history</a>'
            st.markdown(href, unsafe_allow_html=True)
        else:
            st.warning("No messages to export yet.")

with open("images/cb.png", "rb") as img_file:
    encoded = base64.b64encode(img_file.read()).decode()

# Inject into HTML
st.markdown(f"""
<style>
.floating-image {{
    position: fixed;
    bottom: 20px;
    right: 20px;
    width: 60px;
    height: 60px;
    z-index: 9999;
    transition: transform 0.3s ease;
}}
.floating-image:hover {{
    transform: scale(1.2);
}}
.tooltip-container {{
    position: fixed;
    bottom: 90px;
    right: 20px;
    background: #39ff14;
    color: black;
    padding: 8px 12px;
    border-radius: 8px;
    font-family: 'Courier New', monospace;
    font-size: 14px;
    box-shadow: 0 0 8px #39ff14;
    opacity: 0;
    transition: opacity 0.3s ease;
    z-index: 10000;
}}
.floating-wrapper:hover .tooltip-container {{
    opacity: 1;
}}
</style>

<div class="floating-wrapper">
    <div class="tooltip-container">👋 Welcome!</div>
    <img src="data:image/png;base64,{encoded}" class="floating-image" />
</div>
""", unsafe_allow_html=True)

