# Claude API Integration 🚀

## Overview

Your Kitchen Assistant now supports **Claude API** (Anthropic) for superior AI conversations! Claude provides much better responses than local Ollama models.

## Features with Claude API

### **Better Conversations**
- More natural, human-like responses
- Better context understanding
- Smarter task suggestions
- More engaging greetings

### **Automatic Fallback**
- Uses Claude API if available
- Falls back to Ollama if Claude unavailable
- Falls back to keyword matching if both unavailable

## Setup Instructions

### Step 1: Install Dependencies

```bash
pip install anthropic
```

Or install all requirements:
```bash
pip install -r requirements.txt
```

### Step 2: Get Claude API Key

1. Go to [https://console.anthropic.com](https://console.anthropic.com)
2. Sign in or create an account
3. Navigate to **API Keys** section
4. Click **"Create Key"**
5. Copy your API key (starts with `sk-ant-...`)

### Step 3: Set Environment Variable

**Option A: Temporary (current terminal session)**

```bash
export ANTHROPIC_API_KEY="sk-ant-api03-your-key-here"
```

Then start the app:
```bash
python app.py
```

**Option B: Permanent (recommended)**

Add to your shell profile (`~/.zshrc` or `~/.bash_profile`):

```bash
echo 'export ANTHROPIC_API_KEY="sk-ant-api03-your-key-here"' >> ~/.zshrc
source ~/.zshrc
```

**Option C: .env File**

Create `.env` file in project root:
```bash
ANTHROPIC_API_KEY=sk-ant-api03-your-key-here
```

Install python-dotenv:
```bash
pip install python-dotenv
```

Update `app.py` to load `.env`:
```python
from dotenv import load_dotenv
load_dotenv()
```

### Step 4: Verify Setup

Start the app:
```bash
python app.py
```

Look for this message:
```
✅ Claude API initialized (using Claude Sonnet 4)
🤖 AI Mode: Claude API (Pro)
```

## Usage

Once set up, Claude API works automatically:

- **AI Greetings**: More natural welcomes
- **Chat**: Better conversations in AI drawer
- **Task Suggestions**: Smarter recommendations

No code changes needed - it just works better!

## Models

### Current Model
- **Claude Sonnet 4** (`claude-sonnet-4-20250514`)
- Latest and most capable
- Fast and accurate
- Great balance of speed and quality

### Alternative Models

Edit `services/ai_assistant.py` to change model:

```python
self.claude_model = 'claude-sonnet-4-20250514'  # Current
# Or use:
# self.claude_model = 'claude-opus-4-20250514'   # Most capable (slower, expensive)
# self.claude_model = 'claude-haiku-4-20250514'  # Fastest (cheaper)
```

**Available Models:**
- **Sonnet 4**: Best balance (recommended)
- **Opus 4**: Highest quality, more expensive
- **Haiku 4**: Fastest, cheapest

## Cost Estimates

### Claude Sonnet 4 Pricing:
- **Input**: $3 per million tokens
- **Output**: $15 per million tokens

### Typical Usage:
- **Greeting**: ~100 tokens = $0.0015
- **Chat message**: ~200 tokens = $0.003
- **Task suggestion**: ~150 tokens = $0.002

**Monthly estimate** (moderate use):
- ~500 interactions = $1.50
- Very affordable for family use!

## Fallback Behavior

### Priority Order:
1. **Claude API** (if API key set)
2. **Ollama** (if running locally)
3. **Keyword matching** (simple responses)

### When Claude Unavailable:
- API key not set → Uses Ollama
- API rate limit → Uses Ollama
- Network error → Uses Ollama
- Ollama also down → Uses keywords

## Testing

### Test Claude Connection:

```python
from services.ai_assistant import ai_assistant

# Check status
print(f"Using Claude: {ai_assistant.use_claude}")
print(f"Model: {ai_assistant.model}")

# Test greeting
user = {'display_name': 'Test', 'total_points': 50}
greeting = ai_assistant.generate_greeting(user)
print(greeting)
```

Should output:
```
Using Claude: True
Model: claude-sonnet-4-20250514
Hi Test! You're doing great with 50 points already! Keep up the excellent work and you'll reach your next reward milestone in no time.
```

### Test in Dashboard:

1. Start app: `python app.py`
2. Open: `http://localhost:5001`
3. Click 🤖 AI button
4. Type: "How am I doing?"
5. Get intelligent response!

## Troubleshooting

### "Claude API initialization failed"

**Problem**: API key not found or invalid

**Solutions**:
1. Check environment variable is set:
   ```bash
   echo $ANTHROPIC_API_KEY
   ```
   Should show your key

2. Verify key is valid:
   - Go to console.anthropic.com
   - Check API key status
   - Regenerate if needed

3. Restart terminal and app after setting key

### "AI Mode: Ollama (Local)" when you have API key

**Problem**: anthropic package not installed

**Solution**:
```bash
pip install anthropic
```

### "Rate limit exceeded"

**Problem**: Too many requests to Claude API

**Solutions**:
- Wait a few minutes
- Upgrade to higher tier plan
- App will automatically fall back to Ollama

### Responses still seem basic

**Problem**: Still using Ollama or fallback

**Check**:
1. Server logs show "Claude API (Pro)"?
2. API key set correctly?
3. anthropic package installed?

## Comparison: Claude vs Ollama

| Feature | Claude API | Ollama |
|---------|-----------|--------|
| Response Quality | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| Speed | ⚡ Fast | ⚡ Very Fast |
| Context Understanding | Excellent | Good |
| Natural Language | Human-like | Robotic |
| Cost | ~$1-2/month | Free |
| Setup | API Key | Local Install |
| Internet Required | Yes | No |
| Privacy | Cloud | Local |

## Security & Privacy

### API Key Security:
- ✅ Store in environment variable (not in code)
- ✅ Never commit to git
- ✅ Add `.env` to `.gitignore`
- ✅ Regenerate if exposed

### Data Privacy:
- Messages sent to Anthropic servers
- Processed according to [Anthropic Privacy Policy](https://www.anthropic.com/privacy)
- No training on your data (Claude API Pro)
- Use Ollama if you need 100% local processing

## Advanced Configuration

### Adjust Temperature

Make responses more creative or focused:

```python
# In _call_claude method:
temperature=0.7  # Default (balanced)
# temperature=0.5  # More focused
# temperature=0.9  # More creative
```

### Adjust Max Tokens

Control response length:

```python
# Greetings
max_tokens=100  # Current
# max_tokens=150  # Longer

# Chat
max_tokens=150  # Current
# max_tokens=250  # More detailed
```

### Custom System Prompts

Modify personality in `services/ai_assistant.py`:

```python
context = """You are a friendly, encouraging AI assistant for a family task management system.

[Add custom instructions here]
- Be more playful
- Use emojis
- Reference family member names
- etc.
"""
```

## Disabling Claude (Use Ollama Only)

If you want to use only Ollama:

```bash
# Remove API key
unset ANTHROPIC_API_KEY

# Or rename it
export ANTHROPIC_API_KEY_DISABLED="sk-ant-..."
```

App will automatically fall back to Ollama.

## Benefits Summary

### With Claude API:
- ✨ Much better conversation quality
- 🧠 Understands context better
- 💬 More natural responses
- 🎯 Smarter suggestions
- ⚡ Still fast
- 💰 Very affordable

### Without (Ollama only):
- 🆓 Completely free
- 🔒 100% local/private
- ⚡ Very fast
- 📦 No API setup needed
- 🌐 Works offline

**Both work great - Claude is just better!**

---

**Enjoy your AI-powered Kitchen Assistant with Claude!** 🚀✨

For Claude API documentation: [https://docs.anthropic.com](https://docs.anthropic.com)
