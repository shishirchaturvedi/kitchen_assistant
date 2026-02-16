// Enhanced Dashboard with Animations and Voice

let inactivityTimeout;
const INACTIVITY_LIMIT = 5 * 60 * 1000; // 5 minutes
let isVoiceListening = false;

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
        // Load user stats
        await Promise.all([
            loadTasks(),
            loadPoints(),
            loadLeaderboard(),
            loadBadge()
        ]);

    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

async function loadTasks() {
    const container = document.getElementById('tasks-container');

    try {
        const response = await fetch(`/api/users/${userId}/tasks`);
        const tasks = await response.json();

        if (tasks.length === 0) {
            container.innerHTML = '<p class="loading-spinner">No tasks available</p>';
            return;
        }

        container.innerHTML = tasks.map(task => {
            const isCompleted = task.completed_today && !task.awaiting_approval;
            const isAwaiting = task.awaiting_approval;

            let statusIcon = '';
            let statusClass = '';

            if (isCompleted) {
                statusIcon = '✓';
                statusClass = 'completed';
            } else if (isAwaiting) {
                statusIcon = '⏳';
                statusClass = 'awaiting-approval';
            }

            return `
                <div class="task-item ${statusClass}" onclick="handleTaskClick(${task.id}, ${isCompleted || isAwaiting})">
                    <div class="task-checkbox">${statusIcon}</div>
                    <div class="task-details">
                        <div class="task-title">${task.title}</div>
                        <div class="task-meta">
                            ${task.description || ''}
                            ${task.schedule_time ? `<span>⏰ ${task.schedule_time}</span>` : ''}
                        </div>
                    </div>
                    <div class="task-points">+${task.points}</div>
                </div>
            `;
        }).join('');

    } catch (error) {
        console.error('Error loading tasks:', error);
        container.innerHTML = '<p class="loading-spinner">Error loading tasks</p>';
    }
}

async function handleTaskClick(taskId, isAlreadyCompleted) {
    if (isAlreadyCompleted) {
        return; // Don't allow re-completion
    }

    try {
        const response = await fetch(`/api/tasks/${taskId}/complete`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: userId })
        });

        const result = await response.json();

        if (response.ok) {
            // Get task details for animation
            const taskElement = event.target.closest('.task-item');
            const taskTitle = taskElement.querySelector('.task-title').textContent;
            const taskPoints = taskElement.querySelector('.task-points').textContent;

            // Show completion animation
            showCompletionAnimation(taskTitle, taskPoints);

            // Reload dashboard after animation
            setTimeout(() => {
                loadDashboard();
            }, 2500);

        } else {
            alert(result.error || 'Failed to complete task');
        }

    } catch (error) {
        console.error('Error completing task:', error);
        alert('Failed to complete task');
    }
}

function showCompletionAnimation(taskTitle, points) {
    const overlay = document.getElementById('completion-overlay');
    const textElement = document.getElementById('completion-text');
    const pointsElement = document.getElementById('completion-points');

    textElement.textContent = `${taskTitle} Complete!`;
    pointsElement.textContent = points;

    overlay.classList.remove('hidden');

    // Hide after 2.5 seconds
    setTimeout(() => {
        overlay.classList.add('hidden');
    }, 2500);
}

async function loadPoints() {
    try {
        // Load progress
        const progressResp = await fetch(`/api/users/${userId}/progress`);
        const progress = await progressResp.json();

        document.getElementById('points-today').textContent = progress.points_earned_today;

        // Load week points
        const statsResp = await fetch(`/api/users/${userId}/stats?period=week`);
        const stats = await statsResp.json();

        document.getElementById('points-week').textContent = stats.total_points;

        // Update message based on points
        const totalPoints = parseInt(document.getElementById('total-points').textContent);
        const messageEl = document.getElementById('points-message');

        if (totalPoints === 0) {
            messageEl.textContent = "Let's get started!";
        } else if (totalPoints < 50) {
            messageEl.textContent = "Keep it up!";
        } else if (totalPoints < 100) {
            messageEl.textContent = "You're doing great!";
        } else if (totalPoints < 200) {
            messageEl.textContent = "Amazing work!";
        } else {
            messageEl.textContent = "You're a superstar!";
        }

    } catch (error) {
        console.error('Error loading points:', error);
    }
}

async function loadLeaderboard() {
    const container = document.getElementById('mini-leaderboard-list');

    try {
        const response = await fetch('/api/leaderboard?period=week&limit=5');
        const rankings = await response.json();

        if (rankings.length === 0) {
            container.innerHTML = '<p class="loading-spinner">No rankings yet</p>';
            return;
        }

        container.innerHTML = rankings.map((entry, index) => {
            const isCurrentUser = entry.id === userId;
            const rankClass = index === 0 ? 'rank-1' : index === 1 ? 'rank-2' : index === 2 ? 'rank-3' : '';

            return `
                <div class="leaderboard-rank ${isCurrentUser ? 'current-user' : ''}">
                    <div class="rank-number ${rankClass}">${index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `#${index + 1}`}</div>
                    <div class="rank-name">${entry.display_name}</div>
                    <div class="rank-points">${entry.points} pts</div>
                </div>
            `;
        }).join('');

    } catch (error) {
        console.error('Error loading leaderboard:', error);
        container.innerHTML = '<p class="loading-spinner">Error loading rankings</p>';
    }
}

async function loadBadge() {
    try {
        const totalPoints = parseInt(document.getElementById('total-points').textContent);
        const badgeContainer = document.querySelector('.star-badge');
        const badgeLabel = document.getElementById('badge-label');
        const nextReward = document.querySelector('.next-reward small');

        let badge = 'bronze';
        let label = 'Bronze Star';
        let next = 'Silver Star at 50 points!';

        if (totalPoints >= 200) {
            badge = 'gold';
            label = 'Gold Star';
            next = 'You reached the top!';
        } else if (totalPoints >= 50) {
            badge = 'silver';
            label = 'Silver Star';
            next = 'Gold Star at 200 points!';
        }

        badgeContainer.className = `star-badge ${badge}`;
        badgeLabel.textContent = label;
        nextReward.textContent = `Next: ${next}`;

    } catch (error) {
        console.error('Error loading badge:', error);
    }
}

// Voice Interaction
function toggleVoiceListening() {
    const button = document.querySelector('.voice-button');
    const voiceText = document.querySelector('.voice-text');

    if (isVoiceListening) {
        // Stop listening
        isVoiceListening = false;
        button.classList.remove('listening');
        voiceText.textContent = 'Tap to speak';

        // Stop voice listening via API
        fetch('/api/voice/toggle-listening', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ enable: false })
        });

    } else {
        // Start listening
        isVoiceListening = true;
        button.classList.add('listening');
        voiceText.textContent = 'Listening...';

        // Start voice listening via API
        fetch('/api/voice/toggle-listening', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ enable: true })
        });

        // Simple voice recognition (browser-based for demo)
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const recognition = new SpeechRecognition();

            recognition.lang = 'en-US';
            recognition.continuous = false;
            recognition.interimResults = false;

            recognition.onresult = async (event) => {
                const transcript = event.results[0][0].transcript;
                console.log('Voice command:', transcript);

                // Process voice command
                await processVoiceCommand(transcript);

                isVoiceListening = false;
                button.classList.remove('listening');
                voiceText.textContent = 'Tap to speak';
            };

            recognition.onerror = (event) => {
                console.error('Speech recognition error:', event.error);
                isVoiceListening = false;
                button.classList.remove('listening');
                voiceText.textContent = 'Tap to speak';
            };

            recognition.onend = () => {
                isVoiceListening = false;
                button.classList.remove('listening');
                voiceText.textContent = 'Tap to speak';
            };

            recognition.start();
        } else {
            alert('Voice recognition not supported in this browser. Try Chrome or Edge.');
            isVoiceListening = false;
            button.classList.remove('listening');
            voiceText.textContent = 'Tap to speak';
        }
    }
}

async function processVoiceCommand(command) {
    try {
        const response = await fetch('/api/voice/command', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                command: command,
                user_id: userId
            })
        });

        const result = await response.json();

        if (result.task_completed) {
            // Show completion animation
            showCompletionAnimation(result.task_completed, `+${result.points}`);

            // Reload dashboard
            setTimeout(() => {
                loadDashboard();
            }, 2500);
        } else if (result.navigate_to) {
            // Navigate to page
            if (result.navigate_to === 'home') {
                returnToCamera();
            } else if (result.navigate_to === 'leaderboard') {
                window.location.href = '/leaderboard';
            }
        }

    } catch (error) {
        console.error('Error processing voice command:', error);
    }
}

// AI Chat Functions
async function checkAIStatus() {
    try {
        const response = await fetch('/api/ai/status');
        const status = await response.json();

        const indicator = document.getElementById('ai-status-indicator');
        const statusText = document.getElementById('ai-status-text');

        if (status.available) {
            indicator.classList.add('online');
            indicator.classList.remove('offline');
            statusText.textContent = `AI Online (${status.model})`;
        } else {
            indicator.classList.add('offline');
            indicator.classList.remove('online');
            statusText.textContent = 'AI Offline (local fallback)';
        }

        return status.available;
    } catch (error) {
        console.error('Error checking AI status:', error);
        return false;
    }
}

async function loadAIGreeting() {
    try {
        const response = await fetch('/api/ai/greeting', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: userId })
        });

        const result = await response.json();

        if (result.greeting) {
            document.getElementById('ai-greeting').textContent = result.greeting;
        }
    } catch (error) {
        console.error('Error loading AI greeting:', error);
    }
}

async function sendMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();

    if (!message) return;

    // Clear input
    input.value = '';

    // Add user message to chat
    addMessageToChat(message, 'user');

    // Show typing indicator
    showTypingIndicator();

    try {
        const response = await fetch('/api/ai/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: message,
                user_id: userId
            })
        });

        const result = await response.json();

        // Remove typing indicator
        hideTypingIndicator();

        // Add AI response
        if (result.response) {
            addMessageToChat(result.response, 'ai');
        } else {
            addMessageToChat('Sorry, I encountered an error. Please try again.', 'ai');
        }

    } catch (error) {
        console.error('Error sending message:', error);
        hideTypingIndicator();
        addMessageToChat('Sorry, I could not process your message.', 'ai');
    }
}

function addMessageToChat(text, sender) {
    const messagesContainer = document.getElementById('chat-messages');

    const messageDiv = document.createElement('div');
    messageDiv.className = sender === 'user' ? 'user-message' : 'ai-message';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = sender === 'user' ? 'message-bubble user-bubble' : 'message-bubble ai-bubble';
    bubbleDiv.textContent = text;

    messageDiv.appendChild(bubbleDiv);
    messagesContainer.appendChild(messageDiv);

    // Scroll to bottom
    const chatContainer = document.getElementById('chat-container');
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function showTypingIndicator() {
    const messagesContainer = document.getElementById('chat-messages');

    const typingDiv = document.createElement('div');
    typingDiv.className = 'ai-message';
    typingDiv.id = 'typing-indicator';

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'typing-indicator';
    bubbleDiv.innerHTML = '<div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>';

    typingDiv.appendChild(bubbleDiv);
    messagesContainer.appendChild(typingDiv);

    // Scroll to bottom
    const chatContainer = document.getElementById('chat-container');
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

function handleChatKeypress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    resetInactivityTimer();
    loadDashboard();

    // Check AI status and load greeting
    checkAIStatus();
    loadAIGreeting();

    // Refresh data every 30 seconds
    setInterval(() => {
        loadPoints();
        loadLeaderboard();
    }, 30000);
});
