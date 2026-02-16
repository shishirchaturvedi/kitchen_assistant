import sqlite3
import os
from pathlib import Path
from contextlib import contextmanager

DATABASE_PATH = "data/kitchen_assistant.db"
SCHEMA_PATH = "database/schema.sql"


def get_db_connection():
    """Create a new database connection."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = get_db_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_db():
    """Initialize the database with schema."""
    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)

    # Read schema file
    if not os.path.exists(SCHEMA_PATH):
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")

    with open(SCHEMA_PATH, 'r') as f:
        schema = f.read()

    # Execute schema
    with get_db() as conn:
        conn.executescript(schema)

    print("✅ Database initialized successfully")
    return True


def migrate_existing_users():
    """
    Migrate existing users from faces.pkl to users table.
    This syncs the face database with the SQL database.
    """
    from core.database import load_database

    # Load face embeddings
    face_db = load_database()

    if not face_db:
        print("⚠️  No users found in faces.pkl")
        return

    with get_db() as conn:
        cursor = conn.cursor()

        migrated = 0
        skipped = 0

        for name in face_db.keys():
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE name = ?", (name,))
            existing = cursor.fetchone()

            if existing:
                skipped += 1
                continue

            # Insert new user
            cursor.execute("""
                INSERT INTO users (name, display_name, role)
                VALUES (?, ?, 'child')
            """, (name, name))

            migrated += 1

        conn.commit()

    print(f"✅ Migrated {migrated} users, {skipped} already existed")
    return migrated


def create_sample_tasks(parent_id=None):
    """Create sample tasks for testing."""
    sample_tasks = [
        {
            'title': 'Brush Teeth (Morning)',
            'description': 'Brush your teeth after breakfast',
            'task_type': 'daily',
            'points': 5,
            'requires_approval': False,
            'recurrence_pattern': 'daily'
        },
        {
            'title': 'Brush Teeth (Night)',
            'description': 'Brush your teeth before bed',
            'task_type': 'daily',
            'points': 5,
            'requires_approval': False,
            'recurrence_pattern': 'daily'
        },
        {
            'title': 'Piano Practice',
            'description': 'Practice piano for 30 minutes',
            'task_type': 'daily',
            'points': 20,
            'requires_approval': True,
            'recurrence_pattern': 'daily'
        },
        {
            'title': 'Homework',
            'description': 'Complete daily homework assignments',
            'task_type': 'daily',
            'points': 15,
            'requires_approval': True,
            'recurrence_pattern': 'daily'
        },
        {
            'title': 'Set Dinner Table',
            'description': 'Set the table before dinner',
            'task_type': 'daily',
            'points': 10,
            'requires_approval': False,
            'recurrence_pattern': 'daily',
            'schedule_time': '17:30'
        },
        {
            'title': 'Clean Room',
            'description': 'Clean and organize your room',
            'task_type': 'weekly',
            'points': 25,
            'requires_approval': True,
            'recurrence_pattern': 'weekly'
        }
    ]

    with get_db() as conn:
        cursor = conn.cursor()

        for task in sample_tasks:
            cursor.execute("""
                INSERT INTO tasks (
                    title, description, task_type, points,
                    requires_approval, recurrence_pattern, schedule_time, created_by
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                task['title'],
                task['description'],
                task['task_type'],
                task['points'],
                task['requires_approval'],
                task.get('recurrence_pattern'),
                task.get('schedule_time'),
                parent_id
            ))

        conn.commit()

    print(f"✅ Created {len(sample_tasks)} sample tasks")
