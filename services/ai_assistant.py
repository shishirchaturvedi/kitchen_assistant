import requests
import json
from datetime import datetime
import os

# Try to import Anthropic SDK
try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


class AIAssistant:
    """
    AI assistant using Claude API (preferred) or Ollama (fallback).
    Provides greetings, task help, and general conversation.
    """

    def __init__(self, ollama_model='llama3.2:latest'):
        # Claude API setup
        self.anthropic_client = None
        self.claude_model = 'claude-sonnet-4-20250514'  # Latest Sonnet
        self.use_claude = False

        # Try to initialize Claude API
        api_key = os.environ.get('ANTHROPIC_API_KEY') or os.environ.get('CLAUDE_API_KEY')
        if ANTHROPIC_AVAILABLE and api_key:
            try:
                self.anthropic_client = Anthropic(api_key=api_key)
                self.use_claude = True
                print("✅ Claude API initialized (using Claude Sonnet 4)")
            except Exception as e:
                print(f"⚠️  Claude API initialization failed: {e}")

        # Ollama setup (fallback)
        self.ollama_model = ollama_model
        self.ollama_url = 'http://localhost:11434/api/generate'
        self.ollama_available = self._check_ollama()

        # Set availability
        self.available = self.use_claude or self.ollama_available
        self.model = self.claude_model if self.use_claude else self.ollama_model

        if self.use_claude:
            print("🤖 AI Mode: Claude API (Pro)")
        elif self.ollama_available:
            print("🤖 AI Mode: Ollama (Local)")
        else:
            print("🤖 AI Mode: Fallback (keyword-based)")

    def _check_ollama(self):
        """Check if Ollama is running."""
        try:
            response = requests.get('http://localhost:11434/api/tags', timeout=2)
            return response.status_code == 200
        except:
            return False

    def generate_greeting(self, user, tasks_info=None):
        """
        Generate a personalized greeting for the user.

        Args:
            user: User dict with display_name, total_points, etc.
            tasks_info: Optional dict with task statistics

        Returns:
            Greeting message string
        """
        if not self.available:
            # Fallback greeting without AI
            hour = datetime.now().hour
            if hour < 12:
                time_greeting = "Good morning"
            elif hour < 18:
                time_greeting = "Good afternoon"
            else:
                time_greeting = "Good evening"

            return f"{time_greeting}, {user['display_name']}! You have {user['total_points']} points. Ready to tackle some tasks?"

        # Build context
        context = f"""You are a friendly, encouraging AI assistant for a family task management system.
The user is {user['display_name']}.
They have {user['total_points']} total points.
"""

        if tasks_info:
            context += f"""
Today they have {tasks_info.get('total_tasks', 0)} tasks.
{tasks_info.get('completed', 0)} are completed.
{tasks_info.get('available', 0)} are still pending.
"""

        prompt = "Generate a warm, encouraging greeting (2-3 sentences max). Be friendly and motivating!"

        # Use Claude API if available
        if self.use_claude:
            return self._call_claude(context, prompt, max_tokens=100)
        else:
            # Use Ollama
            full_prompt = f"{context}\n\n{prompt}"
            response = self._call_ollama(full_prompt, max_tokens=100)
            return response if response else f"Hi {user['display_name']}! Ready to be awesome today?"

    def chat(self, user_message, user_context=None):
        """
        Have a conversation with the user.

        Args:
            user_message: User's message
            user_context: Dict with user info, tasks, etc.

        Returns:
            AI response string
        """
        if not self.available:
            return self._fallback_response(user_message)

        # Build context
        context = "You are a friendly, helpful AI assistant for a family task management system called Kitchen Assistant.\n"

        if user_context:
            context += f"""
Current user: {user_context.get('display_name', 'User')}
Total points: {user_context.get('total_points', 0)}
"""

            if 'tasks' in user_context:
                tasks = user_context['tasks']
                task_titles = [t['title'] for t in tasks[:5]]
                context += f"\nAvailable tasks: {', '.join(task_titles)}"

        context += """
You can help with:
- Task completion and tracking
- Points and rewards
- Motivation and encouragement
- General questions about the system

Be warm, encouraging, and concise (2-3 sentences max).
"""

        # Use Claude API if available
        if self.use_claude:
            return self._call_claude(context, user_message, max_tokens=150)
        else:
            # Use Ollama
            full_prompt = f"{context}\n\nUser: {user_message}\nAssistant:"
            response = self._call_ollama(full_prompt, max_tokens=150)
            return response if response else "I'm here to help! What would you like to know?"

    def suggest_task(self, user, tasks):
        """
        AI-powered task suggestion.

        Args:
            user: User dict
            tasks: List of available tasks

        Returns:
            Suggestion message
        """
        if not self.available or not tasks:
            if tasks:
                return f"How about starting with '{tasks[0]['title']}'? You'll earn {tasks[0]['points']} points!"
            return "You're all caught up! Great work!"

        task_list = "\n".join([f"- {t['title']} ({t['points']} points)" for t in tasks[:5]])

        context = f"You are an AI assistant helping prioritize tasks for {user['display_name']}."
        prompt = f"""
Available tasks:
{task_list}

Suggest which task to do next and why (2 sentences max). Be encouraging!"""

        # Use Claude API if available
        if self.use_claude:
            return self._call_claude(context, prompt, max_tokens=100)
        else:
            # Use Ollama
            full_prompt = f"{context}\n\n{prompt}"
            response = self._call_ollama(full_prompt, max_tokens=100)
            return response if response else f"I recommend '{tasks[0]['title']}' - it's worth {tasks[0]['points']} points!"

    def _call_claude(self, system_prompt, user_message, max_tokens=150):
        """
        Call Claude API.

        Args:
            system_prompt: System context
            user_message: User's message/prompt
            max_tokens: Max response length

        Returns:
            Generated text or None
        """
        if not self.anthropic_client:
            return None

        try:
            message = self.anthropic_client.messages.create(
                model=self.claude_model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7
            )

            # Extract text from response
            if message.content and len(message.content) > 0:
                return message.content[0].text.strip()

            return None

        except Exception as e:
            print(f"Claude API error: {e}")
            return None

    def _call_ollama(self, prompt, max_tokens=150):
        """
        Call Ollama API.

        Args:
            prompt: Prompt text
            max_tokens: Max response length

        Returns:
            Generated text or None
        """
        if not self.ollama_available:
            return None

        try:
            payload = {
                'model': self.ollama_model,
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': 0.7,
                    'num_predict': max_tokens,
                }
            }

            response = requests.post(
                self.ollama_url,
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()

        except Exception as e:
            print(f"Ollama error: {e}")

        return None

    def _fallback_response(self, message):
        """Fallback responses when AI is not available."""
        message_lower = message.lower()

        # Simple keyword matching
        if any(word in message_lower for word in ['hello', 'hi', 'hey']):
            return "Hello! How can I help you today?"

        elif any(word in message_lower for word in ['task', 'todo', 'do']):
            return "You can check your tasks in the dashboard! Click on any task to complete it."

        elif any(word in message_lower for word in ['points', 'score']):
            return "You can see your points at the top of the dashboard. Complete tasks to earn more!"

        elif any(word in message_lower for word in ['help', 'how']):
            return "I can help you with tasks, points, and motivation! Just ask me anything."

        else:
            return "That's interesting! I'm here to help with your tasks and rewards. What would you like to know?"


# Global instance
ai_assistant = AIAssistant()
