#!/usr/bin/env python3
"""
Script to make Shishir an admin user.
"""

from models import User

def make_admin(name):
    """Change user role to parent/admin."""
    user = User.get_by_name(name)

    if not user:
        print(f"❌ User '{name}' not found")
        return False

    # Update role to parent
    success = User.update(user['id'], role='parent')

    if success:
        print(f"✅ {name} is now an admin (parent role)")
        return True
    else:
        print(f"❌ Failed to update {name}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Making Shishir an Admin")
    print("=" * 60)

    make_admin('Shishir')

    print("\nAll users:")
    users = User.get_all()
    for user in users:
        role_icon = "👨‍💼" if user['role'] == 'parent' else "👶"
        print(f"  {role_icon} {user['display_name']}: {user['role']}")

    print("=" * 60)
