from database.db import get_db
from datetime import datetime, date, timedelta


class Task:
    """Task model for managing family tasks."""

    @staticmethod
    def get_all(include_inactive=False):
        """Get all tasks."""
        with get_db() as conn:
            cursor = conn.cursor()
            where_clause = "" if include_inactive else "WHERE is_active = 1"
            cursor.execute(f"""
                SELECT id, title, description, task_type, points,
                       requires_approval, schedule_time, recurrence_pattern,
                       assigned_to, created_by, is_active, created_at
                FROM tasks
                {where_clause}
                ORDER BY created_at DESC
            """)
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_by_id(task_id):
        """Get task by ID."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, title, description, task_type, points,
                       requires_approval, schedule_time, recurrence_pattern,
                       assigned_to, created_by, is_active, created_at
                FROM tasks
                WHERE id = ?
            """, (task_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def get_user_tasks(user_id, include_completed_today=True):
        """
        Get tasks for a specific user.
        Includes tasks assigned to them or to everyone (assigned_to IS NULL).
        """
        today = date.today().isoformat()

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    t.id,
                    t.title,
                    t.description,
                    t.task_type,
                    t.points,
                    t.requires_approval,
                    t.schedule_time,
                    t.recurrence_pattern,
                    tc.id as completion_id,
                    tc.completed_at,
                    tc.approved_at,
                    tc.points_awarded
                FROM tasks t
                LEFT JOIN task_completions tc ON (
                    t.id = tc.task_id
                    AND tc.user_id = ?
                    AND DATE(tc.completed_at) = ?
                )
                WHERE t.is_active = 1
                  AND (t.assigned_to = ? OR t.assigned_to IS NULL)
                ORDER BY t.schedule_time ASC, t.points DESC
            """, (user_id, today, user_id))

            tasks = []
            for row in cursor.fetchall():
                task = dict(row)
                # Add completion status
                task['completed_today'] = task['completion_id'] is not None
                task['awaiting_approval'] = (
                    task['completion_id'] is not None and
                    task['requires_approval'] and
                    task['approved_at'] is None
                )
                tasks.append(task)

            return tasks

    @staticmethod
    def create(title, task_type, points=10, description=None, requires_approval=False,
               schedule_time=None, recurrence_pattern=None, assigned_to=None, created_by=None):
        """Create a new task."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO tasks (
                    title, description, task_type, points, requires_approval,
                    schedule_time, recurrence_pattern, assigned_to, created_by
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, description, task_type, points, requires_approval,
                  schedule_time, recurrence_pattern, assigned_to, created_by))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def update(task_id, **kwargs):
        """Update task fields."""
        allowed_fields = [
            'title', 'description', 'task_type', 'points', 'requires_approval',
            'schedule_time', 'recurrence_pattern', 'assigned_to', 'is_active'
        ]
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}

        if not updates:
            return False

        set_clause = ', '.join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [task_id]

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                UPDATE tasks
                SET {set_clause}
                WHERE id = ?
            """, values)
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def delete(task_id):
        """Soft delete a task (set is_active = 0)."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE tasks
                SET is_active = 0
                WHERE id = ?
            """, (task_id,))
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def complete(task_id, user_id, notes=None):
        """
        Mark a task as completed.
        Returns the completion ID.
        """
        task = Task.get_by_id(task_id)
        if not task:
            return None

        with get_db() as conn:
            cursor = conn.cursor()

            # Check if already completed today
            today = date.today().isoformat()
            cursor.execute("""
                SELECT id FROM task_completions
                WHERE task_id = ? AND user_id = ?
                  AND DATE(completed_at) = ?
            """, (task_id, user_id, today))

            if cursor.fetchone():
                return None  # Already completed today

            # Create completion record
            cursor.execute("""
                INSERT INTO task_completions (
                    task_id, user_id, notes, points_awarded
                )
                VALUES (?, ?, ?, ?)
            """, (task_id, user_id, notes, task['points']))

            completion_id = cursor.lastrowid

            # If doesn't require approval, award points immediately
            if not task['requires_approval']:
                cursor.execute("""
                    UPDATE task_completions
                    SET approved_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (completion_id,))

                cursor.execute("""
                    UPDATE users
                    SET total_points = total_points + ?
                    WHERE id = ?
                """, (task['points'], user_id))

            conn.commit()
            return completion_id

    @staticmethod
    def approve_completion(completion_id, approver_id):
        """Approve a task completion and award points."""
        with get_db() as conn:
            cursor = conn.cursor()

            # Get completion details
            cursor.execute("""
                SELECT tc.user_id, tc.points_awarded, tc.approved_at
                FROM task_completions tc
                WHERE tc.id = ?
            """, (completion_id,))

            completion = cursor.fetchone()
            if not completion or completion['approved_at']:
                return False  # Not found or already approved

            # Approve and award points
            cursor.execute("""
                UPDATE task_completions
                SET approved_at = CURRENT_TIMESTAMP,
                    approved_by = ?
                WHERE id = ?
            """, (approver_id, completion_id))

            cursor.execute("""
                UPDATE users
                SET total_points = total_points + ?
                WHERE id = ?
            """, (completion['points_awarded'], completion['user_id']))

            conn.commit()
            return True

    @staticmethod
    def get_pending_approvals():
        """Get all task completions awaiting approval."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    tc.id as completion_id,
                    tc.task_id,
                    tc.user_id,
                    tc.completed_at,
                    tc.points_awarded,
                    tc.notes,
                    t.title as task_title,
                    u.display_name as user_name
                FROM task_completions tc
                JOIN tasks t ON tc.task_id = t.id
                JOIN users u ON tc.user_id = u.id
                WHERE t.requires_approval = 1
                  AND tc.approved_at IS NULL
                ORDER BY tc.completed_at ASC
            """)
            return [dict(row) for row in cursor.fetchall()]
