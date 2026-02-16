import numpy as np
import time
from core.camera import open_camera, read_frame
from core.recognizer import get_faces, normalize
from core.database import load_database, save_database
from models import User


class RegistrationService:
    """
    Service for registering new users with face capture.
    Handles face sample collection and embedding storage.
    """

    def __init__(self):
        self.is_capturing = False
        self.camera = None
        self.samples = []
        self.capture_start_time = None
        self.capture_duration = 3  # seconds
        self.current_name = None
        self.progress = 0

    def start_registration(self, name, display_name=None, role='child'):
        """
        Start the registration process for a new user.

        Args:
            name: Unique name (used for face recognition)
            display_name: Display name (optional, defaults to name)
            role: User role ('child' or 'parent')

        Returns:
            dict with status and message
        """
        # Check if user already exists
        existing_user = User.get_by_name(name)
        if existing_user:
            return {
                'success': False,
                'error': 'User with this name already exists'
            }

        # Reset state
        self.samples = []
        self.capture_start_time = None
        self.current_name = name
        self.is_capturing = True
        self.progress = 0

        return {
            'success': True,
            'message': f'Registration started for {name}',
            'capture_duration': self.capture_duration
        }

    def capture_frame(self, frame):
        """
        Process a frame during registration to collect face samples.

        Args:
            frame: Camera frame (numpy array)

        Returns:
            dict with status, progress, and whether capture is complete
        """
        if not self.is_capturing:
            return {
                'success': False,
                'error': 'Registration not started'
            }

        # Detect faces in frame
        faces = get_faces(frame)

        if not faces:
            # No face detected, reset timer
            self.capture_start_time = None
            return {
                'success': True,
                'face_detected': False,
                'progress': 0,
                'message': 'Please show your face to the camera'
            }

        # Face detected
        if self.capture_start_time is None:
            self.capture_start_time = time.time()

        elapsed = time.time() - self.capture_start_time
        self.progress = min((elapsed / self.capture_duration) * 100, 100)

        # Collect sample
        face = faces[0]
        self.samples.append(face.embedding)

        # Check if capture complete
        if elapsed >= self.capture_duration:
            return self.complete_registration()

        return {
            'success': True,
            'face_detected': True,
            'progress': self.progress,
            'samples_collected': len(self.samples),
            'message': f'Capturing... {elapsed:.1f}s / {self.capture_duration}s'
        }

    def complete_registration(self):
        """
        Complete registration by averaging samples and saving.

        Returns:
            dict with completion status and user_id
        """
        if len(self.samples) == 0:
            return {
                'success': False,
                'error': 'No face samples collected'
            }

        # Average all collected samples
        avg_embedding = np.mean(self.samples, axis=0)

        # Normalize the averaged embedding (CRITICAL!)
        avg_embedding = normalize(avg_embedding)

        # Load existing face database
        face_db = load_database()

        # Add new user to face database
        face_db[self.current_name] = avg_embedding
        save_database(face_db)

        # Create user in SQL database
        user_id = User.create(
            name=self.current_name,
            display_name=self.current_name,
            role='child'
        )

        # Reset state
        self.is_capturing = False
        samples_count = len(self.samples)
        self.samples = []
        self.capture_start_time = None
        self.current_name = None
        self.progress = 0

        return {
            'success': True,
            'complete': True,
            'user_id': user_id,
            'samples_collected': samples_count,
            'message': f'Registration complete! Collected {samples_count} face samples.'
        }

    def cancel_registration(self):
        """Cancel ongoing registration."""
        self.is_capturing = False
        self.samples = []
        self.capture_start_time = None
        self.current_name = None
        self.progress = 0

        return {
            'success': True,
            'message': 'Registration cancelled'
        }

    def get_status(self):
        """Get current registration status."""
        return {
            'is_capturing': self.is_capturing,
            'progress': self.progress,
            'samples_collected': len(self.samples),
            'current_name': self.current_name
        }


# Global instance
registration_service = RegistrationService()
