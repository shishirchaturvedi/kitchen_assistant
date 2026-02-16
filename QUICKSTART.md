# Quick Start Guide - Kitchen Assistant

## Your System is Ready! 🎉

The Kitchen Assistant web application has been successfully built and configured with:

✅ **3 registered users**: Shishir, Siya, Harshit
✅ **6 sample tasks** created (brushing teeth, piano practice, homework, etc.)
✅ **Database initialized** with all tables
✅ **Web interface** ready with 4 views
✅ **Face recognition** system configured

---

## Start the Application

### 1. Run the Flask Server

```bash
python app.py
```

You should see:
```
🚀 Starting Kitchen Assistant...
📷 Starting recognition service...
📷 Warming up camera...
✅ Camera opened successfully
✅ Recognition service started
 * Running on http://0.0.0.0:5000
```

### 2. Open Your Browser

Navigate to: **http://localhost:5000**

---

## How to Use

### Main Recognition View (/)

1. Stand in front of your MacBook camera
2. The system will recognize your face automatically
3. After 2 seconds, you'll be redirected to your personal dashboard

**First time setup**: The recognition service needs a moment to initialize. If recognition isn't working immediately, wait 10-20 seconds for the models to load.

### Your Personal Dashboard (/dashboard/<user_id>)

- View your tasks for today
- Click "Complete" to mark tasks as done
- Tasks with 🔒 require parent approval before points are awarded
- See your total points, rank, and streak
- View the family leaderboard on the right sidebar

**Auto-return**: After 5 minutes of inactivity, you'll be redirected back to the camera view.

### Admin Panel (/admin)

**Pending Approvals Tab:**
- See all tasks awaiting approval
- Click "Approve" to award points

**Manage Tasks Tab:**
- Click "+ Create New Task" to add tasks
- Configure task type, points, schedule, and approval requirements
- Delete tasks you no longer need

**Manage Users Tab:**
- View all family members and their stats

### Leaderboard (/leaderboard)

- View family rankings by week, month, or all-time
- Top 3 get special badges 🥇🥈🥉
- Auto-refreshes every 30 seconds

---

## Sample Tasks Created

Your system comes with these sample tasks:

1. **Brush Teeth (Morning)** - 5 points, daily
2. **Brush Teeth (Night)** - 5 points, daily
3. **Piano Practice** - 20 points, daily, requires approval
4. **Homework** - 15 points, daily, requires approval
5. **Set Dinner Table** - 10 points, daily, scheduled for 5:30 PM
6. **Clean Room** - 25 points, weekly, requires approval

Feel free to edit or delete these in the Admin Panel!

---

## Testing the System

### Complete Your First Task

1. Start the app: `python app.py`
2. Go to: http://localhost:5000
3. Stand in front of camera → Get recognized
4. On your dashboard, click "Complete" on "Brush Teeth (Morning)"
5. ✅ You earn 5 points instantly!

### Try Parent Approval Workflow

1. Complete "Piano Practice" (requires approval)
2. Status changes to "Awaiting Approval" (yellow)
3. Go to Admin Panel → Pending Approvals
4. Click "Approve"
5. ✅ 20 points awarded!

### Check the Leaderboard

1. Complete a few more tasks
2. Go to: http://localhost:5000/leaderboard
3. See your ranking update

---

## Troubleshooting

### Camera Not Working

**Issue**: Black screen or "Failed to open camera"

**Solutions**:
- Grant camera permissions: System Preferences → Security & Privacy → Camera
- Check if another app is using the camera
- Try restarting the app

### Face Not Recognized

**Issue**: System shows "Unknown"

**Solutions**:
- Ensure good lighting
- Face the camera directly
- Stand closer to the camera
- Try re-registering: `python register_face.py`

### Port Already in Use

**Issue**: "Address already in use" error

**Solution**:
```bash
# Kill existing process
lsof -ti:5000 | xargs kill

# Or use a different port
# Edit app.py, change: app.run(port=5001)
```

### Recognition Service Not Starting

**Issue**: Camera errors or recognition not working

**Check**:
1. InsightFace models downloaded? (should auto-download on first run)
2. Camera permissions granted?
3. Virtual environment activated?

---

## Tips for Best Results

### Face Recognition
- Stand 2-3 feet from camera
- Face the camera directly
- Ensure good lighting (natural light is best)
- Avoid backlighting (don't stand in front of windows)

### Task Management
- Create recurring tasks for daily routines
- Use time-based tasks for scheduled activities
- Set appropriate point values (harder tasks = more points)
- Enable approval for tasks that need verification

### Family Engagement
- Check the leaderboard together weekly
- Celebrate achievements and streaks
- Adjust point values based on difficulty
- Create special one-time tasks for extra chores

---

## Next Steps

### Customize for Your Family

1. **Edit Tasks**: Adjust the sample tasks to fit your household
2. **Set Point Values**: Make them motivating but fair
3. **Create New Tasks**: Add family-specific chores and activities
4. **Register More Users**: Run `python register_face.py` for additional family members

### Advanced Features

- **Scheduled Tasks**: Create time-based tasks (e.g., "Homework at 4:00 PM")
- **Weekly Tasks**: Perfect for room cleaning or weekend chores
- **Achievement Tracking**: Watch streak counters and progress summaries
- **Family Competition**: Use the leaderboard to encourage participation

---

## System Architecture

**Built with:**
- **Backend**: Python Flask + SQLite
- **Face Recognition**: InsightFace (buffalo_l model)
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Real-time**: Server-Sent Events (SSE)
- **Camera**: OpenCV with macOS AVFoundation

**Key Features:**
- ✅ Automatic user recognition
- ✅ Real-time dashboard updates
- ✅ Parent approval workflows
- ✅ Points and leaderboard system
- ✅ Multiple task types
- ✅ Streak tracking
- ✅ Responsive design

---

## Need Help?

**Check the full documentation**: `README.md`

**Common Commands**:
```bash
# Start the app
python app.py

# Register new users
python register_face.py

# Reset database (⚠️ deletes all data)
rm data/kitchen_assistant.db
python setup_database.py

# Run system tests
python test_system.py
```

---

## Enjoy! 🏡✨

Your Kitchen Assistant is ready to help build healthy habits and make household tasks fun through gamification and friendly competition!

**Access Points**:
- Main App: http://localhost:5000
- Dashboard: http://localhost:5000/dashboard/<user_id>
- Admin: http://localhost:5000/admin
- Leaderboard: http://localhost:5000/leaderboard

Happy task tracking!
