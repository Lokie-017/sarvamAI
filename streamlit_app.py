"""
Streamlit UI for Multilingual College Assistant.

This provides a web interface for the college information assistant,
supporting queries in English, Telugu, and Hindi.
Features multilingual voice interaction.
"""

import json
import os
import streamlit as st
from pathlib import Path
from datetime import datetime
from sarvam_api import get_llm_response, get_voice_response, get_multilingual_response
from voice_handler import VoiceHandler, format_response_for_speech


# ==============================
# Page Configuration
# ==============================

st.set_page_config(
    page_title="College Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==============================
# Theme Toggle Function
# ==============================

def apply_theme(dark_mode: bool):
    """Apply light or dark theme styling."""
    if dark_mode:
        theme_colors = {
            "primary": "#1f77b4",
            "bg_main": "#0e1117",
            "bg_secondary": "#1a1a2e",
            "text_primary": "#ececf1",
            "text_secondary": "#8b949e",
            "response_bg": "#161b22",
            "response_border": "#30363d",
            "user_bg": "#1a3a3a",
        }
    else:
        theme_colors = {
            "primary": "#1f77b4",
            "bg_main": "#ffffff",
            "bg_secondary": "#f0f2f6",
            "text_primary": "#262730",
            "text_secondary": "#686c76",
            "response_bg": "#e8f4f8",
            "response_border": "#1f77b4",
            "user_bg": "#f5f5f5",
        }
    
    st.markdown(f"""
        <style>
        .main-header {{
            color: {theme_colors['primary']};
            text-align: center;
            margin-bottom: 2rem;
        }}
        .response-box {{
            background-color: {theme_colors['response_bg']};
            padding: 1rem;
            border-left: 4px solid {theme_colors['response_border']};
            border-radius: 0.5rem;
            margin: 1rem 0;
            color: {theme_colors['text_primary']};
        }}
        .user-message {{
            background-color: {theme_colors['user_bg']};
            padding: 1rem;
            border-left: 4px solid {theme_colors['primary']};
            border-radius: 0.5rem;
            margin: 1rem 0;
            color: {theme_colors['text_primary']};
        }}
        .message-timestamp {{
            color: {theme_colors['text_secondary']};
            font-size: 0.85rem;
            margin-top: 0.5rem;
        }}
        </style>
    """, unsafe_allow_html=True)

# ==============================
# Custom Styling
# ==============================

st.markdown("""
    <style>
    .main-header {
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .response-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-left: 4px solid #1f77b4;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .user-message {
        background-color: #f5f5f5;
        padding: 1rem;
        border-left: 4px solid #1f77b4;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .message-timestamp {
        color: #8b949e;
        font-size: 0.85rem;
        margin-top: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)


# ==============================
# Functions
# ==============================

@st.cache_data
def load_knowledge_base(kb_path: str = "knowledge_base.json") -> dict:
    """Load the college knowledge base from JSON file."""
    try:
        with open(kb_path, "r", encoding="utf-8") as f:
            knowledge_base = json.load(f)
        return knowledge_base
    except FileNotFoundError:
        st.error(f"Error: Knowledge base file '{kb_path}' not found.")
        return {}
    except json.JSONDecodeError:
        st.error(f"Error: Failed to parse '{kb_path}'. Please ensure it's valid JSON.")
        return {}


def convert_kb_to_context(knowledge_base: dict) -> str:
    """Convert knowledge base dictionary to a formatted context string."""
    context_lines = []
    
    if "college_name" in knowledge_base:
        context_lines.append(f"College Name: {knowledge_base['college_name']}")
    if "college_location" in knowledge_base:
        context_lines.append(f"Location: {knowledge_base['college_location']}")
    if "college_timing" in knowledge_base:
        context_lines.append(f"College Timings: {knowledge_base['college_timing']}")
    if "college_email" in knowledge_base:
        context_lines.append(f"Email: {knowledge_base['college_email']}")
    if "college_phone" in knowledge_base:
        context_lines.append(f"Phone: {knowledge_base['college_phone']}")
    
    context_lines.append("\n--- HEAD OF DEPARTMENTS ---")
    if "hod_name" in knowledge_base:
        for dept, name in knowledge_base["hod_name"].items():
            email = knowledge_base.get("hod_email", {}).get(dept, "Not provided")
            context_lines.append(f"{dept.upper()}: {name} ({email})")
    
    context_lines.append("\n--- LIBRARY INFORMATION ---")
    if "library_hours" in knowledge_base:
        lib = knowledge_base["library_hours"]
        context_lines.append(f"Weekday Hours: {lib.get('monday_friday', 'Not provided')}")
        context_lines.append(f"Saturday: {lib.get('saturday', 'Not provided')}")
        context_lines.append(f"Book Issue Limit: {lib.get('book_issue_limit', 'Not provided')}")
        context_lines.append(f"Issue Duration: {lib.get('book_issue_duration_days', 'Not provided')} days")
        context_lines.append(f"Email: {lib.get('library_email', 'Not provided')}")
    
    context_lines.append("\n--- EXAMINATION DATES ---")
    if "exam_dates" in knowledge_base:
        exams = knowledge_base["exam_dates"]
        for exam_type, details in exams.items():
            context_lines.append(
                f"{exam_type.replace('_', ' ').title()}: "
                f"{details.get('start_date', 'TBD')} to {details.get('end_date', 'TBD')}"
            )
    
    context_lines.append("\n--- TIMETABLE ---")
    if "timetable" in knowledge_base:
        for course, schedule in knowledge_base["timetable"].items():
            context_lines.append(f"{course}: Classes from 9AM-5PM with breaks as per schedule")
    
    return "\n".join(context_lines)


def display_college_info(knowledge_base: dict):
    """Display college information in the sidebar."""
    st.sidebar.markdown("### 📚 College Information")
    
    if "college_name" in knowledge_base:
        st.sidebar.markdown(f"**{knowledge_base['college_name']}**")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if "college_location" in knowledge_base:
            st.sidebar.markdown(f"📍 **Location**\n{knowledge_base['college_location']}")
    with col2:
        if "college_timing" in knowledge_base:
            st.sidebar.markdown(f"⏰ **Timing**\n{knowledge_base['college_timing']}")
    
    st.sidebar.divider()
    
    if "college_phone" in knowledge_base:
        st.sidebar.markdown(f"📞 {knowledge_base['college_phone']}")
    if "college_email" in knowledge_base:
        st.sidebar.markdown(f"📧 {knowledge_base['college_email']}")


def display_hods(knowledge_base: dict):
    """Display Head of Departments information."""
    if "hod_name" not in knowledge_base:
        return
    
    st.sidebar.markdown("### 👨‍💼 Head of Departments")
    with st.sidebar.expander("View HODs"):
        for dept, name in knowledge_base["hod_name"].items():
            email = knowledge_base.get("hod_email", {}).get(dept, "Not provided")
            st.write(f"**{dept.upper()}**\n{name}\n📧 {email}")


def display_library_info(knowledge_base: dict):
    """Display library information."""
    if "library_hours" not in knowledge_base:
        return
    
    st.sidebar.markdown("### 📖 Library")
    with st.sidebar.expander("View Library Info"):
        lib = knowledge_base["library_hours"]
        st.write(f"**Weekday Hours (Mon-Fri)**\n{lib.get('monday_friday', 'N/A')}")
        st.write(f"**Saturday**\n{lib.get('saturday', 'N/A')}")
        st.write(f"**Book Issue Limit**\n{lib.get('book_issue_limit', 'N/A')}")
        st.write(f"**Issue Duration**\n{lib.get('book_issue_duration_days', 'N/A')} days")
        if "library_email" in lib:
            st.write(f"📧 {lib['library_email']}")


def display_exam_dates(knowledge_base: dict):
    """Display examination dates."""
    if "exam_dates" not in knowledge_base:
        return
    
    st.sidebar.markdown("### 📝 Exam Dates")
    with st.sidebar.expander("View Exam Schedule"):
        exams = knowledge_base["exam_dates"]
        for exam_type, details in exams.items():
            st.write(
                f"**{exam_type.replace('_', ' ').title()}**\n"
                f"{details.get('start_date', 'TBD')} to {details.get('end_date', 'TBD')}"
            )


def export_chat_history() -> str:
    """Export chat history as a formatted string."""
    if not st.session_state.chat_history:
        return "No chat history to export."
    
    export_text = "=== College Assistant Chat History ===\n"
    export_text += f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    export_text += "=" * 50 + "\n\n"
    
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            lang = msg.get("language", "English")
            timestamp = msg.get("timestamp", "N/A")
            export_text += f"[{timestamp}] You ({lang}):\n{msg['query']}\n\n"
        else:
            timestamp = msg.get("timestamp", "N/A")
            export_text += f"[{timestamp}] Assistant:\n{msg['response']}\n\n"
        export_text += "-" * 50 + "\n"
    
    return export_text


# ==============================
# Main App
# ==============================

def main():
    # Initialize session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    if "api_key_set" not in st.session_state:
        st.session_state.api_key_set = bool(os.getenv("SARVAM_API_KEY"))
    
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    
    if "voice_handler" not in st.session_state:
        st.session_state.voice_handler = VoiceHandler()
    
    if "use_voice_input" not in st.session_state:
        st.session_state.use_voice_input = False
    
    if "use_voice_output" not in st.session_state:
        st.session_state.use_voice_output = False
    
    if "show_all_languages" not in st.session_state:
        st.session_state.show_all_languages = False
    
    # Load knowledge base
    knowledge_base = load_knowledge_base()
    
    if not knowledge_base:
        st.error("Failed to load knowledge base. Please check the knowledge_base.json file.")
        return
    
    # Header
    st.markdown("<h1 class='main-header'>🎓 Multilingual College Assistant</h1>", unsafe_allow_html=True)
    
    # Sidebar - Settings
    st.sidebar.markdown("## ⚙️ Settings & Preferences")
    
    # Dark/Light Mode Toggle
    col1, col2 = st.sidebar.columns([1, 2])
    with col1:
        st.markdown("🌙")
    with col2:
        st.session_state.dark_mode = st.toggle("Dark Mode", value=st.session_state.dark_mode)
    
    # Apply theme
    apply_theme(st.session_state.dark_mode)
    
    st.sidebar.divider()
    
    # API Key Check
    if not st.session_state.api_key_set:
        st.sidebar.warning("⚠️ SARVAM_API_KEY not set!\nPlease set the environment variable.")
        st.error(
            "**SARVAM_API_KEY environment variable is not set.**\n\n"
            "To use this assistant, please:\n"
            "1. Get your API key from [sarvam.ai](https://sarvam.ai)\n"
            "2. Set the environment variable: `SARVAM_API_KEY=your_key_here`\n"
            "3. Restart the Streamlit app"
        )
        return
    
    # Language selection
    language = st.sidebar.selectbox(
        "🌐 Select Language",
        ["English", "Telugu (తెలుగు)", "Hindi (हिंदी)"]
    )
    
    st.sidebar.divider()
    
    # Show All Languages Toggle
    col1, col2 = st.sidebar.columns([1, 2])
    with col1:
        st.markdown("🌍")
    with col2:
        st.session_state.show_all_languages = st.toggle(
            "Show All Languages",
            value=st.session_state.show_all_languages,
            help="Show answers in English, Telugu & Hindi"
        )
    
    st.sidebar.divider()
    
    # Voice Settings
    st.sidebar.markdown("### 🎤 Voice Settings")
    
    # Check microphone availability
    mic_available = st.session_state.voice_handler.is_microphone_available()
    
    if not mic_available:
        st.sidebar.warning("⚠️ Microphone not detected. Voice input disabled.")
    else:
        st.sidebar.success("✅ Microphone detected")
    
    # Voice input toggle
    col1, col2 = st.sidebar.columns([1, 2])
    with col1:
        st.markdown("🎙️")
    with col2:
        st.session_state.use_voice_input = st.toggle(
            "Voice Input",
            value=st.session_state.use_voice_input,
            disabled=not mic_available
        )
    
    # Voice output toggle
    col1, col2 = st.sidebar.columns([1, 2])
    with col1:
        st.markdown("🔊")
    with col2:
        tts_available = st.session_state.voice_handler.tts_available
        st.session_state.use_voice_output = st.toggle(
            "Voice Output",
            value=st.session_state.use_voice_output,
            disabled=not tts_available
        )
        if not tts_available:
            st.caption("⚠️ Not available on this platform")
    
    
    st.sidebar.divider()
    
    # Display college info in sidebar
    
    # Display college info in sidebar
    display_college_info(knowledge_base)
    display_hods(knowledge_base)
    display_library_info(knowledge_base)
    display_exam_dates(knowledge_base)
    
    # Chat management in sidebar
    st.sidebar.divider()
    st.sidebar.markdown("### 💬 Chat Management")
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    
    with col2:
        if st.button("📥 Export Chat", use_container_width=True):
            st.session_state.export_ready = True
    
    # Show export download button if ready
    if st.session_state.get("export_ready", False):
        export_data = export_chat_history()
        st.sidebar.download_button(
            label="📥 Download Chat History",
            data=export_data,
            file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
            use_container_width=True
        )
        st.session_state.export_ready = False
    
    st.sidebar.divider()
    
    # ============================================================
    # MAIN CONTENT AREA - CHAT INTERFACE
    # ============================================================
    
    st.markdown("### 💬 Ask Your Questions")
    
    if st.session_state.use_voice_input:
        st.markdown("<p style='color: gray; font-size: 0.9rem;'>🎙️ Voice Mode - Press the button to start speaking</p>", unsafe_allow_html=True)
    else:
        st.markdown("<p style='color: gray; font-size: 0.9rem;'>Type your questions about college information, timings, departments, exams, library, and more!</p>", unsafe_allow_html=True)
    
    # Input section - Text or Voice Input
    if st.session_state.use_voice_input:
        # Voice input mode
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write("")
        with col2:
            if st.button("🎤 Start Speaking", use_container_width=True, key="voice_btn"):
                with st.spinner("👂 Listening..."):
                    user_query = st.session_state.voice_handler.listen_to_speech(language, timeout=10)
                    
                    if user_query:
                        st.success(f"✅ Heard: {user_query}")
                        st.session_state.voice_input_text = user_query
                    else:
                        st.error("❌ Could not understand. Please try again.")
        with col3:
            st.write("")
        
        # Use the recorded voice input if available
        if st.session_state.get("voice_input_text"):
            user_query = st.session_state.voice_input_text
            st.session_state.voice_input_text = None
            submit_button = True
        else:
            submit_button = False
            user_query = ""
    else:
        # Text input mode
        col1, col2 = st.columns([5, 1])
        with col1:
            user_query = st.text_input(
                "Your question:",
                placeholder="e.g., What are the library hours? / లైబ్రరీ సమయాలు ఏమిటి? / पुस्तकालय के घंटे क्या हैं?",
                label_visibility="collapsed"
            )
        
        with col2:
            submit_button = st.button("🔍 Ask", use_container_width=True)
    
    # Process query
    if submit_button and user_query:
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Add to chat history
        st.session_state.chat_history.append({
            "role": "user",
            "query": user_query,
            "language": language,
            "timestamp": timestamp
        })
        
        # Show loading state
        with st.spinner("🤔 Thinking..."):
            try:
                context = convert_kb_to_context(knowledge_base)
                
                # Get appropriate response type
                if st.session_state.show_all_languages:
                    # Get multilingual response
                    multilingual_responses = get_multilingual_response(user_query, context)
                    
                    if multilingual_responses:
                        assistant_timestamp = datetime.now().strftime("%H:%M:%S")
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "response": multilingual_responses,
                            "timestamp": assistant_timestamp,
                            "is_multilingual": True,
                            "is_voice_response": False
                        })
                        st.success("✅ Response received in all languages!")
                    else:
                        st.error("❌ Failed to get multilingual response.")
                elif st.session_state.use_voice_output:
                    response = get_voice_response(user_query, context)
                    
                    if response:
                        assistant_timestamp = datetime.now().strftime("%H:%M:%S")
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "response": response,
                            "timestamp": assistant_timestamp,
                            "is_voice_response": True
                        })
                        
                        # Speak the response if voice output is enabled
                        formatted_response = format_response_for_speech(response)
                        with st.spinner("🔊 Speaking..."):
                            st.session_state.voice_handler.speak_response(formatted_response, language)
                        
                        st.success("✅ Response received!")
                    else:
                        st.error("❌ Failed to get a response from the API.")
                else:
                    response = get_llm_response(user_query, context, voice_mode=False)
                    
                    if response:
                        assistant_timestamp = datetime.now().strftime("%H:%M:%S")
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "response": response,
                            "timestamp": assistant_timestamp,
                            "is_voice_response": False
                        })
                        st.success("✅ Response received!")
                    else:
                        st.error("❌ Failed to get a response from the API.")
                    
            except ValueError as e:
                st.error(f"❌ Error: {str(e)}")
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")
        
        st.rerun()
        
        # Display chat history
        if st.session_state.chat_history:
            st.markdown("---")
            st.markdown("### 📚 Conversation History")
            
            # Stats about chat
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Messages", len(st.session_state.chat_history))
            with col2:
                user_msgs = sum(1 for msg in st.session_state.chat_history if msg["role"] == "user")
                st.metric("Your Questions", user_msgs)
            with col3:
                assist_msgs = sum(1 for msg in st.session_state.chat_history if msg["role"] == "assistant")
                st.metric("Responses", assist_msgs)
            
            st.markdown("---")
            
            # Display in reverse order (latest first)
            for i, msg in enumerate(reversed(st.session_state.chat_history)):
                if msg["role"] == "user":
                    lang = msg.get("language", "English")
                    timestamp = msg.get("timestamp", "N/A")
                    st.markdown(
                        f"<div class='user-message'><b>👤 You</b> ({lang}) <span class='message-timestamp'>{timestamp}</span><br><br>{msg['query']}</div>",
                        unsafe_allow_html=True
                    )
                else:
                    timestamp = msg.get("timestamp", "N/A")
                    is_multilingual = msg.get("is_multilingual", False)
                    is_voice = "🔊" if msg.get("is_voice_response") else ""
                    
                    if is_multilingual:
                        # Display multilingual response with tabs
                        responses = msg['response']
                        st.markdown(
                            f"<div class='response-box'><b>🤖 Assistant</b> {is_voice} <span class='message-timestamp'>{timestamp}</span></div>",
                            unsafe_allow_html=True
                        )
                        
                        # Create tabs for each language
                        tab1, tab2, tab3 = st.tabs(["🇬🇧 English", "🇮🇳 Telugu", "🇮🇳 Hindi"])
                        
                        with tab1:
                            st.write(responses.get('english', 'No response available'))
                        
                        with tab2:
                            st.write(responses.get('telugu', 'No response available'))
                        
                        with tab3:
                            st.write(responses.get('hindi', 'No response available'))
                        
                        # Repeat audio button for voice output
                        if st.session_state.use_voice_output:
                            lang_choice = st.selectbox(
                                "Speak in language:",
                                ["English", "Telugu", "Hindi"],
                                key=f"lang_choice_{timestamp}"
                            )
                            if st.button(f"🔊 Speak {lang_choice}", key=f"repeat_{timestamp}"):
                                lang_key = lang_choice.lower()
                                formatted_response = format_response_for_speech(responses.get(lang_key, ''))
                                st.session_state.voice_handler.speak_response(formatted_response, lang_choice)
                    else:
                        # Display single language response
                        response_html = f"""
                        <div class='response-box'>
                            <b>🤖 Assistant</b> {is_voice} <span class='message-timestamp'>{timestamp}</span>
                            <br><br>
                            {msg['response']}
                        </div>
                        """
                        st.markdown(response_html, unsafe_allow_html=True)
                        
                        # Repeat audio button for voice responses
                        if msg.get("is_voice_response") and st.session_state.use_voice_output:
                            if st.button(f"🔊 Repeat", key=f"repeat_{timestamp}"):
                                formatted_response = format_response_for_speech(msg['response'])
                                st.session_state.voice_handler.speak_response(formatted_response, language)
                    
                    st.write("")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: gray; font-size: 0.8rem;'>"
        "Powered by Sarvam AI | Built with Streamlit | v4.0 (Voice + Multilingual Enabled)"
        "</p>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
