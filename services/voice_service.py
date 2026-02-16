import pyttsx3
import speech_recognition as sr
import threading
from queue import Queue
import time


class VoiceService:
    """
    Service for text-to-speech and speech recognition.
    Handles voice welcome messages and voice commands.
    """

    def __init__(self):
        # Text-to-Speech engine
        self.tts_engine = None
        self.tts_queue = Queue()
        self.tts_thread = None
        self.tts_running = False

        # Speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.listening = False
        self.command_callback = None

        # Track last announcement times to prevent repetition
        self.last_welcome_time = {}
        self.welcome_cooldown = 60  # 60 seconds between welcome messages

        # Initialize TTS
        self._init_tts()

    def _init_tts(self):
        """Initialize the text-to-speech engine."""
        try:
            self.tts_engine = pyttsx3.init()

            # Configure voice (use macOS voices)
            voices = self.tts_engine.getProperty('voices')
            # Try to use a natural-sounding voice (Samantha on macOS)
            for voice in voices:
                if 'samantha' in voice.name.lower() or 'female' in voice.name.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break

            # Set speech rate (words per minute) - faster for more natural sound
            self.tts_engine.setProperty('rate', 190)

            # Set volume (0.0 to 1.0)
            self.tts_engine.setProperty('volume', 0.85)

            print("✅ Text-to-speech initialized")
        except Exception as e:
            print(f"⚠️  TTS initialization failed: {e}")
            self.tts_engine = None

    def start_tts_worker(self):
        """Start the TTS worker thread."""
        if self.tts_running:
            return

        self.tts_running = True
        self.tts_thread = threading.Thread(target=self._tts_worker, daemon=True)
        self.tts_thread.start()

    def _tts_worker(self):
        """Worker thread that processes TTS queue."""
        while self.tts_running:
            try:
                text = self.tts_queue.get(timeout=1)
                if text and self.tts_engine:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
            except:
                pass

    def speak(self, text, async_mode=True):
        """
        Speak the given text.

        Args:
            text: Text to speak
            async_mode: If True, adds to queue (non-blocking). If False, speaks immediately.
        """
        if not self.tts_engine:
            print(f"🔊 (Would say: {text})")
            return

        if async_mode:
            self.tts_queue.put(text)
        else:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()

    def welcome_user(self, user, force=False):
        """
        Give a personalized voice welcome to the user.

        Args:
            user: User dictionary with display_name, total_points, etc.
            force: If True, bypass cooldown check
        """
        # Check cooldown to prevent repetitive announcements
        user_id = user['id']
        current_time = time.time()

        if not force and user_id in self.last_welcome_time:
            if current_time - self.last_welcome_time[user_id] < self.welcome_cooldown:
                return  # Skip, too soon

        # Update last welcome time
        self.last_welcome_time[user_id] = current_time

        # Simple, natural greeting - no need to always mention points
        greetings = [
            f"Hi {user['display_name']}!",
            f"Hey {user['display_name']}!",
            f"Welcome back, {user['display_name']}!",
        ]

        import random
        greeting = random.choice(greetings)

        self.speak(greeting)

    def announce_task_completion(self, task_title, points):
        """Announce task completion with points earned."""
        # Shorter, more natural messages
        import random
        messages = [
            f"Nice! {points} points.",
            f"Great work! {points} points.",
            f"Awesome! {points} points.",
        ]
        message = random.choice(messages)
        self.speak(message)

    def announce_points_awarded(self, points, total_points):
        """Announce points awarded after approval."""
        message = f"Approved! {points} points."
        self.speak(message)

    def announce_rank(self, rank, total_users):
        """Announce user's current rank."""
        if rank == 1:
            message = "You're number one!"
        elif rank == 2:
            message = "Second place!"
        elif rank == 3:
            message = "Third place!"
        else:
            message = f"Rank {rank}."

        self.speak(message)

    # ========================================================================
    # Speech Recognition
    # ========================================================================

    def start_listening(self, callback):
        """
        Start listening for voice commands.

        Args:
            callback: Function to call with recognized text
        """
        if self.listening:
            return

        self.command_callback = callback
        self.listening = True

        # Start listening thread
        listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
        listen_thread.start()

        print("🎤 Voice command listening started")

    def stop_listening(self):
        """Stop listening for voice commands."""
        self.listening = False
        print("🎤 Voice command listening stopped")

    def _listen_loop(self):
        """Background loop for listening to voice commands."""
        with sr.Microphone() as source:
            # Adjust for ambient noise
            print("🎤 Adjusting for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("🎤 Ready for voice commands!")

            while self.listening:
                try:
                    print("🎤 Listening...")
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)

                    # Recognize speech using Google Speech Recognition
                    try:
                        text = self.recognizer.recognize_google(audio)
                        print(f"🎤 Heard: {text}")

                        if self.command_callback:
                            self.command_callback(text)

                    except sr.UnknownValueError:
                        print("🎤 Could not understand audio")
                    except sr.RequestError as e:
                        print(f"🎤 Recognition error: {e}")

                except sr.WaitTimeoutError:
                    pass  # No speech detected, continue listening
                except Exception as e:
                    print(f"🎤 Listen error: {e}")
                    time.sleep(1)

    def process_command(self, command_text):
        """
        Process a voice command and return the action.

        Returns: dict with 'action' and 'parameters'
        """
        command = command_text.lower().strip()

        # Task completion commands
        if any(word in command for word in ['complete', 'finished', 'done']):
            if 'teeth' in command or 'brush' in command:
                return {'action': 'complete_task', 'task_keyword': 'brush'}
            elif 'piano' in command:
                return {'action': 'complete_task', 'task_keyword': 'piano'}
            elif 'homework' in command:
                return {'action': 'complete_task', 'task_keyword': 'homework'}
            elif 'dinner' in command or 'table' in command:
                return {'action': 'complete_task', 'task_keyword': 'dinner'}
            elif 'room' in command or 'clean' in command:
                return {'action': 'complete_task', 'task_keyword': 'room'}

        # Navigation commands
        elif any(word in command for word in ['dashboard', 'my tasks', 'show tasks']):
            return {'action': 'navigate', 'destination': 'dashboard'}

        elif 'leaderboard' in command or 'rankings' in command or 'scores' in command:
            return {'action': 'navigate', 'destination': 'leaderboard'}

        elif 'admin' in command or 'parent' in command:
            return {'action': 'navigate', 'destination': 'admin'}

        # Information commands
        elif 'points' in command or 'score' in command:
            return {'action': 'get_points'}

        elif 'rank' in command or 'position' in command:
            return {'action': 'get_rank'}

        elif 'tasks' in command and 'left' in command:
            return {'action': 'get_remaining_tasks'}

        # Help command
        elif 'help' in command or 'what can' in command:
            return {'action': 'help'}

        # Camera/home
        elif 'camera' in command or 'home' in command or 'back' in command:
            return {'action': 'navigate', 'destination': 'home'}

        return {'action': 'unknown', 'text': command}

    def speak_help(self):
        """Speak available voice commands."""
        help_text = """
        You can say commands like:
        Complete brush teeth.
        Complete piano practice.
        Show my tasks.
        Show leaderboard.
        What's my score?
        What's my rank?
        Go to dashboard.
        Go back to camera.
        """
        self.speak(help_text)

    def stop(self):
        """Stop all voice services."""
        self.tts_running = False
        self.listening = False
        print("🔊 Voice service stopped")


# Global instance
voice_service = VoiceService()
