// Admin Panel - Task and User Management

function returnToCamera() {
    window.location.href = '/';
}

// Tab switching
function showTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(`tab-${tabName}`).classList.add('active');
    event.target.classList.add('active');

    // Load tab data
    if (tabName === 'pending') {
        loadPendingApprovals();
    } else if (tabName === 'tasks') {
        loadAllTasks();
    } else if (tabName === 'users') {
        loadUsers();
    }
}

// Load pending approvals
async function loadPendingApprovals() {
    const container = document.getElementById('pending-approvals');

    try {
        const response = await fetch('/api/tasks/pending-approvals');
        const approvals = await response.json();

        if (approvals.length === 0) {
            container.innerHTML = '<p class="loading">No pending approvals</p>';
            return;
        }

        container.innerHTML = approvals.map(approval => `
            <div class="task-item awaiting-approval" style="margin-bottom: 15px;">
                <div class="task-info">
                    <h4>${approval.task_title}</h4>
                    <div class="task-meta">
                        <span>User: ${approval.user_name}</span>
                        <span>Completed: ${new Date(approval.completed_at).toLocaleString()}</span>
                        <span>Points: ${approval.points_awarded}</span>
                    </div>
                    ${approval.notes ? `<p style="font-style: italic; color: #666;">${approval.notes}</p>` : ''}
                </div>
                <div class="task-actions">
                    <button class="btn-success" onclick="approveTask(${approval.completion_id})">✓ Approve</button>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Error loading approvals:', error);
        container.innerHTML = '<p class="loading">Error loading approvals</p>';
    }
}

async function approveTask(completionId) {
    // For simplicity, using user_id = 1 as approver (should be from login in production)
    const approverId = 1;

    try {
        const response = await fetch(`/api/tasks/completions/${completionId}/approve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ approver_id: approverId })
        });

        if (response.ok) {
            loadPendingApprovals(); // Reload list
            alert('Task approved!');
        } else {
            const error = await response.json();
            alert(error.error || 'Failed to approve task');
        }
    } catch (error) {
        console.error('Error approving task:', error);
        alert('Failed to approve task');
    }
}

// Load all tasks
async function loadAllTasks() {
    const container = document.getElementById('tasks-list-admin');

    try {
        const response = await fetch('/api/tasks');
        const tasks = await response.json();

        if (tasks.length === 0) {
            container.innerHTML = '<p class="loading">No tasks created yet</p>';
            return;
        }

        container.innerHTML = tasks.map(task => `
            <div class="task-item" style="margin-bottom: 15px;">
                <div class="task-info">
                    <h4>${task.title}</h4>
                    ${task.description ? `<p style="color: #666;">${task.description}</p>` : ''}
                    <div class="task-meta">
                        <span>Type: ${task.task_type}</span>
                        <span>Points: ${task.points}</span>
                        ${task.requires_approval ? '<span>🔒 Requires Approval</span>' : ''}
                        ${task.schedule_time ? `<span>📅 ${task.schedule_time}</span>` : ''}
                        ${!task.is_active ? '<span style="color: red;">Inactive</span>' : ''}
                    </div>
                </div>
                <div class="task-actions">
                    <button class="btn-danger" onclick="deleteTask(${task.id})">Delete</button>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Error loading tasks:', error);
        container.innerHTML = '<p class="loading">Error loading tasks</p>';
    }
}

async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task?')) {
        return;
    }

    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadAllTasks(); // Reload list
        } else {
            alert('Failed to delete task');
        }
    } catch (error) {
        console.error('Error deleting task:', error);
        alert('Failed to delete task');
    }
}

// Show/hide task creation form
function showCreateTaskForm() {
    document.getElementById('create-task-form').classList.remove('hidden');
    loadUsersForAssignment();
}

function hideCreateTaskForm() {
    document.getElementById('create-task-form').classList.add('hidden');
    document.getElementById('task-form').reset();
}

// Load users for task assignment
async function loadUsersForAssignment() {
    try {
        const response = await fetch('/api/users');
        const users = await response.json();

        const select = document.getElementById('task-assigned');
        select.innerHTML = '<option value="">All Users</option>' +
            users.filter(u => u.role === 'child').map(u =>
                `<option value="${u.id}">${u.display_name}</option>`
            ).join('');

    } catch (error) {
        console.error('Error loading users:', error);
    }
}

// Handle task form submission
document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('task-form');
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const taskData = {
                title: document.getElementById('task-title').value,
                description: document.getElementById('task-description').value,
                task_type: document.getElementById('task-type').value,
                points: parseInt(document.getElementById('task-points').value),
                schedule_time: document.getElementById('task-schedule').value || null,
                assigned_to: document.getElementById('task-assigned').value || null,
                requires_approval: document.getElementById('task-requires-approval').checked,
                created_by: 1 // Should be from login in production
            };

            // Set recurrence pattern based on task type
            if (taskData.task_type === 'daily') {
                taskData.recurrence_pattern = 'daily';
            } else if (taskData.task_type === 'weekly') {
                taskData.recurrence_pattern = 'weekly';
            }

            try {
                const response = await fetch('/api/tasks', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(taskData)
                });

                if (response.ok) {
                    hideCreateTaskForm();
                    loadAllTasks();
                    alert('Task created successfully!');
                } else {
                    const error = await response.json();
                    alert(error.error || 'Failed to create task');
                }
            } catch (error) {
                console.error('Error creating task:', error);
                alert('Failed to create task');
            }
        });
    }

    // Load initial data
    loadPendingApprovals();
});

// Load users list
async function loadUsers() {
    const container = document.getElementById('users-list');

    try {
        const response = await fetch('/api/users');
        const users = await response.json();

        container.innerHTML = users.map(user => `
            <div class="task-item" style="margin-bottom: 15px;">
                <div class="task-info">
                    <h4>${user.display_name}</h4>
                    <div class="task-meta">
                        <span>Role: ${user.role}</span>
                        <span>Total Points: ${user.total_points}</span>
                        ${user.last_seen ? `<span>Last seen: ${new Date(user.last_seen).toLocaleString()}</span>` : ''}
                    </div>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Error loading users:', error);
        container.innerHTML = '<p class="loading">Error loading users</p>';
    }
}

// ============================================================================
// User Registration Functions
// ============================================================================

let videoStream = null;
let captureInterval = null;

function showRegistrationModal() {
    document.getElementById('registration-modal').classList.remove('hidden');
    document.getElementById('registration-form').classList.remove('hidden');
    document.getElementById('registration-capture').classList.add('hidden');
    document.getElementById('registration-complete').classList.add('hidden');
}

function closeRegistrationModal() {
    // Stop camera if running
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
        videoStream = null;
    }

    if (captureInterval) {
        clearInterval(captureInterval);
        captureInterval = null;
    }

    document.getElementById('registration-modal').classList.add('hidden');

    // Reload users list
    loadUsers();
}

async function startRegistration() {
    const name = document.getElementById('register-name').value.trim();
    const displayName = document.getElementById('register-display').value.trim();

    if (!name) {
        alert('Please enter a name');
        return;
    }

    try {
        // Start registration on server
        const response = await fetch('/api/register/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: name,
                display_name: displayName || name,
                role: 'child'
            })
        });

        const result = await response.json();

        if (!result.success) {
            alert(result.error || 'Registration failed');
            return;
        }

        // Show capture screen
        document.getElementById('registration-form').classList.add('hidden');
        document.getElementById('registration-capture').classList.remove('hidden');

        // Start camera
        await startCamera();

    } catch (error) {
        console.error('Registration error:', error);
        alert('Failed to start registration');
    }
}

async function startCamera() {
    const video = document.getElementById('registration-video');
    const canvas = document.getElementById('registration-canvas');
    const statusText = document.getElementById('capture-status-text');
    const samplesCount = document.getElementById('samples-count');
    const captureMessage = document.getElementById('capture-message');
    const progressBar = document.getElementById('capture-progress-bar');

    try {
        // Request camera access
        statusText.textContent = 'Requesting camera access...';

        videoStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'user', width: 640, height: 480 }
        });

        video.srcObject = videoStream;

        statusText.textContent = 'Camera ready. Position your face in the frame.';

        // Start capture loop
        captureInterval = setInterval(async () => {
            // Capture frame from video
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            const ctx = canvas.getContext('2d');
            ctx.drawImage(video, 0, 0);

            // Convert to base64
            const imageData = canvas.toDataURL('image/jpeg');

            try {
                // Send frame to server
                const response = await fetch('/api/register/capture-frame', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ image: imageData })
                });

                const result = await response.json();

                if (result.success) {
                    if (result.face_detected) {
                        captureMessage.textContent = result.message;
                        progressBar.style.width = `${result.progress}%`;
                        samplesCount.textContent = `Samples: ${result.samples_collected}`;
                        statusText.textContent = 'Face detected! Hold still...';
                    } else {
                        captureMessage.textContent = result.message;
                        progressBar.style.width = '0%';
                        statusText.textContent = 'Looking for face...';
                    }

                    // Check if complete
                    if (result.complete) {
                        clearInterval(captureInterval);
                        captureInterval = null;

                        // Stop camera
                        videoStream.getTracks().forEach(track => track.stop());
                        videoStream = null;

                        // Show completion
                        showRegistrationComplete(result);
                    }
                }

            } catch (error) {
                console.error('Capture error:', error);
            }

        }, 200); // Capture every 200ms

    } catch (error) {
        console.error('Camera error:', error);
        statusText.textContent = 'Failed to access camera. Please grant camera permissions.';
        alert('Camera access denied. Please allow camera access in your browser settings.');
    }
}

function showRegistrationComplete(result) {
    document.getElementById('registration-capture').classList.add('hidden');
    document.getElementById('registration-complete').classList.remove('hidden');

    const message = document.getElementById('completion-message');
    message.textContent = result.message;
}

async function cancelRegistration() {
    if (!confirm('Are you sure you want to cancel registration?')) {
        return;
    }

    try {
        await fetch('/api/register/cancel', { method: 'POST' });
    } catch (error) {
        console.error('Cancel error:', error);
    }

    closeRegistrationModal();
}
