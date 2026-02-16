from models import User, Reward
from datetime import datetime, timedelta


class PointsService:
    """Service for points and rewards calculations."""

    @staticmethod
    def calculate_user_rank(user_id, period='week'):
        """
        Calculate user's rank on leaderboard for given period.
        """
        leaderboard = Reward.get_leaderboard(period=period, limit=100)

        for entry in leaderboard:
            if entry['id'] == user_id:
                return entry['rank']

        return len(leaderboard) + 1

    @staticmethod
    def get_rank_change(user_id, current_period='week', comparison_period='week'):
        """
        Get how user's rank changed compared to previous period.
        Returns (current_rank, previous_rank, change)
        """
        current_rank = PointsService.calculate_user_rank(user_id, current_period)

        # For comparison, we'd need historical data
        # For now, return None for change
        return (current_rank, None, None)

    @staticmethod
    def get_points_breakdown(user_id, period='week'):
        """
        Get detailed breakdown of how user earned points.
        """
        if period == 'week':
            days_ago = 7
        elif period == 'month':
            days_ago = 30
        else:
            days_ago = 7

        cutoff_date = (datetime.now() - timedelta(days=days_ago)).isoformat()

        from database.db import get_db

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    t.title,
                    t.task_type,
                    COUNT(*) as times_completed,
                    SUM(tc.points_awarded) as total_points
                FROM task_completions tc
                JOIN tasks t ON tc.task_id = t.id
                WHERE tc.user_id = ?
                  AND tc.approved_at IS NOT NULL
                  AND tc.completed_at >= ?
                GROUP BY t.id, t.title, t.task_type
                ORDER BY total_points DESC
            """, (user_id, cutoff_date))

            breakdown = [dict(row) for row in cursor.fetchall()]

        return breakdown

    @staticmethod
    def get_streak_days(user_id):
        """
        Calculate how many consecutive days user completed all their tasks.
        """
        from database.db import get_db

        # This is a simplified version
        # For production, you'd want to track daily completion status
        with get_db() as conn:
            cursor = conn.cursor()

            # Get dates where user completed at least one task
            cursor.execute("""
                SELECT DISTINCT DATE(completed_at) as completion_date
                FROM task_completions
                WHERE user_id = ?
                  AND approved_at IS NOT NULL
                ORDER BY completion_date DESC
                LIMIT 30
            """, (user_id,))

            dates = [row['completion_date'] for row in cursor.fetchall()]

        if not dates:
            return 0

        # Count consecutive days
        streak = 0
        today = datetime.now().date()

        for i, date_str in enumerate(dates):
            completion_date = datetime.fromisoformat(date_str).date()
            expected_date = today - timedelta(days=i)

            if completion_date == expected_date:
                streak += 1
            else:
                break

        return streak

    @staticmethod
    def get_achievement_progress(user_id):
        """
        Get user's progress towards achievements/badges.
        """
        stats = Reward.get_user_stats(user_id, period='all_time')
        streak = PointsService.get_streak_days(user_id)
        user = User.get_by_id(user_id)

        achievements = []

        # Points milestones
        point_milestones = [100, 250, 500, 1000, 2500, 5000]
        total_points = user['total_points']

        for milestone in point_milestones:
            achievements.append({
                'name': f'{milestone} Points Club',
                'description': f'Earn {milestone} total points',
                'progress': min(total_points, milestone),
                'target': milestone,
                'completed': total_points >= milestone
            })

        # Streak milestones
        streak_milestones = [3, 7, 14, 30]

        for days in streak_milestones:
            achievements.append({
                'name': f'{days} Day Streak',
                'description': f'Complete tasks for {days} days in a row',
                'progress': min(streak, days),
                'target': days,
                'completed': streak >= days
            })

        # Task completion milestones
        tasks_completed = stats.get('tasks_completed', 0)
        task_milestones = [10, 25, 50, 100, 250]

        for count in task_milestones:
            achievements.append({
                'name': f'{count} Tasks Master',
                'description': f'Complete {count} tasks',
                'progress': min(tasks_completed, count),
                'target': count,
                'completed': tasks_completed >= count
            })

        return achievements

    @staticmethod
    def suggest_next_task(user_id):
        """
        Suggest which task user should do next.
        Prioritizes high-value tasks and scheduled tasks.
        """
        from models import Task
        from services.task_service import TaskService

        tasks = Task.get_user_tasks(user_id)

        # Filter to incomplete tasks
        available_tasks = [
            t for t in tasks
            if not t.get('completed_today')
        ]

        if not available_tasks:
            return None

        # Score tasks
        scored_tasks = []
        for task in available_tasks:
            score = task['points']

            # Boost scheduled tasks that are due now
            if task['task_type'] == 'scheduled':
                in_window, _ = TaskService.check_task_time_window(task)
                if in_window:
                    score += 50

            # Boost high-value tasks
            if task['points'] >= 20:
                score += 10

            scored_tasks.append((score, task))

        # Sort by score
        scored_tasks.sort(reverse=True, key=lambda x: x[0])

        return scored_tasks[0][1] if scored_tasks else None
