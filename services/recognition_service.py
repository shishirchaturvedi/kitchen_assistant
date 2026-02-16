import threading
import time
from queue import Queue
from core.camera import open_camera, read_frame
from core.recognizer import get_faces, find_match
from core.database import load_database
from models import User, Reward


class RecognitionService:
    """
    Service for handling face recognition and events.
    Manages camera, face detection, and SSE broadcasting.
    """

    def __init__(self):
        self.camera = None
        self.face_db = None
        self.current_user = None
        self.last_recognition_time = {}
        self.recognition_cooldown = 3  # seconds
        self.event_subscribers = []
        self.running = False
        self.thread = None

    def start(self):
        """Start the recognition service."""
        if self.running:
            return

        print("📷 Starting recognition service...")

        # Load face database
        self.face_db = load_database()
        if not self.face_db:
            print("⚠️  No faces registered yet")

        # Open camera
        try:
            self.camera = open_camera()
            print("✅ Camera opened successfully")
        except Exception as e:
            print(f"❌ Failed to open camera: {e}")
            return False

        self.running = True

        # Start recognition thread
        self.thread = threading.Thread(target=self._recognition_loop, daemon=True)
        self.thread.start()

        return True

    def stop(self):
        """Stop the recognition service."""
        print("🛑 Stopping recognition service...")
        self.running = False

        if self.thread:
            self.thread.join(timeout=2)

        if self.camera:
            self.camera.release()

        print("✅ Recognition service stopped")

    def _recognition_loop(self):
        """Main recognition loop (runs in background thread)."""
        while self.running:
            try:
                # Read frame
                frame = read_frame(self.camera)
                if frame is None:
                    time.sleep(0.1)
                    continue

                # Detect faces
                faces = get_faces(frame)

                if not faces:
                    self.current_user = None
                    continue

                # Process first detected face
                face = faces[0]
                name = find_match(face.embedding, self.face_db)

                if name != "Unknown":
                    self._handle_recognition(name, face)

                time.sleep(0.1)  # Limit to ~10 FPS

            except Exception as e:
                print(f"Recognition error: {e}")
                time.sleep(1)

    def _handle_recognition(self, name, face):
        """Handle a successful face recognition event."""
        current_time = time.time()

        # Check cooldown
        if name in self.last_recognition_time:
            if current_time - self.last_recognition_time[name] < self.recognition_cooldown:
                return  # Too soon, skip

        # Update last recognition time
        self.last_recognition_time[name] = current_time

        # Look up user in database
        user = User.get_by_name(name)
        if not user:
            print(f"⚠️  User '{name}' recognized but not in database")
            return

        # Update current user
        self.current_user = user

        # Update last seen
        User.update_last_seen(user['id'])

        # Log recognition event
        confidence_score = 0.9  # Placeholder, can be calculated from embedding similarity
        Reward.log_recognition_event(user['id'], confidence_score)

        # Voice welcome (import here to avoid circular dependency)
        try:
            from services.voice_service import voice_service
            voice_service.welcome_user(user)
        except Exception as e:
            print(f"⚠️  Voice welcome failed: {e}")

        # Broadcast to SSE subscribers
        self._broadcast_event({
            'type': 'recognition',
            'user': user,
            'timestamp': current_time
        })

        print(f"👋 Recognized: {user['display_name']}")

    def _broadcast_event(self, event):
        """Broadcast event to all SSE subscribers."""
        for queue in self.event_subscribers:
            try:
                queue.put(event)
            except:
                pass

    def subscribe(self):
        """Subscribe to recognition events (for SSE)."""
        queue = Queue(maxsize=10)
        self.event_subscribers.append(queue)
        return queue

    def unsubscribe(self, queue):
        """Unsubscribe from recognition events."""
        if queue in self.event_subscribers:
            self.event_subscribers.remove(queue)

    def get_current_user(self):
        """Get the currently recognized user."""
        return self.current_user

    def get_camera_frame(self):
        """Get the current camera frame for streaming."""
        if not self.camera:
            return None

        frame = read_frame(self.camera)
        return frame

    def reload_face_database(self):
        """Reload face database (after new registration)."""
        self.face_db = load_database()
        print("🔄 Face database reloaded")


# Global instance
recognition_service = RecognitionService()
