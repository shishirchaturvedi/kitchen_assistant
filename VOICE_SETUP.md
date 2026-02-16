# Voice Features - Quick Setup & Test 🎤

## ✅ What's Been Added

Your Kitchen Assistant now has **voice interaction**!

### Features Implemented:

1. **🎉 Auto Voice Welcome**
   - When camera recognizes you, it greets you by name
   - Announces your current points
   - Time-based greetings (morning/afternoon/evening)

2. **🗣️ Voice Commands** (API ready)
   - Complete tasks by voice: "Complete brush teeth"
   - Check stats: "What's my score?"
   - Navigate: "Show leaderboard"
   - And more! (See VOICE_FEATURES.md for full list)

3. **🔊 Voice Feedback**
   - Task completion confirmations
   - Points announcements
   - Rank updates

## 🚀 Quick Test

### Step 1: Install Dependencies (Already Done!)
```bash
pip install pyttsx3 SpeechRecognition pyobjc
```
✅ These are now installed!

### Step 2: Start the App
```bash
python app.py
```

You should see:
```
🚀 Starting Kitchen Assistant...
📷 Starting recognition service...
✅ Text-to-speech initialized
🔊 Voice service ready
✅ Camera opened successfully
```

### Step 3: Test Voice Welcome

1. **Open browser**: http://localhost:5001
2. **Stand in front of camera**
3. **Listen for greeting**: 🔊 "Good [morning/afternoon/evening], [Your Name]! You have [X] points."

That's it! Voice welcome works automatically!

## 🧪 Test Voice Commands (API)

### Test via Terminal

**Make the system speak:**
```bash
curl -X POST http://localhost:5001/api/voice/speak \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello! This is Kitchen Assistant testing voice."}'
```

**Complete a task by voice:**
```bash
curl -X POST http://localhost:5001/api/voice/command \
  -H "Content-Type: application/json" \
  -d '{"command": "complete brush teeth", "user_id": 1}'
```

You should hear: 🔊 "Great job! You completed Brush Teeth and earned 5 points."

**Check your points:**
```bash
curl -X POST http://localhost:5001/api/voice/command \
  -H "Content-Type: application/json" \
  -d '{"command": "what is my score", "user_id": 1}'
```

You should hear: 🔊 "You have [X] points."

## 📱 Available Voice Commands

### Task Completion
- "Complete brush teeth"
- "Complete piano practice"
- "Complete homework"
- "Done with dinner"
- "Finished cleaning my room"

### Information
- "What's my score?" / "How many points?"
- "What's my rank?"
- "What tasks do I have left?"

### Navigation
- "Show my dashboard"
- "Show leaderboard"
- "Go to admin panel"
- "Go back to camera"

### Help
- "Help" / "What can I say?"

## 🎛️ Voice Settings

Voice uses macOS built-in text-to-speech with these settings:

- **Voice**: Samantha (female, natural)
- **Speed**: 175 words/min (conversational)
- **Volume**: 90%
- **Language**: English (US)

To change voice or settings, edit `services/voice_service.py` (line 30-50)

## 🔧 Architecture

### Files Added:
- `services/voice_service.py` - Voice TTS and command processing
- `VOICE_FEATURES.md` - Complete voice documentation
- API endpoints in `app.py`:
  - `/api/voice/speak` - Make system speak
  - `/api/voice/command` - Process voice commands
  - `/api/voice/toggle-listening` - Enable/disable microphone

### Integration Points:
- `recognition_service.py` - Triggers voice welcome on face detection
- `app.py` - Voice API endpoints and startup
- `requirements.txt` - Voice dependencies added

## 🎤 Microphone Support (Optional)

For **live voice commands** (not just API), you'll need microphone permissions:

1. System Preferences → Security & Privacy → Microphone
2. Grant access to Terminal (or your Python app)
3. Enable listening via API:

```bash
curl -X POST http://localhost:5001/api/voice/toggle-listening \
  -H "Content-Type: application/json" \
  -d '{"enable": true}'
```

**Note**: Live microphone listening requires internet (uses Google Speech Recognition)

## 📝 Example Workflow

### Automatic Voice Welcome:
```
👤 User approaches camera
🎥 Camera recognizes "Shishir"
🔊 "Good morning, Shishir! You have 45 points."
🖥️  Dashboard loads
```

### Voice Command via API:
```
💻 API Call: POST /api/voice/command
   {"command": "complete piano practice", "user_id": 1}

🔊 "Great job! You completed Piano Practice and earned 20 points."
✅ Task marked complete in database
📊 Points updated: 45 → 65
```

### Voice Info Query:
```
💻 API Call: POST /api/voice/command
   {"command": "what's my rank", "user_id": 1}

🔊 "You're in second place! Keep going!"
```

## 🐛 Troubleshooting

### No Voice on Recognition
**Check:**
```bash
# Test TTS directly
python -c "import pyttsx3; e=pyttsx3.init(); e.say('test'); e.runAndWait()"
```

If this fails, reinstall:
```bash
pip install --upgrade --force-reinstall pyttsx3 pyobjc
```

### "Voice service failed" Error
- macOS speech permissions issue
- Try: System Preferences → Security & Privacy → Accessibility
- Grant Terminal permission

### Voice Too Fast/Slow
Edit `services/voice_service.py`, line 46:
```python
self.tts_engine.setProperty('rate', 150)  # Slower (default 175)
```

### Wrong Voice/Accent
Check available voices:
```python
import pyttsx3
engine = pyttsx3.init()
for voice in engine.getProperty('voices'):
    print(voice.name, voice.id)
```

## 🎯 Next Steps

Now that voice is working:

1. **Test voice welcome** - Start app, get recognized, hear greeting
2. **Test voice commands** - Use API to complete tasks
3. **Read full docs** - Check VOICE_FEATURES.md for all commands
4. **Customize greetings** - Edit voice_service.py to personalize
5. **(Optional) Add frontend** - Create voice button in dashboard UI

## 📚 Documentation

- **Full Voice Guide**: [VOICE_FEATURES.md](VOICE_FEATURES.md)
- **API Reference**: [README.md](README.md)
- **Quick Start**: [QUICKSTART.md](QUICKSTART.md)

---

**Voice features are ready! Start the app and hear the difference!** 🎤✨
