# Admin Features 👨‍💼

## Overview

Admin users (parents) now have special indicators and quick access to the Admin Panel directly from the dashboard.

## What's New

### 1. **Admin Badge**
- Shows "ADMIN" badge next to user's name
- Purple gradient styling
- Only visible when logged in as admin/parent

### 2. **Admin Panel Button**
- Gear icon ⚙️ in header (next to voice and home)
- Purple gradient background (stands out from other buttons)
- Quick access to admin panel
- Only visible for admin users

### 3. **Visual Indicators**
- Admin badge: Purple gradient with uppercase text
- Admin button: Pre-highlighted in purple
- Hover effects: Enhanced with shadow

## Who is Admin?

Users with `role='parent'` are admins:
- **Shishir** (set as admin via `make_admin.py`)
- Any future users added as parents

## Features Available to Admins

### From Dashboard:
- ⚙️ Click gear icon → Go to Admin Panel
- 👥 View all family members' tasks (click on leaderboard)
- 🎤 Same voice commands as everyone
- 🤖 AI assistant access

### From Admin Panel (`/admin`):
- ✅ Approve pending task completions
- ➕ Create new tasks
- ✏️ Edit existing tasks
- 🗑️ Delete/deactivate tasks
- 👤 Register new family members
- 📊 View all user statistics
- ⚙️ Configure task schedules and points

## Visual Design

### Admin Badge
```
Shishir [ADMIN]
  ↑       ↑
Name    Badge
```

**Style:**
- Small purple gradient pill
- Uppercase text
- Subtle shadow
- Matches theme colors

### Admin Button
```
Header: [⚙️ Admin] [🎤 Voice] [🏠 Home]
           ↑
     Purple/highlighted
```

**Style:**
- Gear icon (settings/admin)
- Purple gradient background
- Prominent but not distracting
- Hover effect with shadow

## How to Use

### As Admin (Shishir):

1. **Access Dashboard**
   - Go to `http://localhost:5001`
   - See "ADMIN" badge next to your name

2. **Quick Admin Access**
   - Look for ⚙️ gear icon (purple button)
   - Click to open Admin Panel
   - Manage tasks, approve completions, etc.

3. **Return to Dashboard**
   - Click "Dashboard" link in admin panel
   - Or use 🏠 Home button

### As Regular User (Siya, Harshit):

- No admin badge shown
- No gear icon in header
- Can only view/complete their own tasks
- Cannot access admin panel

## Setting Up New Admins

To make another user an admin:

```bash
python make_admin.py
```

Or manually:
```python
from models import User
User.update(user_id, role='parent')
```

## Admin Panel Features

### Task Management
- View all tasks across all users
- Create tasks with:
  - Type (daily, weekly, one-time, scheduled)
  - Points value
  - Assignment (specific user or all)
  - Approval requirement
  - Schedule/recurrence

### Approval Workflow
- View pending completions
- See which tasks await approval
- Approve or reject with one click
- Award points upon approval

### User Management
- Register new family members
- Capture face via camera
- Set role (child or parent)
- View user statistics

### Statistics & Reports
- Total points by user
- Task completion rates
- Leaderboard rankings
- Activity history

## Security

### Access Control
- Admin panel requires parent role
- Regular users redirected if they try to access `/admin`
- Face recognition links to user roles
- No external authentication (family-only app)

### Role Checking
Template checks role:
```jinja
{% if user.role == 'parent' %}
  <!-- Show admin features -->
{% endif %}
```

Backend checks role:
```python
if user['role'] != 'parent':
    return redirect('/dashboard')
```

## Comparison: Admin vs Regular User

| Feature | Admin (Parent) | Regular User (Child) |
|---------|---------------|---------------------|
| Dashboard | ✅ + Admin badge | ✅ Basic |
| View own tasks | ✅ | ✅ |
| View others' tasks | ✅ (click leaderboard) | ✅ (click leaderboard) |
| Complete tasks | ✅ | ✅ |
| Admin Panel button | ✅ Visible | ❌ Hidden |
| Approve tasks | ✅ | ❌ |
| Create tasks | ✅ | ❌ |
| Edit tasks | ✅ | ❌ |
| Register users | ✅ | ❌ |

## UI Elements

### Header Layout (Admin)
```
┌─────────────────────────────────────────────┐
│ [S] Shishir [ADMIN]           [⚙️] [🎤] [🏠] │
│     75 pts • Rank #2                        │
└─────────────────────────────────────────────┘
```

### Header Layout (Regular User)
```
┌─────────────────────────────────────────────┐
│ [S] Siya                          [🎤] [🏠] │
│     95 pts • Rank #1                        │
└─────────────────────────────────────────────┘
```

## Mobile Responsive

On smaller screens:
- Badge stays visible (smaller text)
- Admin button remains prominent
- Touch-friendly sizing maintained

## Customization

### Change Badge Text
Edit `templates/dashboard_v2.html`:
```html
<span class="admin-badge">Admin</span>
```

Change to: `Parent`, `Manager`, etc.

### Change Badge Color
Edit `static/css/dashboard_minimal.css`:
```css
.admin-badge {
    background: linear-gradient(135deg, #667eea, #764ba2);
}
```

Use different colors as needed.

### Hide Badge (Show Button Only)
Remove badge from template, keep button.

### Add More Admin Features
Add additional buttons with same pattern:
```html
{% if user.role == 'parent' %}
  <button>New Feature</button>
{% endif %}
```

## Testing

### Test Admin View:
1. Start app: `python app.py`
2. Go to: `http://localhost:5001`
3. Shishir's dashboard loads (he's admin)
4. Check for:
   - ✅ "ADMIN" badge next to name
   - ✅ Purple gear ⚙️ button in header
   - ✅ Button works (goes to admin panel)

### Test Regular User View:
1. Click on "Siya" in leaderboard
2. Dashboard switches to Siya
3. Check for:
   - ❌ No admin badge
   - ❌ No gear button
   - ✅ Only voice and home buttons

### Test Navigation:
1. As admin, click ⚙️ gear
2. Goes to `/admin`
3. Click "Dashboard" link
4. Returns to dashboard

## Future Enhancements

Possible additions:
- 📊 Quick stats in admin button tooltip
- 🔔 Notification badge for pending approvals
- 🎨 Different admin themes
- 👥 Multiple admin levels
- 📱 Admin mobile app

---

**Admins now have clear visual indicators and quick access to management tools!** 👨‍💼✨
