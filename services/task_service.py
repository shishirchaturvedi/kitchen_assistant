from datetime import datetime, date, time as dt_time
from models import Task


class TaskService:
    """Service for task-related business logic."""

    @staticmethod
    def should_task_appear_today(task):
        """
        Determine if a task should appear for today based on recurrence pattern.
        """
        task_type = task['task_type']
        recurrence = task.get('recurrence_pattern')
        today = datetime.now()

        if task_type == 'one_time':
            # One-time tasks always appear until completed
            return True

        elif task_type == 'daily':
            # Daily tasks appear every day
            return True

        elif task_type == 'weekly':
            # Weekly tasks appear once per week
            # For now, appear every day but reset weekly
            return True

        elif task_type == 'scheduled':
            # Scheduled tasks appear based on recurrence pattern
            if not recurrence:
                return True

            # Parse recurrence pattern (e.g., "Mon,Wed,Fri")
            if recurrence == 'daily':
                return True
            elif recurrence == 'weekly':
                return today.weekday() == 0  # Monday
            else:
                # Parse comma-separated days
                days_map = {
                    'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3,
                    'Fri': 4, 'Sat': 5, 'Sun': 6
                }
                days = [day.strip() for day in recurrence.split(',')]
                day_numbers = [days_map.get(day) for day in days if day in days_map]
                return today.weekday() in day_numbers

        return True

    @staticmethod
    def check_task_time_window(task):
        """
        Check if current time is within task's scheduled time window.
        Returns (bool, message)
        """
        schedule_time = task.get('schedule_time')
        if not schedule_time:
            return True, "No schedule"

        try:
            # Parse schedule time (HH:MM format)
            scheduled_hour, scheduled_minute = map(int, schedule_time.split(':'))
            scheduled = dt_time(scheduled_hour, scheduled_minute)

            current_time = datetime.now().time()

            # Allow task 30 minutes before and after scheduled time
            tolerance_minutes = 30

            # Convert to minutes since midnight for easier comparison
            current_minutes = current_time.hour * 60 + current_time.minute
            scheduled_minutes = scheduled.hour * 60 + scheduled.minute

            diff = abs(current_minutes - scheduled_minutes)

            if diff <= tolerance_minutes:
                return True, "Within time window"
            elif current_minutes < scheduled_minutes:
                return False, f"Too early (scheduled for {schedule_time})"
            else:
                return False, f"Too late (scheduled time was {schedule_time})"

        except:
            return True, "Invalid schedule time format"

    @staticmethod
    def get_task_status(task, user_id):
        """
        Get detailed status of a task for a user.
        Returns dict with status info.
        """
        # Check if completed today
        completed_today = task.get('completed_today', False)
        awaiting_approval = task.get('awaiting_approval', False)

        if completed_today:
            if awaiting_approval:
                return {
                    'status': 'awaiting_approval',
                    'label': 'Awaiting Approval',
                    'color': 'yellow',
                    'can_complete': False
                }
            else:
                return {
                    'status': 'completed',
                    'label': 'Completed',
                    'color': 'green',
                    'can_complete': False
                }

        # Check time window for scheduled tasks
        if task['task_type'] == 'scheduled':
            in_window, message = TaskService.check_task_time_window(task)
            if not in_window:
                return {
                    'status': 'not_available',
                    'label': message,
                    'color': 'gray',
                    'can_complete': False
                }

        return {
            'status': 'available',
            'label': 'Available',
            'color': 'blue',
            'can_complete': True
        }

    @staticmethod
    def reset_daily_tasks():
        """
        Reset daily tasks (called by scheduler at midnight).
        This doesn't delete completions, it just makes tasks available again.
        """
        # Daily tasks are automatically "reset" because task_completions
        # are filtered by date when checking if completed.
        # No action needed here, but this hook exists for future logic.
        print(f"🔄 Daily tasks reset - {datetime.now()}")

    @staticmethod
    def reset_weekly_tasks():
        """Reset weekly tasks (called by scheduler on Sunday night)."""
        print(f"🔄 Weekly tasks reset - {datetime.now()}")

    @staticmethod
    def get_user_progress_summary(user_id):
        """
        Get summary of user's task progress.
        """
        tasks = Task.get_user_tasks(user_id)

        total_tasks = len(tasks)
        completed = sum(1 for t in tasks if t.get('completed_today'))
        awaiting_approval = sum(1 for t in tasks if t.get('awaiting_approval'))
        available = total_tasks - completed

        total_points_today = sum(
            t['points'] for t in tasks
            if t.get('completed_today') and not t.get('awaiting_approval')
        )

        potential_points = sum(
            t['points'] for t in tasks
            if not t.get('completed_today')
        )

        return {
            'total_tasks': total_tasks,
            'completed': completed,
            'awaiting_approval': awaiting_approval,
            'available': available,
            'points_earned_today': total_points_today,
            'potential_points': potential_points
        }
