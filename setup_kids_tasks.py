#!/usr/bin/env python3
"""
Setup tasks for Siya and Harshit.
"""

from models import User, Task

def setup_tasks():
    """Create all tasks for Siya and Harshit."""

    # Get users
    siya = User.get_by_name('Siya')
    harshit = User.get_by_name('Harshit')

    if not siya or not harshit:
        print("❌ Users not found. Make sure Siya and Harshit are registered.")
        return

    print(f"Setting up tasks for {siya['display_name']} and {harshit['display_name']}...\n")

    # ============================================================================
    # SIYA'S TASKS
    # ============================================================================

    siya_tasks = [
        # Dance & Music
        {
            'title': 'Bharatnatyam Dance Class',
            'description': 'Attend Bharatnatyam dance class',
            'task_type': 'weekly',
            'recurrence_pattern': 'Wed',
            'points': 20,
            'assigned_to': siya['id']
        },
        {
            'title': 'Piano Practice',
            'description': 'Piano lesson and practice',
            'task_type': 'weekly',
            'recurrence_pattern': 'Mon',
            'points': 15,
            'assigned_to': siya['id']
        },

        # Sports
        {
            'title': 'Swimming Class',
            'description': 'Sunday swimming session',
            'task_type': 'weekly',
            'recurrence_pattern': 'Sun',
            'points': 20,
            'assigned_to': siya['id']
        },

        # Daily homework (weekdays)
        {
            'title': 'Maths Homework (30 min)',
            'description': 'Complete daily maths homework',
            'task_type': 'daily',
            'recurrence_pattern': 'Mon,Tue,Wed,Thu,Fri',
            'points': 15,
            'assigned_to': siya['id']
        },
        {
            'title': 'IXL English (30 min)',
            'description': 'Complete IXL English practice',
            'task_type': 'daily',
            'recurrence_pattern': 'Mon,Tue,Wed,Thu,Fri',
            'points': 15,
            'assigned_to': siya['id']
        },

        # House chores
        {
            'title': 'Cleanup Room',
            'description': 'Clean and organize your room',
            'task_type': 'daily',
            'recurrence_pattern': 'daily',
            'points': 10,
            'assigned_to': siya['id']
        },

        # Hindi class (shared)
        {
            'title': 'Hindi Class',
            'description': 'Attend Hindi class',
            'task_type': 'weekly',
            'recurrence_pattern': 'Sat',
            'points': 15,
            'assigned_to': siya['id']
        }
    ]

    # ============================================================================
    # HARSHIT'S TASKS
    # ============================================================================

    harshit_tasks = [
        # Sports
        {
            'title': 'Swimming (Mon)',
            'description': 'Monday swimming session',
            'task_type': 'weekly',
            'recurrence_pattern': 'Mon',
            'points': 20,
            'assigned_to': harshit['id']
        },
        {
            'title': 'Swimming (Wed)',
            'description': 'Wednesday swimming session',
            'task_type': 'weekly',
            'recurrence_pattern': 'Wed',
            'points': 20,
            'assigned_to': harshit['id']
        },
        {
            'title': 'Swimming (Thu)',
            'description': 'Thursday swimming session',
            'task_type': 'weekly',
            'recurrence_pattern': 'Thu',
            'points': 20,
            'assigned_to': harshit['id']
        },

        # Music
        {
            'title': 'Alto Saxophone Lessons',
            'description': 'Friday saxophone practice',
            'task_type': 'weekly',
            'recurrence_pattern': 'Fri',
            'points': 15,
            'assigned_to': harshit['id']
        },

        # Hindi class (shared)
        {
            'title': 'Hindi Class',
            'description': 'Attend Hindi class',
            'task_type': 'weekly',
            'recurrence_pattern': 'Sat',
            'points': 15,
            'assigned_to': harshit['id']
        },

        # House chores
        {
            'title': 'Cleanup Room',
            'description': 'Clean and organize your room',
            'task_type': 'daily',
            'recurrence_pattern': 'daily',
            'points': 10,
            'assigned_to': harshit['id']
        },

        # Weekend cooking
        {
            'title': 'Cook a Meal',
            'description': 'Prepare a meal over the weekend',
            'task_type': 'weekly',
            'recurrence_pattern': 'Sat,Sun',
            'points': 25,
            'assigned_to': harshit['id']
        }
    ]

    # Create all tasks
    print("Creating Siya's tasks...")
    for task_data in siya_tasks:
        try:
            task_id = Task.create(**task_data)
            print(f"  ✅ {task_data['title']}")
        except Exception as e:
            print(f"  ❌ {task_data['title']}: {e}")

    print(f"\nCreating Harshit's tasks...")
    for task_data in harshit_tasks:
        try:
            task_id = Task.create(**task_data)
            print(f"  ✅ {task_data['title']}")
        except Exception as e:
            print(f"  ❌ {task_data['title']}: {e}")

    print("\n" + "=" * 60)
    print("✅ Task setup complete!")
    print("=" * 60)

    # Show summary
    print("\n📊 Summary:\n")

    siya_all_tasks = Task.get_user_tasks(siya['id'])
    harshit_all_tasks = Task.get_user_tasks(harshit['id'])

    print(f"Siya has {len(siya_all_tasks)} tasks:")
    for task in siya_all_tasks:
        schedule = task.get('recurrence_pattern', 'One-time')
        print(f"  • {task['title']} - {schedule} ({task['points']} pts)")

    print(f"\nHarshit has {len(harshit_all_tasks)} tasks:")
    for task in harshit_all_tasks:
        schedule = task.get('recurrence_pattern', 'One-time')
        print(f"  • {task['title']} - {schedule} ({task['points']} pts)")

if __name__ == '__main__':
    print("=" * 60)
    print("Setting Up Kids' Tasks")
    print("=" * 60)
    print()

    setup_tasks()
