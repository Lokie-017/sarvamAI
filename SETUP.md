# Complete Setup & Usage Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set API Key

**Windows (PowerShell - Permanent):**
```powershell
[Environment]::SetEnvironmentVariable("SARVAM_API_KEY", "sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW", "User")
# Restart PowerShell or terminal
```

**Windows (Command Prompt - Session):**
```cmd
set SARVAM_API_KEY=sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW
```

**macOS/Linux (Session):**
```bash
export SARVAM_API_KEY="your-api-key-here"
```

**macOS/Linux (Permanent):**
```bash
echo 'export SARVAM_API_KEY="your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

### 3. Run the Application
```bash
python main.py
```

Or run the Streamlit web version:
```bash
streamlit run streamlit_app.py
```

## New Features - v4.0

### 🌐 **Multilingual Translator**
Dedicated translation mode with automatic language detection:

**In Streamlit App:**
1. Click the **"📝 Translator"** mode selector in the sidebar
2. Enter text to translate
3. Select target language
4. Click "🔍 Translate"
5. View detected source language and translated text
6. Browse translation history

**Supported Languages:** English, Telugu (తెలుగు), Hindi (हिंदी)

**Translation Features:**
- ✅ Auto-detects source language
- ✅ Preserves meaning and tone
- ✅ Natural native expressions
- ✅ Translation history tracking
- ✅ Timestamped translations

### 🎤 **Voice Features**
- Speech-to-text input (multilingual)
- Text-to-speech output
- Voice-optimized responses (2-3 sentences)
- Repeat audio button for responses

### 💬 **Chat Assistant**
- Multilingual college information assistant
- Dark/Light theme toggle
- Chat history with timestamps
- Export chat as text file

## Example Translations

### English → Hindi
**Input:** "What are the college timings?"
**Output:** "कॉलेज के समय क्या हैं?"

### Hindi → English
**Input:** "परीक्षा की तारीखें क्या हैं?"
**Output:** "What are the exam dates?"

### English → Telugu
**Input:** "Tell me about the library"
**Output:** "లైబ్రరీ గురించి చెప్పండి"


## Example Queries

### English
- "What is the college timing?"
- "Can you tell me about the library hours?"
- "What are the exam dates for mid-term?"
- "What is the average package for placements?"
- "Who is the HOD of Computer Science?"

### Telugu (తెలుగు)# Set once in PowerShell
[Environment]::SetEnvironmentVariable("SARVAM_API_KEY", "sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW", "User")

# Or temporary for session
$env:SARVAM_API_KEY = "sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW"# Set once in PowerShell
[Environment]::SetEnvironmentVariable("SARVAM_API_KEY", "sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW", "User")

# Or temporary for session
$env:SARVAM_API_KEY = "sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW"[Environment]::SetEnvironmentVariable("SARVAM_API_KEY", "sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW", "User")
# Restart PowerShell[Environment]::SetEnvironmentVariable("SARVAM_API_KEY", "sk_xi3lfhvm_7cg7KB2tEFPs7AwQCiBKhuxW", "User")
# Restart PowerShell
- "కాలేజ్ సమయ సూచిక ఎంత?"
- "సరుకర హాలు ఎన్ని గంటలు తెరిఉంటాయి?"
- "ఎంపిక తీసుకునే తేదీలు ఏవి?"

### Hindi (हिंदी)
- "कॉलेज का समय क्या है?"
- "लाइब्रेरी के घंटे क्या हैं?"
- "परीक्षा की तारीखें क्या हैं?"

## Code Quality & Architecture

### Modular Design
- **main.py**: Entry point, CLI loop, knowledge base loading
- **sarvam_api.py**: API abstraction layer with error handling
- **knowledge_base.json**: Structured data store

### Best Practices Implemented
✓ Environment variable for sensitive data (API key)
✓ Comprehensive error handling (timeouts, network errors, auth errors)
✓ Docstrings for all functions
✓ Type hints for function parameters
✓ JSON for structured data
✓ Context manager patterns
✓ Clean separation of concerns
✓ Multilingual support-ready prompts

### Error Handling
- Connection timeout handling
- Network error detection
- API authentication failures
- HTTP error code handling (401, 429, etc.)
- Graceful fallback messages

## API Response Processing

The `sarvam_api.py` handles:
- Request formatting with optimal parameters
- Response parsing (handles multiple response formats)
- Token limits for concise answers
- Temperature tuning for balanced responses
- Automatic retry on transient failures

## Testing Your Setup

### Verify Environment Variable
```bash
# Windows PowerShell
$env:SARVAM_API_KEY

# Windows Command Prompt
echo %SARVAM_API_KEY%

# macOS/Linux
echo $SARVAM_API_KEY
```

### Test Import
```bash
python -c "import sarvam_api; print('Sarvam API module loaded successfully')"
```

### Test Knowledge Base Load
```bash
python -c "import json; kb = json.load(open('knowledge_base.json')); print(f'Loaded {len(kb)} top-level keys')"
```

## Customization

### Adding More College Data
Edit `knowledge_base.json` and add your data structure. The `convert_kb_to_context()` function will automatically include it.

### Changing LLM Model
In `sarvam_api.py`, modify `DEFAULT_MODEL`:
```python
DEFAULT_MODEL = "Meta-Llama-3-8B-Instruct"  # Change this
```

### Adjusting Response Length
In `sarvam_api.py`, modify `MAX_TOKENS`:
```python
MAX_TOKENS = 500  # Increase/decrease as needed
```

### Changing Response Creativity
In `sarvam_api.py`, modify `TEMPERATURE`:
```python
TEMPERATURE = 0.7  # Range: 0.0 (deterministic) - 1.0 (creative)
```

## Troubleshooting

### "SARVAM_API_KEY environment variable is not set"
- Ensure you've set the environment variable correctly
- Restart your terminal/IDE after setting
- Check with `echo $SARVAM_API_KEY`

### "Failed to connect to Sarvam API"
- Check your internet connection
- Verify the API endpoint is correct
- Check if API service is operational

### "Authentication failed"
- Verify your API key is correct
- Ensure no extra spaces in the key
- Check if the key has expired

### "Rate limit exceeded"
- Wait before making another request
- Reduce query frequency
- Contact Sarvam support for higher limits

## Performance Notes

- First query may take 2-5 seconds (API response time)
- Subsequent queries typically take 1-3 seconds
- Network latency affects response time
- Larger context may slightly increase response time

## Security Considerations

✓ API key stored in environment variables, not in code
✓ No sensitive data logged
✓ HTTPS for API communication
✓ Input validation and sanitization
✓ Error messages don't expose system details

## Support & Resources

- **Sarvam AI**: https://sarvam.ai
- **API Documentation**: [Check Sarvam's official docs]
- **Python Requests Docs**: https://requests.readthedocs.io/
