#!/usr/bin/env python3
"""
Setup script for Kitchen Assistant database.
Initializes database, migrates users from faces.pkl, and creates sample tasks.
"""

from database import init_db, migrate_existing_users
from database.db import create_sample_tasks
from models import User

def main():
    print("=" * 60)
    print("Kitchen Assistant - Database Setup")
    print("=" * 60)

    # Step 1: Initialize database
    print("\n1. Initializing database...")
    init_db()

    # Step 2: Migrate existing users from faces.pkl
    print("\n2. Migrating users from faces.pkl...")
    migrate_existing_users()

    # Step 3: Check if we have any users
    users = User.get_all()
    print(f"\n3. Found {len(users)} users in database:")
    for user in users:
        print(f"   - {user['display_name']} (ID: {user['id']}, Role: {user['role']})")

    # Step 4: Create sample tasks
    print("\n4. Creating sample tasks...")
    if users:
        # Use first user as task creator (or create a parent user)
        parent_users = [u for u in users if u['role'] == 'parent']
        if not parent_users:
            print("   No parent user found. Creating default parent user...")
            parent_id = User.create('Parent', 'Parent', 'parent')
        else:
            parent_id = parent_users[0]['id']

        create_sample_tasks(parent_id)
    else:
        print("   ⚠️  No users found. Please register faces first using register_face.py")
        print("   Skipping sample task creation.")

    # Step 5: Summary
    print("\n" + "=" * 60)
    print("✅ Database setup complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. If you haven't registered any faces yet, run: python register_face.py")
    print("2. Start the web application: python app.py")
    print("3. Open your browser to: http://localhost:5000")
    print("\nNote: The recognition service will auto-start with the app.")
    print("=" * 60)

if __name__ == '__main__':
    main()
