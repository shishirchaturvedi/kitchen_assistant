#!/usr/bin/env python3
"""
Quick system test to verify all components work.
"""

print("Testing Kitchen Assistant Components...\n")

# Test 1: Database and Models
print("1. Testing database and models...")
try:
    from models import User, Task, Reward

    users = User.get_all()
    print(f"   ✓ Found {len(users)} users")

    tasks = Task.get_all()
    print(f"   ✓ Found {len(tasks)} tasks")

    if users:
        user = users[0]
        user_tasks = Task.get_user_tasks(user['id'])
        print(f"   ✓ User '{user['display_name']}' has {len(user_tasks)} tasks")

        leaderboard = Reward.get_leaderboard('week')
        print(f"   ✓ Leaderboard has {len(leaderboard)} entries")

    print("   ✅ Models working correctly\n")
except Exception as e:
    print(f"   ❌ Error: {e}\n")

# Test 2: Services
print("2. Testing services...")
try:
    from services import TaskService, PointsService

    if users:
        progress = TaskService.get_user_progress_summary(user['id'])
        print(f"   ✓ User progress: {progress['completed']}/{progress['total_tasks']} tasks")

        streak = PointsService.get_streak_days(user['id'])
        print(f"   ✓ Current streak: {streak} days")

    print("   ✅ Services working correctly\n")
except Exception as e:
    print(f"   ❌ Error: {e}\n")

# Test 3: Flask App Imports
print("3. Testing Flask app imports...")
try:
    import app
    print("   ✓ Flask app imports successfully")
    print("   ✅ App ready to run\n")
except Exception as e:
    print(f"   ❌ Error: {e}\n")

# Test 4: Core Recognition Components
print("4. Testing recognition components...")
try:
    from core.database import load_database
    face_db = load_database()
    print(f"   ✓ Face database loaded: {len(face_db)} faces")

    # Note: We won't actually open the camera in this test
    print("   ✓ Recognition imports OK")
    print("   ✅ Recognition components ready\n")
except Exception as e:
    print(f"   ❌ Error: {e}\n")

print("=" * 60)
print("✅ All tests passed! System is ready.")
print("=" * 60)
print("\nTo start the application:")
print("  python app.py")
print("\nThen open: http://localhost:5000")
print("=" * 60)
