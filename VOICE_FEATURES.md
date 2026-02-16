# Voice Features Guide 🎤🔊

Kitchen Assistant now includes **voice welcome** and **voice command** capabilities!

## Features

### 1. 🎉 Voice Welcome
When you're recognized by the camera, the system automatically greets you with:
- **Time-based greeting**: "Good morning/afternoon/evening, [Name]!"
- **Points announcement**: Tells you your current points
- **Natural voice**: Uses macOS text-to-speech (Samantha voice)

**Example:**
```
"Good morning, Shishir! You have 45 points."
```

### 2. 🗣️ Voice Commands
Complete tasks, check progress, and navigate using your voice!

## Available Voice Commands

### Task Completion
Say these to complete tasks:
- **"Complete brush teeth"** - Completes brushing teeth task
- **"Complete piano practice"** - Completes piano task
- **"Complete homework"** - Completes homework task
- **"Done with dinner"** or **"Finished setting the table"**
- **"Finished cleaning my room"**

### Information Queries
- **"What's my score?"** or **"How many points do I have?"**
- **"What's my rank?"** or **"Where am I on the leaderboard?"**
- **"What tasks do I have left?"**

### Navigation
- **"Show my dashboard"** or **"Show my tasks"**
- **"Show leaderboard"** or **"Show rankings"**
- **"Go to admin panel"** (for parents)
- **"Go back to camera"** or **"Go home"**

### Help
- **"Help"** or **"What can I say?"** - Lists available commands

## How Voice Works

### Automatic Voice Welcome

**Recognition → Voice Welcome** happens automatically:

1. Stand in front of camera
2. Face is recognized
3. Voice greets you immediately
4. Dashboard loads (with voice confirmation in background)

**No setup needed!** Voice welcome works as soon as you start the app.

### Voice Commands (Optional)

Voice commands can be enabled through the API or frontend:

#### Via API:
```bash
# Enable voice listening
curl -X POST http://localhost:5001/api/voice/toggle-listening \
  -H "Content-Type: application/json" \
  -d '{"enable": true}'

# Send a voice command
curl -X POST http://localhost:5001/api/voice/command \
  -H "Content-Type: application/json" \
  -d '{"command": "complete brush teeth", "user_id": 1}'
```

#### Programmatically:
```python
from services.voice_service import voice_service

# Manual TTS
voice_service.speak("Hello, this is Kitchen Assistant!")

# Process voice command
action = voice_service.process_command("complete piano practice")
print(action)  # {'action': 'complete_task', 'task_keyword': 'piano'}
```

## Voice Service Architecture

### Text-to-Speech (TTS)
- **Engine**: pyttsx3 with macOS NSSpeechSynthesizer
- **Voice**: Samantha (female voice)
- **Speed**: 175 words per minute
- **Volume**: 90%
- **Async Queue**: Non-blocking speech using background thread

### Speech Recognition (STR)
- **Engine**: Google Speech Recognition (via SpeechRecognition library)
- **Input**: Mac microphone
- **Language**: English (en-US)
- **Ambient Noise**: Auto-adjusts for room noise
- **Timeout**: 5 seconds per command

## API Endpoints

### POST /api/voice/speak
Make the system speak text.

```json
{
  "text": "Great job completing your task!"
}
```

### POST /api/voice/command
Process a voice command.

```json
{
  "command": "complete brush teeth",
  "user_id": 1
}
```

**Response:**
```json
{
  "action": "complete_task",
  "task_completed": "Brush Teeth (Morning)",
  "points": 5
}
```

### POST /api/voice/toggle-listening
Enable/disable voice listening.

```json
{
  "enable": true
}
```

## Customizing Voice

### Change Voice Settings
Edit `services/voice_service.py`:

```python
# Different voice
for voice in voices:
    if 'alex' in voice.name.lower():  # Male voice
        self.tts_engine.setProperty('voice', voice.id)
        break

# Faster/slower speech
self.tts_engine.setProperty('rate', 200)  # Default 175

# Louder/quieter
self.tts_engine.setProperty('volume', 1.0)  # Default 0.9
```

### Add Custom Greetings

Edit the `welcome_user()` method:

```python
def welcome_user(self, user):
    greetings = [
        f"Hey {user['display_name']}, ready to rock some tasks?",
        f"Welcome back, superstar {user['display_name']}!",
        # Add your custom greetings here
    ]
    import random
    self.speak(random.choice(greetings))
```

### Add New Voice Commands

Edit `process_command()` method:

```python
def process_command(self, command_text):
    command = command_text.lower().strip()

    # Add your custom command
    if 'bedtime' in command:
        return {'action': 'complete_task', 'task_keyword': 'bedtime'}

    # ... rest of commands
```

## Voice Feedback Examples

### Task Completion
```
"Great job! You completed Brush Teeth and earned 5 points."
```

### Task Approval
```
"Task approved! 20 points awarded. You now have 125 total points."
```

### Rank Announcement
```
"Congratulations! You're in first place on the leaderboard!"
```

### Error Messages
```
"Sorry, I couldn't find a task matching homework."
"I didn't understand that command. Say 'help' for available commands."
```

## Troubleshooting

### Voice Not Working

**Issue**: No voice welcome when recognized

**Check:**
1. Is pyttsx3 installed? `pip list | grep pyttsx3`
2. macOS text-to-speech permissions granted?
3. Check console for errors: "TTS initialization failed"

**Solution:**
```bash
# Reinstall pyttsx3
pip install --upgrade pyttsx3 pyobjc

# Test voice manually
python -c "import pyttsx3; engine = pyttsx3.init(); engine.say('test'); engine.runAndWait()"
```

### Microphone Not Recognized

**Issue**: Voice commands not working

**Check:**
1. Microphone permissions granted to Terminal/Python
2. System Preferences → Security & Privacy → Microphone
3. Is SpeechRecognition installed?

**Solution:**
- Grant microphone access
- Test microphone: `python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"`

### Wrong Voice/Accent

**Issue**: Voice sounds robotic or wrong accent

**Solution:**
- macOS uses different voices by region
- Check System Preferences → Accessibility → Spoken Content
- Download additional voices: System Preferences → Accessibility → Spoken Content → System Voice → Customize

### Commands Not Recognized

**Issue**: Says "I didn't understand"

**Common causes:**
- Background noise (adjust in quiet room)
- Unclear pronunciation
- Internet connection (Google Speech Recognition requires internet)

**Tips:**
- Speak clearly and directly to the microphone
- Use exact command phrases listed above
- Reduce background noise

## Performance Notes

### Voice Welcome
- **Latency**: ~500ms from recognition to speech start
- **Non-blocking**: Dashboard loads while voice plays
- **Cooldown**: 3 seconds between recognitions (prevents spam)

### Voice Commands
- **Processing**: ~1-2 seconds from speech to action
- **Accuracy**: 90%+ in quiet environments
- **Internet**: Required for speech-to-text (Google API)

## Privacy & Security

### Data Storage
- ✅ **Voice data NOT stored** - processed in real-time only
- ✅ **No cloud recording** - speech sent to Google API for recognition only
- ✅ **Local TTS** - text-to-speech runs entirely on your Mac
- ✅ **No third-party tracking**

### Microphone Access
- Only active when voice listening is enabled
- Can be toggled on/off via API
- Permissions controlled by macOS

## Future Enhancements

Potential voice features to add:
- [ ] Offline speech recognition (faster, more private)
- [ ] Multi-language support
- [ ] Custom wake word ("Hey Kitchen Assistant")
- [ ] Voice-activated shortcuts
- [ ] Conversational AI integration
- [ ] Voice-based task creation
- [ ] Emotion detection in voice

## Examples

### Full Workflow

1. **Approach camera**
   - 🎥 Face recognized
   - 🔊 "Good afternoon, Siya! You have 30 points."

2. **Say command**
   - 🗣️ User: "Complete piano practice"
   - 🔊 "Great job! You completed Piano Practice and earned 20 points."

3. **Check progress**
   - 🗣️ User: "What's my score?"
   - 🔊 "You have 50 points."

4. **Check ranking**
   - 🗣️ User: "What's my rank?"
   - 🔊 "You're in second place! Keep going!"

### Parent Approval Flow

1. **Child completes task**
   - 🗣️ "Complete homework"
   - 🔊 "Task marked as complete. Waiting for parent approval."

2. **Parent approves**
   - 👨 Admin panel → Approve homework
   - 🔊 "Task approved! 15 points awarded. You now have 65 total points."

---

**Enjoy hands-free task management with voice!** 🎤✨

For questions or feature requests, check the main README.md
