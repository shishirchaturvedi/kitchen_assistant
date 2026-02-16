// Dashboard View - Task Management

// Auto-return to camera after 5 minutes of inactivity
let inactivityTimeout;
const INACTIVITY_LIMIT = 5 * 60 * 1000; // 5 minutes

function resetInactivityTimer() {
    clearTimeout(inactivityTimeout);
    inactivityTimeout = setTimeout(() => {
        returnToCamera();
    }, INACTIVITY_LIMIT);
}

function returnToCamera() {
    window.location.href = '/';
}

// Track user activity
document.addEventListener('click', resetInactivityTimer);
document.addEventListener('keypress', resetInactivityTimer);
document.addEventListener('scroll', resetInactivityTimer);

// Load dashboard data
async function loadDashboard() {
    try {
        // Load user rank
        const rankResp = await fetch(`/api/leaderboard?period=week`);
        const leaderboard = await rankResp.json();
        const userEntry = leaderboard.find(entry => entry.id === userId);
        if (userEntry) {
            document.getElementById('user-rank').textContent = `#${userEntry.rank}`;
        }

        // Load streak
        const streakResp = await fetch(`/api/users/${userId}/streak`);
        const streakData = await streakResp.json();
        document.getElementById('streak-days').textContent = streakData.streak_days;

        // Load progress summary
        const progressResp = await fetch(`/api/users/${userId}/progress`);
        const progress = await progressResp.json();
        updateProgressBar(progress);

        // Load tasks
        const tasksResp = await fetch(`/api/users/${userId}/tasks`);
        const tasks = await tasksResp.json();
        renderTasks(tasks);

        // Load mini leaderboard
        renderMiniLeaderboard(leaderboard.slice(0, 5));

        // Load points breakdown
        const breakdownResp = await fetch(`/api/users/${userId}/points-breakdown?period=week`);
        const breakdown = await breakdownResp.json();
        renderPointsBreakdown(breakdown);

    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

function updateProgressBar(progress) {
    const percentage = progress.total_tasks > 0
        ? (progress.completed / progress.total_tasks) * 100
        : 0;

    document.getElementById('progress-fill').style.width = `${percentage}%`;
    document.getElementById('progress-text').textContent =
        `${progress.completed} of ${progress.total_tasks} tasks completed (${progress.points_earned_today} points earned today)`;
}

function renderTasks(tasks) {
    const tasksList = document.getElementById('tasks-list');

    if (tasks.length === 0) {
        tasksList.innerHTML = '<p class="loading">No tasks available</p>';
        return;
    }

    tasksList.innerHTML = tasks.map(task => {
        const isCompleted = task.completed_today && !task.awaiting_approval;
        const isAwaiting = task.awaiting_approval;

        let statusClass = '';
        let statusLabel = '';
        if (isCompleted) {
            statusClass = 'completed';
            statusLabel = '<span style="color: green;">✓ Completed</span>';
        } else if (isAwaiting) {
            statusClass = 'awaiting-approval';
            statusLabel = '<span style="color: orange;">⏳ Awaiting Approval</span>';
        } else {
            statusLabel = '<button class="btn-primary" onclick="completeTask(' + task.id + ')">Complete</button>';
        }

        return `
            <div class="task-item ${statusClass}">
                <div class="task-info">
                    <h4>${task.title}</h4>
                    ${task.description ? `<p style="font-size: 0.9rem; color: #666;">${task.description}</p>` : ''}
                    <div class="task-meta">
                        <span>${task.task_type}</span>
                        ${task.schedule_time ? `<span>📅 ${task.schedule_time}</span>` : ''}
                    </div>
                </div>
                <div class="task-actions">
                    <span class="points-badge">+${task.points}</span>
                    ${statusLabel}
                </div>
            </div>
        `;
    }).join('');
}

async function completeTask(taskId) {
    try {
        const response = await fetch(`/api/tasks/${taskId}/complete`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: userId })
        });

        if (response.ok) {
            // Reload dashboard to show updated state
            loadDashboard();
        } else {
            const error = await response.json();
            alert(error.error || 'Failed to complete task');
        }
    } catch (error) {
        console.error('Error completing task:', error);
        alert('Failed to complete task');
    }
}

function renderMiniLeaderboard(leaders) {
    const leaderboardDiv = document.getElementById('mini-leaderboard');

    leaderboardDiv.innerHTML = leaders.map((leader, index) => {
        const isCurrentUser = leader.id === userId;
        return `
            <div style="display: flex; justify-content: space-between; padding: 10px; background: ${isCurrentUser ? '#e8f5e9' : '#f9f9f9'}; border-radius: 6px; margin-bottom: 8px;">
                <span><strong>#${index + 1}</strong> ${leader.display_name}</span>
                <span style="color: #4CAF50; font-weight: bold;">${leader.points} pts</span>
            </div>
        `;
    }).join('');
}

function renderPointsBreakdown(breakdown) {
    const breakdownDiv = document.getElementById('points-breakdown');

    if (breakdown.length === 0) {
        breakdownDiv.innerHTML = '<p style="color: #666; text-align: center;">No tasks completed this week</p>';
        return;
    }

    breakdownDiv.innerHTML = breakdown.map(item => `
        <div style="display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #eee;">
            <span>${item.title}</span>
            <span style="color: #4CAF50; font-weight: bold;">${item.total_points} pts</span>
        </div>
    `).join('');
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    resetInactivityTimer();
    loadDashboard();
});
