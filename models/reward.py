from database.db import get_db
from datetime import datetime, timedelta


class Reward:
    """Reward model for tracking points and leaderboard."""

    @staticmethod
    def get_leaderboard(period='all_time', limit=10):
        """
        Get leaderboard rankings.
        period: 'all_time', 'week', 'month'
        """
        if period == 'all_time':
            # Use total_points from users table
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT
                        u.id,
                        u.name,
                        u.display_name,
                        u.avatar_url,
                        u.total_points as points,
                        ROW_NUMBER() OVER (ORDER BY u.total_points DESC) as rank
                    FROM users u
                    WHERE u.role = 'child'
                    ORDER BY u.total_points DESC
                    LIMIT ?
                """, (limit,))
                return [dict(row) for row in cursor.fetchall()]

        else:
            # Calculate points from task_completions in period
            if period == 'week':
                days_ago = 7
            elif period == 'month':
                days_ago = 30
            else:
                days_ago = 7

            cutoff_date = (datetime.now() - timedelta(days=days_ago)).isoformat()

            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT
                        u.id,
                        u.name,
                        u.display_name,
                        u.avatar_url,
                        COALESCE(SUM(tc.points_awarded), 0) as points,
                        ROW_NUMBER() OVER (ORDER BY COALESCE(SUM(tc.points_awarded), 0) DESC) as rank
                    FROM users u
                    LEFT JOIN task_completions tc ON (
                        u.id = tc.user_id
                        AND tc.approved_at IS NOT NULL
                        AND tc.completed_at >= ?
                    )
                    WHERE u.role = 'child'
                    GROUP BY u.id
                    ORDER BY points DESC
                    LIMIT ?
                """, (cutoff_date, limit))
                return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_user_stats(user_id, period='week'):
        """Get detailed statistics for a user."""
        if period == 'week':
            days_ago = 7
        elif period == 'month':
            days_ago = 30
        else:
            days_ago = 7

        cutoff_date = (datetime.now() - timedelta(days=days_ago)).isoformat()

        with get_db() as conn:
            cursor = conn.cursor()

            # Total points in period
            cursor.execute("""
                SELECT COALESCE(SUM(points_awarded), 0) as total_points
                FROM task_completions
                WHERE user_id = ?
                  AND approved_at IS NOT NULL
                  AND completed_at >= ?
            """, (user_id, cutoff_date))
            points_row = cursor.fetchone()
            total_points = points_row['total_points']

            # Tasks completed in period
            cursor.execute("""
                SELECT COUNT(*) as tasks_completed
                FROM task_completions
                WHERE user_id = ?
                  AND approved_at IS NOT NULL
                  AND completed_at >= ?
            """, (user_id, cutoff_date))
            tasks_row = cursor.fetchone()
            tasks_completed = tasks_row['tasks_completed']

            # Pending approvals
            cursor.execute("""
                SELECT COUNT(*) as pending_approvals
                FROM task_completions tc
                JOIN tasks t ON tc.task_id = t.id
                WHERE tc.user_id = ?
                  AND t.requires_approval = 1
                  AND tc.approved_at IS NULL
            """, (user_id,))
            pending_row = cursor.fetchone()
            pending_approvals = pending_row['pending_approvals']

            return {
                'total_points': total_points,
                'tasks_completed': tasks_completed,
                'pending_approvals': pending_approvals,
                'period': period
            }

    @staticmethod
    def log_recognition_event(user_id, confidence_score):
        """Log a face recognition event."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO recognition_events (user_id, confidence_score)
                VALUES (?, ?)
            """, (user_id, confidence_score))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def get_recent_activity(user_id=None, limit=10):
        """Get recent task completions (for activity feed)."""
        with get_db() as conn:
            cursor = conn.cursor()

            if user_id:
                where_clause = "WHERE tc.user_id = ?"
                params = (user_id, limit)
            else:
                where_clause = ""
                params = (limit,)

            cursor.execute(f"""
                SELECT
                    tc.id,
                    tc.completed_at,
                    tc.approved_at,
                    tc.points_awarded,
                    t.title as task_title,
                    u.display_name as user_name
                FROM task_completions tc
                JOIN tasks t ON tc.task_id = t.id
                JOIN users u ON tc.user_id = u.id
                {where_clause}
                ORDER BY tc.completed_at DESC
                LIMIT ?
            """, params)

            return [dict(row) for row in cursor.fetchall()]
