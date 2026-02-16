# AI Assistant Integration 🤖

## Overview

Your Kitchen Assistant now includes a **local AI assistant** powered by Ollama! The AI can greet users, answer questions, suggest tasks, and have natural conversations - all running locally on your machine.

## Features

### 1. **AI Greetings**
- Personalized greetings when you open your dashboard
- Context-aware messages based on your tasks and points
- Encouraging and motivating tone

### 2. **Interactive Chat**
- Chat interface directly in the dashboard
- Ask questions about tasks, points, and rewards
- Get help and motivation
- Natural conversation flow

### 3. **Task Suggestions**
- AI-powered task recommendations
- Prioritizes based on your schedule and points
- Helpful explanations for why to do each task

### 4. **Fallback Mode**
- Works even when Ollama is not running
- Provides helpful responses using keyword matching
- Seamless experience either way

## Setup

### Install Ollama

1. **Download Ollama** (if not already installed):
   ```bash
   # macOS
   curl -fsSL https://ollama.ai/install.sh | sh
   ```

2. **Pull the LLaMA model**:
   ```bash
   ollama pull llama3.2:latest
   ```

3. **Start Ollama** (runs in background):
   ```bash
   ollama serve
   ```

### Verify Installation

Check if Ollama is running:
```bash
curl http://localhost:11434/api/tags
```

You should see a JSON response with available models.

## Usage

### In the Dashboard

**Chat Interface:**
1. Look for the "🤖 Chat with AI" section in your dashboard
2. Type your message in the input box
3. Press Enter or click the send button
4. Wait for AI response (shows typing indicator)

**Example Questions:**
- "How am I doing today?"
- "What task should I do next?"
- "How many points do I have?"
- "Tell me about my progress"
- "Give me some motivation!"

### API Endpoints

**Generate Greeting:**
```bash
POST /api/ai/greeting
Body: { "user_id": 1 }
```

**Chat with AI:**
```bash
POST /api/ai/chat
Body: { "message": "How am I doing?", "user_id": 1 }
```

**Get Task Suggestion:**
```bash
POST /api/ai/suggest-task
Body: { "user_id": 1 }
```

**Check AI Status:**
```bash
GET /api/ai/status
```

## AI Status Indicator

In the dashboard, you'll see a status indicator:
- **🟢 Green dot**: AI is online (Ollama running)
- **🔴 Red dot**: AI offline (using fallback responses)

## How It Works

### Architecture

```
Dashboard → API Endpoint → AI Assistant Service → Ollama → LLM Response
                                    ↓
                            Fallback Responses (if Ollama offline)
```

### AI Context

The AI has access to:
- Your display name
- Total points
- Today's tasks (completed and pending)
- Task history
- Leaderboard position

This allows for personalized, context-aware responses!

### Response Time

- **With Ollama**: 2-5 seconds (depending on prompt complexity)
- **Fallback mode**: Instant (keyword-based responses)

## Customization

### Change AI Model

Edit [services/ai_assistant.py](services/ai_assistant.py:12):
```python
def __init__(self, model='llama3.2:latest'):
    self.model = model  # Change to 'llama3.1', 'mistral', etc.
```

Available models:
- `llama3.2:latest` - Fast, efficient (default)
- `llama3.1:latest` - More capable
- `mistral:latest` - Alternative model
- `codellama:latest` - Code-focused

Pull new model:
```bash
ollama pull <model-name>
```

### Adjust Response Length

Edit [services/ai_assistant.py](services/ai_assistant.py:154):
```python
'num_predict': max_tokens,  # Default: 150
```

Increase for longer responses, decrease for faster generation.

### Modify Greeting Style

Edit the greeting prompt in [services/ai_assistant.py](services/ai_assistant.py:61):
```python
prompt = f"{context}\n\nGenerate a warm, encouraging greeting (2-3 sentences max). Be friendly and motivating!"
```

### Custom Fallback Responses

Edit [services/ai_assistant.py](services/ai_assistant.py:173-191) to add more keyword patterns.

## Troubleshooting

### "AI Offline" Status

**Problem**: Red dot showing AI offline

**Solutions**:
1. Check if Ollama is running:
   ```bash
   ps aux | grep ollama
   ```

2. Start Ollama:
   ```bash
   ollama serve
   ```

3. Verify model is downloaded:
   ```bash
   ollama list
   ```

4. Pull model if missing:
   ```bash
   ollama pull llama3.2:latest
   ```

### Slow Responses

**Problem**: AI takes too long to respond

**Solutions**:
1. Use a smaller model (llama3.2 is fastest)
2. Reduce `num_predict` tokens in ai_assistant.py
3. Close other heavy applications
4. Ensure Ollama has sufficient RAM (4GB+ recommended)

### Ollama Connection Error

**Problem**: "Connection refused" error

**Solution**:
```bash
# Check if port 11434 is in use
lsof -i :11434

# Restart Ollama
pkill ollama
ollama serve
```

### AI Gives Generic Responses

**Problem**: AI doesn't seem to know about tasks/points

**Check**:
1. Verify user_id is being passed correctly
2. Check if tasks are loading in dashboard
3. Look at server logs for API errors

## Advanced Configuration

### Ollama Settings

Create `~/.ollama/config.json`:
```json
{
  "models": {
    "llama3.2": {
      "temperature": 0.7,
      "top_p": 0.9,
      "context_length": 2048
    }
  }
}
```

### Production Settings

For better performance in production:

1. **Increase context window**:
   ```python
   'num_ctx': 4096  # More context
   ```

2. **Use quantized models**:
   ```bash
   ollama pull llama3.2:7b-q4_0  # Smaller, faster
   ```

3. **Enable GPU acceleration** (if available):
   - Ollama automatically uses Metal on macOS
   - No additional configuration needed

## Privacy & Security

✅ **All processing happens locally**
- No data sent to external servers
- No internet connection required (after model download)
- Face data and conversations stay on your machine

✅ **Data access**
- AI only sees data you provide in requests
- No access to filesystem or external resources
- Sandboxed within application

## Examples

### Example Conversations

**User**: "How am I doing today?"
**AI**: "You're doing great! You've completed 3 out of 5 tasks today and earned 25 points. Keep up the excellent work!"

**User**: "What should I do next?"
**AI**: "I recommend starting with 'Practice Piano' - it's worth 15 points and it's been a while since your last practice session. Plus, music practice is always rewarding!"

**User**: "Tell me a joke!"
**AI**: "Why did the task go to therapy? Because it had too many issues to complete! 😄 Speaking of completing tasks, you have 2 more tasks waiting!"

**User**: "How many points until gold badge?"
**AI**: "You currently have 75 points. You need 125 more points to reach the Gold Star badge at 200 points. That's about 8-10 tasks if they're worth around 15 points each. You're halfway there!"

## Integration with Voice

The AI assistant works alongside the voice system:
- **Voice**: Quick commands, hands-free interaction
- **AI Chat**: Detailed questions, conversations, suggestions

Both can be used together for the best experience!

## Default Dashboard

The app now opens directly to the dashboard instead of the camera view:
- **Default route** (`/`): Shows Shishir's dashboard (admin)
- **Camera view**: Available at `/camera` route
- **Other users**: `/dashboard/<user_id>`

## Admin Features

Shishir is now set as admin (parent role):
- Can approve tasks
- Can create/edit tasks in admin panel
- Has access to all management features
- Dashboard shows additional admin options

---

**Enjoy your AI-powered Kitchen Assistant!** 🎉

For any issues or questions, check the [main README](README.md) or server logs.
