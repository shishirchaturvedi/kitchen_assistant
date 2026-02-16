# Camera Registration - Web UI Guide 📷

## ✅ What's New

You can now register new family members directly through the web interface using your camera!

## How to Use

### Step 1: Open Admin Panel
1. Start the Kitchen Assistant: `python app.py`
2. Go to: **http://localhost:5001/admin**
3. Click on the **"Manage Users"** tab

### Step 2: Click "Register New User"
Click the **"+ Register New User"** button in the top right.

### Step 3: Enter Name
A modal will appear asking for:
- **Name** (required) - Used for face recognition (e.g., "Emma")
- **Display Name** (optional) - Friendly name for display (e.g., "Emma Smith")

Click **"Start Face Capture"**

### Step 4: Grant Camera Permission
Your browser will ask for camera permission. Click **"Allow"**

### Step 5: Position Your Face
- A live camera preview will appear
- Position your face inside the circular guide
- The system will automatically start capturing when it detects your face
- Hold still for 3 seconds while it collects face samples

### Step 6: Completion
- Progress bar shows capture progress
- After 3 seconds, registration completes automatically
- You'll see: **"✅ Registration Complete!"**
- The new user is immediately ready for recognition!

## Features

### Real-Time Feedback
- **Face Detected**: Green circle pulses, progress bar fills
- **No Face**: Message prompts you to show your face
- **Progress**: Shows samples collected and time remaining

### Automatic Processing
- Captures multiple face samples over 3 seconds
- Averages all samples for better accuracy
- Normalizes embeddings for optimal recognition
- Saves to both face database AND user database
- Recognition service automatically reloads face database

### Error Handling
- Duplicate name detection
- Camera access errors
- Face detection failures
- Cancellation support

## Technical Details

### What Happens Behind the Scenes

**Frontend:**
1. JavaScript requests camera access via `navigator.mediaDevices.getUserMedia()`
2. Captures frames from video stream every 200ms
3. Converts frames to base64 JPEG
4. Sends to server via `/api/register/capture-frame`
5. Updates UI with real-time feedback

**Backend:**
1. Receives base64 image
2. Decodes to OpenCV frame
3. Runs InsightFace face detection
4. Collects face embeddings
5. After 3 seconds:
   - Averages all collected embeddings
   - Normalizes the averaged embedding
   - Saves to `data/faces.pkl`
   - Creates user record in SQL database
   - Reloads face database in recognition service

### API Endpoints

#### POST /api/register/start
Start registration process
```json
{
  "name": "Emma",
  "display_name": "Emma Smith",
  "role": "child"
}
```

#### POST /api/register/capture-frame
Process a single frame
```json
{
  "image": "data:image/jpeg;base64,..."
}
```

**Response:**
```json
{
  "success": true,
  "face_detected": true,
  "progress": 65.5,
  "samples_collected": 13,
  "message": "Capturing... 1.9s / 3s",
  "complete": false
}
```

#### POST /api/register/complete
Manually complete registration

#### POST /api/register/cancel
Cancel ongoing registration

#### GET /api/register/status
Get current registration status

### Files Added

**Backend:**
- `services/registration_service.py` - Registration logic (170 lines)
- API endpoints in `app.py`

**Frontend:**
- Registration modal in `templates/admin.html`
- Camera capture UI with live preview
- Progress indicators and feedback
- Modal CSS styles in `static/css/styles.css`
- Registration JavaScript in `static/js/admin.js`

## Browser Compatibility

### Camera Access Requirements
- **Chrome/Edge**: Full support
- **Safari**: Full support (requires HTTPS for remote access)
- **Firefox**: Full support

### Permissions
You must grant camera permission when prompted. If denied:
- Check browser settings → Privacy → Camera
- Reload the page and try again

## Troubleshooting

### Camera Not Working

**"Camera access denied"**
- Click the camera icon in browser address bar
- Select "Always allow" for camera
- Refresh the page

**"Failed to access camera"**
- Close other apps using the camera (Zoom, Skype, etc.)
- Check System Preferences → Security & Privacy → Camera
- Grant permission to your browser

**Black screen in preview**
- Camera may be in use by another tab/app
- Try restarting the browser
- Check if camera light is on (indicates another app is using it)

### Face Not Detected

**"Please show your face to the camera"**
- Ensure good lighting (face the light source)
- Face the camera directly
- Move closer to the camera (2-3 feet away)
- Remove glasses if they cause glare

**Registration taking too long**
- Face must be visible continuously for 3 seconds
- Don't move your head too much
- Ensure face is inside the circular guide

### Duplicate Name Error

**"User with this name already exists"**
- Choose a different name
- Or delete the existing user first
- Names must be unique for face recognition

## Tips for Best Results

### Lighting
- ✅ Face a window or light source
- ✅ Ensure even lighting on face
- ❌ Avoid backlighting (don't sit in front of window)
- ❌ Avoid harsh shadows

### Positioning
- ✅ Face camera directly
- ✅ 2-3 feet from camera
- ✅ Center face in the circle
- ❌ Don't tilt head too much
- ❌ Don't move during capture

### Expression
- ✅ Neutral expression works best
- ✅ Look directly at camera
- ✅ Can smile, but don't make exaggerated faces
- ❌ Avoid covering face with hands/hair

## Comparison with CLI Registration

### Web UI (New)
**Pros:**
- ✅ User-friendly interface
- ✅ Real-time visual feedback
- ✅ Progress indicators
- ✅ Accessible from any device
- ✅ Auto-creates database entries

**Cons:**
- ❌ Requires browser camera permissions
- ❌ Network dependent

### CLI (`register_face.py`)
**Pros:**
- ✅ Direct camera access
- ✅ Works offline
- ✅ No browser needed

**Cons:**
- ❌ Command-line only
- ❌ Less visual feedback
- ❌ Requires manual database migration

**Both methods work equally well for face recognition!**

## Security & Privacy

### Data Storage
- Face embeddings stored locally in `data/faces.pkl`
- No face images stored (only mathematical embeddings)
- No cloud upload - everything stays on your Mac
- User data in local SQLite database

### Camera Access
- Camera only accessed during registration
- Video stream not recorded or saved
- Frames processed in real-time and discarded
- Camera automatically released when done

### Permissions
- Browser camera permission required
- macOS camera permission (granted automatically)
- No microphone access needed
- No location or other permissions required

## Advanced Usage

### Registering Parents
Change role to 'parent' by editing the API call:
```javascript
// In admin.js, modify startRegistration()
role: 'parent'  // instead of 'child'
```

### Custom Capture Duration
Edit `services/registration_service.py`:
```python
self.capture_duration = 5  # Change from 3 to 5 seconds
```

### Adjusting Sample Rate
Edit `static/js/admin.js`:
```javascript
}, 100); // Change from 200ms to 100ms for more samples
```

## Next Steps

After registration:
1. User appears in "Manage Users" list immediately
2. Face recognition service has new user loaded
3. User can approach camera and be recognized
4. Tasks can be assigned to new user
5. Points tracking starts automatically

## FAQ

**Q: Can I register multiple people at once?**
A: No, register one person at a time for best accuracy.

**Q: How many face samples are collected?**
A: Approximately 15-20 samples over 3 seconds at 5fps.

**Q: Can I re-register if recognition isn't working?**
A: Yes, but you'll need to delete the existing user first or use a different name.

**Q: Does it work with glasses/beard/hat?**
A: Yes, but ensure your eyes and nose are clearly visible.

**Q: Can children register themselves?**
A: Yes! The interface is simple enough for kids to use with supervision.

---

**Camera registration makes onboarding new family members easy and fun!** 📷✨

See [README.md](README.md) for complete Kitchen Assistant documentation.
