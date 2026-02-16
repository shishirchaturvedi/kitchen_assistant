# Voice Interaction Troubleshooting 🎤

## Quick Fixes

### 1. **Check Browser Support**

Voice recognition works in:
- ✅ Chrome (recommended)
- ✅ Edge
- ✅ Safari (macOS/iOS)
- ❌ Firefox (not supported)

**Fix**: Use Chrome or Safari

### 2. **Grant Microphone Permission**

When you click the microphone button, your browser will ask for permission.

**Steps:**
1. Click the 🎤 button in the header
2. Browser shows permission popup
3. Click **"Allow"**
4. Try speaking again

**If you already denied:**

**Chrome:**
1. Click the 🔒 lock icon in address bar
2. Find "Microphone"
3. Change to "Allow"
4. Refresh the page

**Safari:**
1. Safari menu → Settings → Websites
2. Click "Microphone"
3. Find localhost:5001
4. Change to "Allow"
5. Refresh the page

### 3. **Check Microphone is Working**

**Test your microphone:**
1. Open System Settings
2. Go to Sound → Input
3. Speak and watch the input level bar
4. Should show green bars when you speak

**If no bars:**
- Check microphone is plugged in
- Select correct microphone device
- Adjust input volume

### 4. **Test Voice in Browser**

Simple test:
1. Open a new tab
2. Go to: `chrome://settings/content/microphone` (Chrome)
3. Check microphone is detected
4. Test it in another app (like Zoom)

## How to Use Voice Commands

### 1. Click the Microphone Button
- In the header (top right)
- Button turns pink/red when listening
- See "🎤 Listening... speak now" message

### 2. Speak Clearly
- Wait for "Listening" message
- Speak your command
- Wait for response

### 3. Supported Commands

**Task Completion:**
- "I finished my homework"
- "I completed piano practice"
- "I'm done with swimming"
- "I brushed my teeth"
- "I cleaned my room"

**Information:**
- "What's my score?"
- "What's my rank?"
- "Show my tasks"

**Navigation:**
- "Go to dashboard"
- "Show leaderboard"
- "Go back"

## Common Issues

### "Voice recognition not supported"

**Problem**: Browser doesn't support speech recognition

**Solution**:
- Use Chrome, Edge, or Safari
- Update your browser to latest version

### "Microphone permission denied"

**Problem**: Browser blocked microphone access

**Solution**:
1. Click 🔒 lock icon in address bar
2. Allow microphone access
3. Refresh page
4. Try again

### "No speech detected"

**Problem**: Microphone isn't picking up your voice

**Solutions**:
- Speak louder and clearer
- Check microphone is not muted
- Move closer to microphone
- Reduce background noise

### "Could not understand"

**Problem**: Speech recognition couldn't parse what you said

**Solutions**:
- Speak more clearly
- Use simple phrases
- Say complete sentences
- Try again

### Button stays pink/red

**Problem**: Voice recognition got stuck

**Solutions**:
1. Refresh the page
2. Click button again to stop
3. Check browser console for errors

### Voice cuts off mid-command

**Problem**: Browser timeout or poor connection

**Solutions**:
- Speak faster (recognition has 5-second limit)
- Check internet connection
- Restart browser

## Testing Steps

### Full Test:

1. **Open Dashboard**
   ```
   http://localhost:5001
   ```

2. **Click Microphone Button**
   - Should turn pink/red
   - Should show "Listening..." message

3. **Grant Permission** (first time)
   - Click "Allow" on browser popup

4. **Speak a Command**
   - Try: "I finished my homework"
   - Wait 2 seconds

5. **Check Result**
   - Should see task marked complete
   - Should see celebration animation
   - Should hear voice confirmation (if enabled)

## Browser Console

Check for errors:

1. Press `F12` (or `Cmd+Option+I` on Mac)
2. Go to "Console" tab
3. Click microphone button
4. Look for messages:
   - ✅ "🎤 Voice recognition started"
   - ✅ "🎤 Heard: [your command]"
   - ❌ Red errors? See error message

Common errors:
- `not-allowed` = Need to grant permission
- `no-speech` = Microphone not picking up audio
- `audio-capture` = No microphone found

## Advanced Troubleshooting

### Check Microphone in System

**macOS:**
1. System Settings → Sound → Input
2. Select your microphone
3. Speak and watch input level
4. Adjust input volume if needed

**Windows:**
1. Settings → System → Sound
2. Input section
3. Test your microphone
4. Adjust volume

### Check Browser Settings

**Chrome:**
```
chrome://settings/content/microphone
```

**Safari:**
- Safari → Settings → Websites → Microphone

**Edge:**
```
edge://settings/content/microphone
```

### Clear Browser Cache

Sometimes old cached code causes issues:

1. Press `Cmd+Shift+R` (Mac) or `Ctrl+Shift+R` (Windows)
2. This hard-refreshes the page
3. Try voice again

### Check Python Server Logs

Look at the terminal where you ran `python app.py`:

- Should see: `🔊 Voice service ready`
- If not, restart the server

## What's New in Voice

After recent improvements:
- ✅ Better error messages
- ✅ Visual "Listening" indicator
- ✅ Shorter, natural responses
- ✅ 60-second cooldown on greetings
- ✅ No more repetition

## Still Not Working?

### Quick Reset:

1. **Stop the server**: `Ctrl+C` in terminal
2. **Restart**: `python app.py`
3. **Refresh browser**: `Cmd+Shift+R`
4. **Clear permissions**: Revoke and re-grant microphone access
5. **Try again**

### Check Installation:

```bash
# Check speech recognition
python -c "import speech_recognition; print('OK')"

# Check text-to-speech
python -c "import pyttsx3; pyttsx3.init(); print('OK')"
```

If errors, reinstall:
```bash
pip install --upgrade SpeechRecognition pyttsx3 pyobjc
```

## Alternative: Use Tasks Directly

If voice still doesn't work, you can:
1. Click "View All Tasks" button
2. Click on any task to complete it
3. No voice needed!

---

**Need more help?** Check the browser console (F12) for detailed error messages.
