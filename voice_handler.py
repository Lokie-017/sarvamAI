"""
Voice Handler Module for Multilingual College Assistant.

Handles speech-to-text and text-to-speech conversions.
Supports English, Telugu, and Hindi.
"""

import speech_recognition as sr
import pyttsx3
import os
from typing import Optional, Tuple


class VoiceHandler:
    """Handle voice input/output for the college assistant."""
    
    def __init__(self):
        """Initialize voice recognition and synthesis engines."""
        self.recognizer = sr.Recognizer()
        self.tts_engine = None
        self.tts_available = False
        
        # Try to initialize TTS engine, but don't fail if unavailable
        try:
            self.tts_engine = pyttsx3.init()
            
            # Configure TTS
            self.tts_engine.setProperty('rate', 150)  # Speech rate
            self.tts_engine.setProperty('volume', 0.9)  # Volume
            self.tts_available = True
        except Exception as e:
            # TTS not available in this environment (e.g., Streamlit Cloud on Linux)
            print(f"⚠️ Text-to-speech not available: {str(e)}")
            self.tts_available = False
        
        self.language_codes = {
            "English": "en-US",
            "Telugu (తెలుగు)": "te-IN",
            "Hindi (हिंदी)": "hi-IN"
        }
    
    def listen_to_speech(self, language: str, timeout: int = 10) -> Optional[str]:
        """
        Listen to user speech and convert to text.
        
        Args:
            language: The language to recognize ("English", "Telugu", or "Hindi")
            timeout: Maximum seconds to listen
        
        Returns:
            Transcribed text or None if recognition failed
        """
        try:
            with sr.Microphone() as source:
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen for audio
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=15)
            
            # Get language code
            lang_code = self.language_codes.get(language, "en-US")
            
            # Use Google Speech Recognition
            text = self.recognizer.recognize_google(audio, language=lang_code)
            return text
        
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            print(f"Speech recognition API error: {e}")
            return None
        except Exception as e:
            print(f"Error during speech recognition: {e}")
            return None
    
    def speak_response(self, text: str, language: str = "English") -> bool:
        """
        Speak out the response using text-to-speech.
        
        Args:
            text: The text to speak
            language: The language for speech output
        
        Returns:
            True if successful, False otherwise
        """
        # Check if TTS is available
        if not self.tts_available or self.tts_engine is None:
            print("⚠️ Text-to-speech is not available in this environment.")
            return False
        
        try:
            # Configure voice based on language
            voices = self.tts_engine.getProperty('voices')
            
            # Select appropriate voice
            if "Hindi" in language or "हिंदी" in language:
                # Try to use Hindi voice
                for voice in voices:
                    if "hindi" in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            elif "Telugu" in language or "తెలుగు" in language:
                # Try to use Telugu voice
                for voice in voices:
                    if "telugu" in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            else:
                # Use default English voice
                if len(voices) > 0:
                    self.tts_engine.setProperty('voice', voices[0].id)
            
            # Set speech rate for clarity
            self.tts_engine.setProperty('rate', 140)
            
            # Speak
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            
            return True
        
        except Exception as e:
            print(f"Error during text-to-speech: {e}")
            return False
    
    def is_microphone_available(self) -> bool:
        """Check if microphone is available."""
        try:
            # Try to access the default microphone
            # This will work even without pyaudio installed on most systems
            with sr.Microphone() as source:
                # Test if we can access it
                self.recognizer.adjust_for_ambient_noise(source, duration=0.1)
            return True
        except Exception as e:
            print(f"Microphone availability check: {e}")
            return False


def format_response_for_speech(text: str) -> str:
    """
    Format response text to be more suitable for speech.
    
    - Remove special characters
    - Simplify complex structures
    - Keep punctuation for natural pauses
    
    Args:
        text: Original response text
    
    Returns:
        Formatted text suitable for speech
    """
    # Remove markdown-style formatting
    text = text.replace("**", "").replace("##", "").replace("__", "")
    text = text.replace("- ", "").replace("* ", "")
    
    # Keep the content but make it simpler
    return text.strip()
