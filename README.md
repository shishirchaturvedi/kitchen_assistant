# Kitchen Assistant - AI-Powered Family Reward System

A web-based household management system that uses facial recognition to automatically identify family members and display their personalized task dashboards with a points-based reward system.

## Features

- 📷 **Facial Recognition**: Automatic family member identification via camera
- ✅ **Task Management**: One-time, daily, weekly, and scheduled tasks
- 🏆 **Points & Rewards**: Earn points for completing tasks
- 📊 **Family Leaderboard**: Friendly competition and progress tracking
- 👨‍👩‍👧‍👦 **Parent Controls**: Approval workflows and task management
- 🎯 **Smart Dashboard**: Personalized task views for each family member

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite
- **Face Recognition**: InsightFace (buffalo_l model)
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Real-time Updates**: Server-Sent Events (SSE)
- **Camera**: OpenCV with macOS AVFoundation backend

## Installation

### Prerequisites

- Python 3.8+
- macOS (for built-in camera support)
- Webcam/Camera

### Setup

1. Clone or navigate to the project directory:
```bash
cd kitchen_assistant
```

2. Create a virtual environment (recommended):
```bash
python -m venv .venv
source .venv/bin/activate  # On macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Getting Started

### Step 1: Register Family Members

First, register each family member's face:

```bash
python register_face.py
```

- Look at the camera
- Follow the on-screen instructions
- Face samples will be captured for 3 seconds
- Press 'q' to quit

Repeat this for each family member.

### Step 2: Initialize Database

Run the setup script to create the database and sample tasks:

```bash
python setup_database.py
```

This will:
- Create all necessary database tables
- Migrate registered users to the database
- Create sample tasks (brushing teeth, piano practice, homework, etc.)

### Step 3: Start the Application

```bash
python app.py
```

The application will:
- Start the recognition service
- Open the camera
- Launch the web server on http://localhost:5000

### Step 4: Access the Web Interface

Open your browser to: **http://localhost:5000**

## Usage

### Main Recognition View

- Stand in front of the camera
- The system will recognize you automatically
- After 2 seconds, you'll be redirected to your personal dashboard

### Personal Dashboard

- View your assigned tasks for today
- Complete tasks by clicking the "Complete" button
- See your total points and current rank
- Track your streak of consecutive days
- View the family leaderboard

**Auto-return**: The dashboard automatically returns to the camera view after 5 minutes of inactivity.

### Admin Panel

Access via: **http://localhost:5000/admin**

**Pending Approvals Tab:**
- Review tasks awaiting approval
- Approve completed tasks to award points

**Manage Tasks Tab:**
- Create new tasks with custom settings:
  - Task type (daily, weekly, scheduled, one-time)
  - Points value
  - Assignment (specific user or all)
  - Approval requirement
  - Schedule time
- Edit or delete existing tasks

**Manage Users Tab:**
- View all registered family members
- See total points and activity

### Leaderboard

Access via: **http://localhost:5000/leaderboard**

- View rankings by week, month, or all-time
- Top 3 get special badges (🥇🥈🥉)
- Auto-refreshes every 30 seconds

## Task Types

1. **Daily Tasks**: Reset every day (e.g., brush teeth, make bed)
2. **Weekly Tasks**: Reset every week (e.g., clean room)
3. **Scheduled Tasks**: Time-based with 30-minute window (e.g., dinner at 5:30 PM)
4. **One-time Tasks**: Complete once (e.g., specific homework assignment)

## Parent Approval Workflow

Tasks marked "Requires Approval":
1. Child completes the task
2. Task shows as "Awaiting Approval" (yellow)
3. Parent reviews in Admin Panel
4. Parent approves → Points awarded

Tasks without approval requirement award points immediately.

## File Structure

```
kitchen_assistant/
├── app.py                          # Flask application
├── setup_database.py               # Database initialization script
├── register_face.py                # Face registration utility
├── main.py                         # Legacy recognition script
├── config.py                       # Configuration
├── requirements.txt                # Python dependencies
│
├── database/                       # Database layer
│   ├── schema.sql                  # SQLite schema
│   ├── db.py                       # Database utilities
│   └── __init__.py
│
├── models/                         # Data models
│   ├── user.py                     # User model
│   ├── task.py                     # Task model
│   ├── reward.py                   # Reward/points model
│   └── __init__.py
│
├── services/                       # Business logic
│   ├── recognition_service.py      # Face recognition service
│   ├── task_service.py             # Task management logic
│   ├── points_service.py           # Points calculation
│   └── __init__.py
│
├── core/                           # Core utilities (existing)
│   ├── camera.py                   # Camera handling
│   ├── recognizer.py               # Face detection
│   └── database.py                 # Face embeddings storage
│
├── templates/                      # HTML templates
│   ├── index.html                  # Recognition view
│   ├── dashboard.html              # User dashboard
│   ├── admin.html                  # Admin panel
│   └── leaderboard.html            # Leaderboard
│
├── static/                         # Frontend assets
│   ├── css/
│   │   └── styles.css              # Main stylesheet
│   └── js/
│       ├── recognition.js          # Recognition logic
│       ├── dashboard.js            # Dashboard logic
│       ├── admin.js                # Admin logic
│       └── leaderboard.js          # Leaderboard logic
│
└── data/                           # Data storage
    ├── faces.pkl                   # Face embeddings
    ├── kitchen_assistant.db        # SQLite database
    └── events.log                  # Recognition event log
```

## API Endpoints

### Users
- `GET /api/users` - List all users
- `GET /api/users/<id>` - Get user by ID
- `POST /api/users` - Create user
- `GET /api/users/<id>/tasks` - Get user's tasks
- `GET /api/users/<id>/stats` - Get user statistics

### Tasks
- `GET /api/tasks` - List all tasks
- `POST /api/tasks` - Create task
- `PUT /api/tasks/<id>` - Update task
- `DELETE /api/tasks/<id>` - Delete task
- `POST /api/tasks/<id>/complete` - Complete task
- `POST /api/tasks/completions/<id>/approve` - Approve completion

### Recognition
- `GET /video_feed` - Camera MJPEG stream
- `GET /api/recognition/stream` - SSE event stream
- `GET /api/recognition/current-user` - Get currently recognized user

### Leaderboard
- `GET /api/leaderboard?period=week` - Get rankings
- `GET /api/activity` - Get recent activity

## Configuration

Edit `config.py` to customize:
- Camera index
- Recognition threshold
- Database paths
- Event logging

Edit `app.py` for:
- Server host/port
- Debug mode
- Secret key

## Troubleshooting

### Camera Not Working
- Ensure camera permissions are granted to Terminal/Python
- Check `CAMERA_INDEX` in `config.py` (try 0, 1, or 2)
- macOS: System Preferences → Security & Privacy → Camera

### Face Not Recognized
- Ensure good lighting
- Face the camera directly
- Try re-registering with `register_face.py`
- Adjust `MATCH_THRESHOLD` in `config.py` (lower = stricter)

### Database Errors
- Delete `data/kitchen_assistant.db` and run `setup_database.py` again
- Ensure write permissions to `data/` directory

### Port Already in Use
- Change port in `app.py`: `app.run(port=5001)`
- Or kill existing process: `lsof -ti:5000 | xargs kill`

## Development

### Adding New Tasks
Use the Admin Panel or API:
```python
import requests

requests.post('http://localhost:5000/api/tasks', json={
    'title': 'New Task',
    'task_type': 'daily',
    'points': 15,
    'requires_approval': False
})
```

### Customizing Points
Edit tasks in Admin Panel or directly in database:
```python
from models import Task
Task.update(task_id, points=25)
```

## Security Notes

- All data stored locally (no cloud)
- Face embeddings never leave the device
- Intended for trusted home network use
- Add authentication for production use
- Consider HTTPS for remote access

## Future Enhancements

- Mobile app integration
- Email/SMS notifications
- Multiple camera support
- Gamification (badges, achievements)
- Export data to CSV
- Cloud backup option
- Multi-language support

## Credits

Built with:
- [Flask](https://flask.palletsprojects.com/)
- [InsightFace](https://github.com/deepinsight/insightface)
- [OpenCV](https://opencv.org/)

## License

This project is for personal/educational use.

---

**Enjoy building healthy habits with your family!** 🏡✨
