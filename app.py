from flask import Flask, render_template, jsonify, request, Response
from flask_cors import CORS
import os
import numpy as np

from database import init_db, migrate_existing_users
from models import User, Task, Reward

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'kitchen-assistant-secret-key-change-in-production')
app.config['DATABASE'] = 'data/kitchen_assistant.db'
app.config['FACE_DATABASE'] = 'data/faces.pkl'
app.config['DEBUG'] = True

CORS(app)

# Initialize database on first run
if not os.path.exists(app.config['DATABASE']):
    print("🔧 First time setup - initializing database...")
    init_db()
    migrate_existing_users()
    print("✅ Setup complete!")


# ============================================================================
# Main View Routes
# ============================================================================

@app.route('/')
def index():
    """Default dashboard view - shows first user (Shishir)."""
    # Get first user (Shishir - admin)
    users = User.get_all()
    if users:
        first_user = users[0]  # Shishir is the first user
        return render_template('dashboard_v2.html', user=first_user)
    else:
        # No users yet, show camera registration
        return render_template('index.html')


@app.route('/camera')
def camera_view():
    """Camera recognition view."""
    return render_template('index.html')


@app.route('/dashboard/<int:user_id>')
def dashboard(user_id):
    """User-specific dashboard (enhanced v2)."""
    user = User.get_by_id(user_id)
    if not user:
        return "User not found", 404

    return render_template('dashboard_v2.html', user=user)


@app.route('/dashboard/v1/<int:user_id>')
def dashboard_v1(user_id):
    """User-specific dashboard (original version)."""
    user = User.get_by_id(user_id)
    if not user:
        return "User not found", 404

    return render_template('dashboard.html', user=user)


@app.route('/admin')
def admin():
    """Parent control panel."""
    return render_template('admin.html')


@app.route('/leaderboard')
def leaderboard():
    """Family leaderboard view."""
    return render_template('leaderboard.html')


# ============================================================================
# API Routes - Users
# ============================================================================

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get all users."""
    users = User.get_all()
    return jsonify(users)


@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get user by ID."""
    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify(user)


@app.route('/api/users', methods=['POST'])
def create_user():
    """Create a new user."""
    data = request.json
    name = data.get('name')
    display_name = data.get('display_name')
    role = data.get('role', 'child')

    if not name:
        return jsonify({'error': 'Name is required'}), 400

    user_id = User.create(name, display_name, role)
    return jsonify({'id': user_id, 'message': 'User created'}), 201


@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update user."""
    data = request.json
    success = User.update(user_id, **data)

    if success:
        return jsonify({'message': 'User updated'})
    else:
        return jsonify({'error': 'User not found or no changes'}), 404


# ============================================================================
# API Routes - Tasks
# ============================================================================

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks."""
    tasks = Task.get_all()
    return jsonify(tasks)


@app.route('/api/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Get task by ID."""
    task = Task.get_by_id(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    return jsonify(task)


@app.route('/api/users/<int:user_id>/tasks', methods=['GET'])
def get_user_tasks(user_id):
    """Get tasks for a specific user."""
    tasks = Task.get_user_tasks(user_id)
    return jsonify(tasks)


@app.route('/api/tasks', methods=['POST'])
def create_task():
    """Create a new task."""
    data = request.json

    required_fields = ['title', 'task_type']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400

    task_id = Task.create(
        title=data['title'],
        task_type=data['task_type'],
        points=data.get('points', 10),
        description=data.get('description'),
        requires_approval=data.get('requires_approval', False),
        schedule_time=data.get('schedule_time'),
        recurrence_pattern=data.get('recurrence_pattern'),
        assigned_to=data.get('assigned_to'),
        created_by=data.get('created_by')
    )

    return jsonify({'id': task_id, 'message': 'Task created'}), 201


@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Update task."""
    data = request.json
    success = Task.update(task_id, **data)

    if success:
        return jsonify({'message': 'Task updated'})
    else:
        return jsonify({'error': 'Task not found or no changes'}), 404


@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """Delete (deactivate) task."""
    success = Task.delete(task_id)

    if success:
        return jsonify({'message': 'Task deleted'})
    else:
        return jsonify({'error': 'Task not found'}), 404


@app.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    """Mark task as completed."""
    data = request.json
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    completion_id = Task.complete(task_id, user_id, data.get('notes'))

    if completion_id:
        return jsonify({'completion_id': completion_id, 'message': 'Task completed'})
    else:
        return jsonify({'error': 'Task not found or already completed today'}), 400


@app.route('/api/tasks/completions/<int:completion_id>/approve', methods=['POST'])
def approve_task(completion_id):
    """Approve a task completion."""
    data = request.json
    approver_id = data.get('approver_id')

    if not approver_id:
        return jsonify({'error': 'approver_id required'}), 400

    success = Task.approve_completion(completion_id, approver_id)

    if success:
        return jsonify({'message': 'Task approved and points awarded'})
    else:
        return jsonify({'error': 'Completion not found or already approved'}), 404


@app.route('/api/tasks/pending-approvals', methods=['GET'])
def get_pending_approvals():
    """Get all pending task approvals."""
    approvals = Task.get_pending_approvals()
    return jsonify(approvals)


# ============================================================================
# API Routes - Rewards & Leaderboard
# ============================================================================

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    """Get leaderboard rankings."""
    period = request.args.get('period', 'week')
    limit = int(request.args.get('limit', 10))

    rankings = Reward.get_leaderboard(period, limit)
    return jsonify(rankings)


@app.route('/api/users/<int:user_id>/stats', methods=['GET'])
def get_user_stats(user_id):
    """Get user statistics."""
    period = request.args.get('period', 'week')
    stats = Reward.get_user_stats(user_id, period)
    return jsonify(stats)


@app.route('/api/activity', methods=['GET'])
def get_activity():
    """Get recent activity."""
    user_id = request.args.get('user_id', type=int)
    limit = request.args.get('limit', 10, type=int)

    activity = Reward.get_recent_activity(user_id, limit)
    return jsonify(activity)


# ============================================================================
# Camera & Recognition Routes
# ============================================================================

from services.recognition_service import recognition_service
from services.points_service import PointsService
import cv2
import json


@app.route('/video_feed')
def video_feed():
    """Video streaming route using Motion JPEG."""
    def generate():
        """Generate MJPEG stream from camera."""
        while True:
            frame = recognition_service.get_camera_frame()
            if frame is None:
                continue

            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue

            frame_bytes = buffer.tobytes()

            # Yield frame in multipart format
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

    return Response(generate(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/recognition/stream')
def sse_stream():
    """Server-Sent Events stream for live recognition events."""
    def event_stream():
        """Generate SSE events."""
        queue = recognition_service.subscribe()
        try:
            while True:
                # Get event from queue (blocks until event available)
                event = queue.get(timeout=30)

                # Format as SSE
                data = json.dumps(event, default=str)
                yield f"data: {data}\n\n"

        except Exception as e:
            print(f"SSE stream error: {e}")
        finally:
            recognition_service.unsubscribe(queue)

    return Response(event_stream(), mimetype='text/event-stream')


@app.route('/api/recognition/current-user', methods=['GET'])
def get_current_user():
    """Get currently recognized user."""
    user = recognition_service.get_current_user()
    if user:
        return jsonify(user)
    else:
        return jsonify({'user': None}), 200


@app.route('/api/recognition/start', methods=['POST'])
def start_recognition():
    """Start the recognition service."""
    success = recognition_service.start()
    if success:
        return jsonify({'message': 'Recognition service started'})
    else:
        return jsonify({'error': 'Failed to start recognition service'}), 500


@app.route('/api/recognition/stop', methods=['POST'])
def stop_recognition():
    """Stop the recognition service."""
    recognition_service.stop()
    return jsonify({'message': 'Recognition service stopped'})


# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


# ============================================================================
# Additional API Routes
# ============================================================================

from services.task_service import TaskService
from services.points_service import PointsService


@app.route('/api/users/<int:user_id>/progress', methods=['GET'])
def get_user_progress(user_id):
    """Get user's task progress summary."""
    progress = TaskService.get_user_progress_summary(user_id)
    return jsonify(progress)


@app.route('/api/users/<int:user_id>/points-breakdown', methods=['GET'])
def get_points_breakdown(user_id):
    """Get detailed breakdown of user's points."""
    period = request.args.get('period', 'week')
    breakdown = PointsService.get_points_breakdown(user_id, period)
    return jsonify(breakdown)


@app.route('/api/users/<int:user_id>/streak', methods=['GET'])
def get_user_streak(user_id):
    """Get user's current streak."""
    streak = PointsService.get_streak_days(user_id)
    return jsonify({'streak_days': streak})


@app.route('/api/users/<int:user_id>/achievements', methods=['GET'])
def get_user_achievements(user_id):
    """Get user's achievement progress."""
    achievements = PointsService.get_achievement_progress(user_id)
    return jsonify(achievements)


@app.route('/api/users/<int:user_id>/next-task', methods=['GET'])
def get_next_task(user_id):
    """Get suggested next task for user."""
    task = PointsService.suggest_next_task(user_id)
    if task:
        return jsonify(task)
    else:
        return jsonify({'message': 'No tasks available'}), 200


# ============================================================================
# Voice API Routes
# ============================================================================

from services.voice_service import voice_service


@app.route('/api/voice/speak', methods=['POST'])
def voice_speak():
    """Make the system speak a message."""
    data = request.json
    text = data.get('text')

    if not text:
        return jsonify({'error': 'text required'}), 400

    voice_service.speak(text)
    return jsonify({'message': 'Speaking...'}), 200


@app.route('/api/voice/command', methods=['POST'])
def voice_command():
    """
    Process a voice command and execute the action.
    Frontend sends recognized speech text here for processing.
    """
    data = request.json
    command_text = data.get('command')
    user_id = data.get('user_id')

    if not command_text:
        return jsonify({'error': 'command required'}), 400

    # Process command
    action = voice_service.process_command(command_text)

    # Execute action based on type
    response = {'action': action['action']}

    if action['action'] == 'complete_task':
        # Find and complete task
        if not user_id:
            return jsonify({'error': 'user_id required for task completion'}), 400

        keyword = action.get('task_keyword')
        tasks = Task.get_user_tasks(user_id)

        # Find matching task
        matching_task = None
        for task in tasks:
            if keyword in task['title'].lower() and not task.get('completed_today'):
                matching_task = task
                break

        if matching_task:
            completion_id = Task.complete(matching_task['id'], user_id)
            if completion_id:
                voice_service.announce_task_completion(matching_task['title'], matching_task['points'])
                response['task_completed'] = matching_task['title']
                response['points'] = matching_task['points']
            else:
                voice_service.speak("Sorry, couldn't complete that task.")
                response['error'] = 'Task completion failed'
        else:
            voice_service.speak(f"I couldn't find a task matching {keyword}.")
            response['error'] = 'Task not found'

    elif action['action'] == 'get_points':
        if user_id:
            user = User.get_by_id(user_id)
            if user:
                voice_service.speak(f"You have {user['total_points']} points.")
                response['points'] = user['total_points']

    elif action['action'] == 'get_rank':
        if user_id:
            rank = User.get_rank(user_id)
            if rank:
                voice_service.announce_rank(rank, len(User.get_all()))
                response['rank'] = rank

    elif action['action'] == 'help':
        voice_service.speak_help()
        response['message'] = 'Help spoken'

    elif action['action'] == 'navigate':
        response['navigate_to'] = action['destination']

    elif action['action'] == 'unknown':
        voice_service.speak("Sorry, I didn't understand that command. Say 'help' for available commands.")
        response['message'] = 'Unknown command'

    return jsonify(response)


@app.route('/api/voice/toggle-listening', methods=['POST'])
def toggle_voice_listening():
    """Toggle voice command listening on/off."""
    data = request.json
    enable = data.get('enable', True)

    if enable:
        # Start listening with command callback
        def handle_command(text):
            print(f"Voice command received: {text}")
            # Commands are processed via /api/voice/command endpoint

        voice_service.start_listening(handle_command)
        return jsonify({'message': 'Voice listening enabled', 'listening': True})
    else:
        voice_service.stop_listening()
        return jsonify({'message': 'Voice listening disabled', 'listening': False})


# ============================================================================
# User Registration API Routes
# ============================================================================

from services.registration_service import registration_service
from services.ai_assistant import ai_assistant


@app.route('/api/register/start', methods=['POST'])
def start_registration():
    """Start user registration process."""
    data = request.json
    name = data.get('name')
    display_name = data.get('display_name')
    role = data.get('role', 'child')

    if not name:
        return jsonify({'error': 'Name is required'}), 400

    result = registration_service.start_registration(name, display_name, role)

    if result['success']:
        return jsonify(result), 200
    else:
        return jsonify(result), 400


@app.route('/api/register/capture-frame', methods=['POST'])
def capture_registration_frame():
    """
    Process a single frame for registration.
    Expects base64 encoded image data from webcam.
    """
    import base64
    import cv2

    data = request.json
    image_data = data.get('image')

    if not image_data:
        return jsonify({'error': 'No image data provided'}), 400

    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1])
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # Process frame for registration
        result = registration_service.capture_frame(frame)

        return jsonify(result), 200

    except Exception as e:
        return jsonify({'error': f'Frame processing failed: {str(e)}'}), 500


@app.route('/api/register/complete', methods=['POST'])
def complete_registration():
    """Complete the registration process manually."""
    result = registration_service.complete_registration()

    if result['success']:
        # Reload face database in recognition service
        recognition_service.reload_face_database()
        return jsonify(result), 200
    else:
        return jsonify(result), 400


@app.route('/api/register/cancel', methods=['POST'])
def cancel_registration():
    """Cancel ongoing registration."""
    result = registration_service.cancel_registration()
    return jsonify(result), 200


@app.route('/api/register/status', methods=['GET'])
def get_registration_status():
    """Get current registration status."""
    status = registration_service.get_status()
    return jsonify(status), 200


# ============================================================================
# AI Assistant API Routes
# ============================================================================

@app.route('/api/ai/greeting', methods=['POST'])
def ai_greeting():
    """Generate AI greeting for user."""
    data = request.json
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    # Get task info for context
    tasks = Task.get_user_tasks(user_id)
    tasks_info = {
        'total_tasks': len(tasks),
        'completed': sum(1 for t in tasks if t.get('completed_today')),
        'available': sum(1 for t in tasks if not t.get('completed_today'))
    }

    greeting = ai_assistant.generate_greeting(user, tasks_info)
    return jsonify({'greeting': greeting})


@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    """Chat with AI assistant."""
    data = request.json
    message = data.get('message')
    user_id = data.get('user_id')

    if not message:
        return jsonify({'error': 'message required'}), 400

    # Build user context
    user_context = None
    if user_id:
        user = User.get_by_id(user_id)
        if user:
            tasks = Task.get_user_tasks(user_id)
            user_context = {
                'display_name': user['display_name'],
                'total_points': user['total_points'],
                'tasks': tasks
            }

    response = ai_assistant.chat(message, user_context)
    return jsonify({'response': response})


@app.route('/api/ai/suggest-task', methods=['POST'])
def ai_suggest_task():
    """Get AI task suggestion."""
    data = request.json
    user_id = data.get('user_id')

    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    user = User.get_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    tasks = Task.get_user_tasks(user_id)
    # Filter to only incomplete tasks
    available_tasks = [t for t in tasks if not t.get('completed_today')]

    suggestion = ai_assistant.suggest_task(user, available_tasks)
    return jsonify({'suggestion': suggestion})


@app.route('/api/ai/status', methods=['GET'])
def ai_status():
    """Check if AI assistant (Ollama) is available."""
    return jsonify({
        'available': ai_assistant.available,
        'model': ai_assistant.model
    })


# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == '__main__':
    # Auto-start services
    print("🚀 Starting Kitchen Assistant...")
    recognition_service.start()

    # Start voice TTS worker
    voice_service.start_tts_worker()
    print("🔊 Voice service ready")

    try:
        app.run(
            host='0.0.0.0',
            port=5001,  # Changed from 5000 to avoid macOS AirPlay Receiver conflict
            debug=True,
            threaded=True,
            use_reloader=False  # Disable reloader to prevent double camera open
        )
    finally:
        recognition_service.stop()
        voice_service.stop()
