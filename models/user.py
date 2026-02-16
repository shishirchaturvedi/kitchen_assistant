from database.db import get_db
from datetime import datetime


class User:
    """User model for family members."""

    @staticmethod
    def get_all():
        """Get all users."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, display_name, role, avatar_url,
                       total_points, created_at, last_seen
                FROM users
                ORDER BY total_points DESC
            """)
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_by_id(user_id):
        """Get user by ID."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, display_name, role, avatar_url,
                       total_points, created_at, last_seen
                FROM users
                WHERE id = ?
            """, (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def get_by_name(name):
        """Get user by name (used for face recognition lookup)."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, display_name, role, avatar_url,
                       total_points, created_at, last_seen
                FROM users
                WHERE name = ?
            """, (name,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def create(name, display_name=None, role='child', avatar_url=None):
        """Create a new user."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (name, display_name, role, avatar_url)
                VALUES (?, ?, ?, ?)
            """, (name, display_name or name, role, avatar_url))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def update_last_seen(user_id):
        """Update the last_seen timestamp for a user."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users
                SET last_seen = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (user_id,))
            conn.commit()

    @staticmethod
    def add_points(user_id, points):
        """Add points to a user's total."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users
                SET total_points = total_points + ?
                WHERE id = ?
            """, (points, user_id))
            conn.commit()

    @staticmethod
    def get_rank(user_id):
        """Get user's rank on the leaderboard."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) + 1 as rank
                FROM users
                WHERE total_points > (
                    SELECT total_points FROM users WHERE id = ?
                )
            """, (user_id,))
            row = cursor.fetchone()
            return row['rank'] if row else None

    @staticmethod
    def update(user_id, **kwargs):
        """Update user fields."""
        allowed_fields = ['display_name', 'role', 'avatar_url']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}

        if not updates:
            return False

        set_clause = ', '.join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [user_id]

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                UPDATE users
                SET {set_clause}
                WHERE id = ?
            """, values)
            conn.commit()
            return cursor.rowcount > 0
