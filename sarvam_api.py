"""
Sarvam API wrapper (requests-based) for text generation.
"""

import os
from typing import Optional
import requests


# ==============================
# Configuration
# ==============================

SARVAM_API_ENDPOINT = "https://api.sarvam.ai/v1/chat/completions"
DEFAULT_MODEL = "sarvam-m"
MAX_TOKENS = 500
MAX_TOKENS_VOICE = 200  # Shorter for voice responses
TEMPERATURE = 0.7


def get_llm_response(user_query: str, context: str, voice_mode: bool = False) -> Optional[str]:

    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        raise ValueError("SARVAM_API_KEY environment variable is not set.")

    if voice_mode:
        # Voice-optimized prompt: shorter, conversational, audio-friendly
        system_prompt = (
            "You are a friendly, helpful college assistant answering student questions.\n"
            "IMPORTANT FOR VOICE: Keep your answer to 2-3 sentences MAX - suitable for speaking aloud.\n"
            "Use simple, everyday language - no complex words.\n"
            "Be conversational and warm, like talking to a helpful staff member.\n"
            "Answer in the same language the student used (English, Telugu, or Hindi).\n"
            "Only use information from the college knowledge base.\n"
            "If you don't know, say: 'I don't have that information yet. Please contact the college office.'\n\n"
            f"COLLEGE KNOWLEDGE BASE:\n{context}"
        )
    else:
        # Standard prompt for text responses
        system_prompt = (
            "You are a helpful multilingual college assistant.\n"
            "Answer student questions using ONLY the provided knowledge base.\n"
            "Support English, Telugu and Hindi.\n"
            "Keep answers concise (2-3 sentences).\n"
            "If the answer is not in the knowledge base, reply:\n"
            "I don't have that information yet. Please contact the college office.\n\n"
            f"COLLEGE KNOWLEDGE BASE:\n{context}"
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    max_tokens = MAX_TOKENS_VOICE if voice_mode else MAX_TOKENS

    payload = {
        "model": DEFAULT_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_query
            }
        ],
        "max_tokens": max_tokens,
        "temperature": TEMPERATURE,
    }

    try:
        response = requests.post(
            SARVAM_API_ENDPOINT,
            json=payload,
            headers=headers,
            timeout=30,
        )

        response.raise_for_status()
        data = response.json()

        if "choices" in data and len(data["choices"]) > 0:
            return data["choices"][0]["message"]["content"].strip()

        print("Unexpected response format:", data)
        return None

    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e.response.status_code}")
        print("Full error response:", e.response.text)
        return None

    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def get_voice_response(user_query: str, context: str) -> Optional[str]:
    """
    Get a voice-optimized response (shorter, conversational, audio-friendly).
    
    Args:
        user_query: The student's question
        context: The college knowledge base context
    
    Returns:
        A short, conversational response suitable for text-to-speech
    """
    return get_llm_response(user_query, context, voice_mode=True)


def get_multilingual_response(user_query: str, context: str) -> dict:
    """
    Get response in all three languages - English, Telugu, and Hindi.
    
    Args:
        user_query: The student's question
        context: The college knowledge base context
    
    Returns:
        Dictionary with keys: 'english', 'telugu', 'hindi'
    """
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        raise ValueError("SARVAM_API_KEY environment variable is not set.")
    
    multilingual_prompt = (
        "You are a helpful multilingual college assistant.\n"
        "Answer the following question in EXACTLY THREE separate languages:\n"
        "1. ENGLISH\n"
        "2. TELUGU (తెలుగు)\n"
        "3. HINDI (हिंदी)\n\n"
        "Format your response EXACTLY like this:\n"
        "ENGLISH:\n[Answer in English - 2-3 sentences]\n\n"
        "TELUGU:\n[Answer in Telugu - 2-3 sentences]\n\n"
        "HINDI:\n[Answer in Hindi - 2-3 sentences]\n\n"
        "Use ONLY the provided knowledge base. If information is not available, say:\n"
        "'I don't have that information yet. Please contact the college office.'\n\n"
        f"KNOWLEDGE BASE:\n{context}\n\n"
        f"QUESTION: {user_query}"
    )
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "model": DEFAULT_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful multilingual assistant. Provide responses in all three languages: English, Telugu, and Hindi."
            },
            {
                "role": "user",
                "content": multilingual_prompt
            }
        ],
        "max_tokens": 800,
        "temperature": 0.7,
    }
    
    try:
        response = requests.post(
            SARVAM_API_ENDPOINT,
            json=payload,
            headers=headers,
            timeout=30,
        )
        
        response.raise_for_status()
        data = response.json()
        
        if "choices" in data and len(data["choices"]) > 0:
            full_response = data["choices"][0]["message"]["content"].strip()
            
            # Parse the response
            responses = {
                "english": "",
                "telugu": "",
                "hindi": ""
            }
            
            # Extract English response
            if "ENGLISH:" in full_response:
                english_start = full_response.find("ENGLISH:") + len("ENGLISH:")
                english_end = full_response.find("TELUGU:") if "TELUGU:" in full_response else len(full_response)
                responses["english"] = full_response[english_start:english_end].strip()
            
            # Extract Telugu response
            if "TELUGU:" in full_response:
                telugu_start = full_response.find("TELUGU:") + len("TELUGU:")
                telugu_end = full_response.find("HINDI:") if "HINDI:" in full_response else len(full_response)
                responses["telugu"] = full_response[telugu_start:telugu_end].strip()
            
            # Extract Hindi response
            if "HINDI:" in full_response:
                hindi_start = full_response.find("HINDI:") + len("HINDI:")
                responses["hindi"] = full_response[hindi_start:].strip()
            
            return responses
        
        return None
    
    except Exception as e:
        print(f"Error getting multilingual response: {e}")
        return None


if __name__ == "__main__":
    print("Sarvam API module ready.")
