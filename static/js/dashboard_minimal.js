// Minimal Dashboard JavaScript

let inactivityTimeout;
const INACTIVITY_LIMIT = 5 * 60 * 1000; // 5 minutes
let isVoiceListening = false;
let allTasks = [];

// Task categories
const TASK_CATEGORIES = {
    'homework': { color: '#2196F3', label: 'Homework' },
    'sports': { color: '#4CAF50', label: 'Sports' },
    'music': { color: '#9C27B0', label: 'Music' },
    'chores': { color: '#FF9800', label: 'Chores' },
    'other': { color: '#757575', label: 'Other' }
};

function categorizeTask(task) {
    const title = task.title.toLowerCase();
    if (title.includes('homework') || title.includes('math') || title.includes('ixl') || title.includes('english')) {
        return 'homework';
    } else if (title.includes('swim') || title.includes('dance') || title.includes('sport')) {
        return 'sports';
    } else if (title.includes('piano') || title.includes('saxophone') || title.includes('music')) {
        return 'music';
    } else if (title.includes('clean') || title.includes('room') || title.includes('dinner') || title.includes('brush') || title.includes('cook')) {
        return 'chores';
    }
    return 'other';
}

function resetInactivityTimer() {
    clearTimeout(inactivityTimeout);
    inactivityTimeout = setTimeout(() => {
        returnToCamera();
    }, INACTIVITY_LIMIT);
}

function returnToCamera() {
    window.location.href = '/camera';
}

// Track user activity
document.addEventListener('click', resetInactivityTimer);
document.addEventListener('keypress', resetInactivityTimer);

// Load dashboard data
async function loadDashboard() {
    try {
        await Promise.all([
            loadTasks(),
            loadLeaderboard(),
            loadUserRank()
        ]);
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

async function loadTasks() {
    try {
        const response = await fetch(`/api/users/${userId}/tasks`);
        allTasks = await response.json();

        // Update summary counts
        const completed = allTasks.filter(t => t.completed_today && !t.awaiting_approval).length;
        const pending = allTasks.filter(t => !t.completed_today && !t.awaiting_approval).length;

        document.getElementById('completed-count').textContent = completed;
        document.getElementById('pending-count').textContent = pending;
        document.getElementById('total-count').textContent = allTasks.length;

        // Draw pie chart
        drawPieChart(allTasks);

        // Load detailed task list (but hidden)
        loadDetailedTasks(allTasks);

    } catch (error) {
        console.error('Error loading tasks:', error);
    }
}

function drawPieChart(tasks) {
    // Categorize tasks
    const categories = {};
    tasks.forEach(task => {
        const category = categorizeTask(task);
        if (!categories[category]) {
            categories[category] = { completed: 0, total: 0 };
        }
        categories[category].total++;
        if (task.completed_today && !task.awaiting_approval) {
            categories[category].completed++;
        }
    });

    const svg = document.getElementById('task-pie-chart');
    svg.innerHTML = '';

    let startAngle = 0;
    const radius = 80;
    const centerX = 100;
    const centerY = 100;

    const legend = document.getElementById('chart-legend');
    legend.innerHTML = '';

    Object.entries(categories).forEach(([category, data]) => {
        const { completed, total } = data;
        const percentage = (completed / total) * 100;
        const sliceAngle = (total / tasks.length) * 360;

        // Draw pie slice
        const endAngle = startAngle + sliceAngle;
        const x1 = centerX + radius * Math.cos((startAngle * Math.PI) / 180);
        const y1 = centerY + radius * Math.sin((startAngle * Math.PI) / 180);
        const x2 = centerX + radius * Math.cos((endAngle * Math.PI) / 180);
        const y2 = centerY + radius * Math.sin((endAngle * Math.PI) / 180);

        const largeArc = sliceAngle > 180 ? 1 : 0;

        const pathData = [
            `M ${centerX} ${centerY}`,
            `L ${x1} ${y1}`,
            `A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2}`,
            'Z'
        ].join(' ');

        const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        path.setAttribute('d', pathData);
        path.setAttribute('fill', TASK_CATEGORIES[category].color);
        path.setAttribute('opacity', completed === total ? '1' : '0.5');
        path.setAttribute('stroke', 'white');
        path.setAttribute('stroke-width', '2');
        svg.appendChild(path);

        startAngle = endAngle;

        // Add legend item
        const legendItem = document.createElement('div');
        legendItem.className = 'legend-item';
        legendItem.innerHTML = `
            <div class="legend-color" style="background: ${TASK_CATEGORIES[category].color}"></div>
            <div class="legend-label">${TASK_CATEGORIES[category].label}</div>
            <div class="legend-value">${completed}/${total}</div>
        `;
        legend.appendChild(legendItem);
    });
}

function loadDetailedTasks(tasks) {
    const container = document.getElementById('tasks-container');

    if (tasks.length === 0) {
        container.innerHTML = '<p class="loading-spinner">No tasks available</p>';
        return;
    }

    container.innerHTML = tasks.map(task => {
        const isCompleted = task.completed_today && !task.awaiting_approval;
        const isAwaiting = task.awaiting_approval;
        const category = categorizeTask(task);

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
                        <span class="task-category category-${category}">${TASK_CATEGORIES[category].label}</span>
                        ${task.description || ''}
                        ${task.schedule_time ? `<span>⏰ ${task.schedule_time}</span>` : ''}
                    </div>
                </div>
                <div class="task-points">+${task.points}</div>
            </div>
        `;
    }).join('');
}

async function handleTaskClick(taskId, isAlreadyCompleted) {
    if (isAlreadyCompleted) {
        return;
    }

    try {
        const response = await fetch(`/api/tasks/${taskId}/complete`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ user_id: userId })
        });

        const result = await response.json();

        if (response.ok) {
            const taskElement = event.target.closest('.task-item');
            const taskTitle = taskElement.querySelector('.task-title').textContent;
            const taskPoints = taskElement.querySelector('.task-points').textContent;

            showCompletionAnimation(taskTitle, taskPoints);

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

    setTimeout(() => {
        overlay.classList.add('hidden');
    }, 2500);
}

async function loadLeaderboard() {
    const container = document.getElementById('leaderboard-list');

    try {
        const response = await fetch('/api/leaderboard?period=week&limit=5');
        const rankings = await response.json();

        if (rankings.length === 0) {
            container.innerHTML = '<p class="loading-spinner">No rankings yet</p>';
            return;
        }

        container.innerHTML = rankings.map((entry, index) => {
            const isCurrentUser = entry.id === userId;
            let rankDisplay = `#${index + 1}`;

            if (index === 0) rankDisplay = '🥇';
            else if (index === 1) rankDisplay = '🥈';
            else if (index === 2) rankDisplay = '🥉';

            return `
                <div class="leader-item ${isCurrentUser ? 'current-user' : ''}" onclick="switchToUser(${entry.id})" style="cursor: pointer;">
                    <div class="leader-rank rank-${index + 1}">${rankDisplay}</div>
                    <div class="leader-name">${entry.display_name}</div>
                    <div class="leader-points">${entry.points} pts</div>
                </div>
            `;
        }).join('');

    } catch (error) {
        console.error('Error loading leaderboard:', error);
        container.innerHTML = '<p class="loading-spinner">Error loading rankings</p>';
    }
}

function switchToUser(newUserId) {
    // Navigate to the selected user's dashboard
    window.location.href = `/dashboard/${newUserId}`;
}

async function loadUserRank() {
    try {
        const response = await fetch('/api/leaderboard?period=week');
        const rankings = await response.json();

        const userIndex = rankings.findIndex(r => r.id === userId);
        if (userIndex !== -1) {
            const rank = userIndex + 1;
            document.getElementById('user-rank').textContent = `Rank #${rank}`;
        }
    } catch (error) {
        console.error('Error loading user rank:', error);
    }
}

// Toggle functions
function toggleTaskList() {
    const taskList = document.getElementById('task-list-expanded');
    taskList.classList.toggle('hidden');
}

function toggleAIChat() {
    const chatDrawer = document.getElementById('ai-chat-drawer');
    chatDrawer.classList.toggle('hidden');
}

// Voice interaction
function toggleVoiceListening() {
    const button = event.currentTarget;

    if (isVoiceListening) {
        isVoiceListening = false;
        button.style.background = '';
        button.title = 'Voice command';
        return;
    }

    // Start listening
    isVoiceListening = true;
    button.style.background = 'linear-gradient(135deg, #f093fb, #f5576c)';
    button.title = 'Listening... speak now';

    // Check browser support
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        alert('Voice recognition not supported.\n\nPlease use Chrome, Edge, or Safari.');
        isVoiceListening = false;
        button.style.background = '';
        button.title = 'Voice command';
        return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();

    recognition.lang = 'en-US';
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
        console.log('🎤 Voice recognition started');
        button.title = 'Listening... speak now';

        // Show listening indicator
        const indicator = document.getElementById('voice-listening-indicator');
        if (indicator) {
            indicator.classList.remove('hidden');
        }
    };

    recognition.onresult = async (event) => {
        const transcript = event.results[0][0].transcript;
        console.log('🎤 Heard:', transcript);

        button.title = 'Processing...';

        try {
            await processVoiceCommand(transcript);
        } catch (error) {
            console.error('Error processing command:', error);
            alert('Could not process voice command');
        }

        isVoiceListening = false;
        button.style.background = '';
        button.title = 'Voice command';
    };

    recognition.onerror = (event) => {
        console.error('🎤 Voice recognition error:', event.error);

        // Hide listening indicator
        const indicator = document.getElementById('voice-listening-indicator');
        if (indicator) {
            indicator.classList.add('hidden');
        }

        let errorMessage = 'Voice error';
        switch (event.error) {
            case 'no-speech':
                errorMessage = 'No speech detected. Please try again.';
                break;
            case 'audio-capture':
                errorMessage = 'No microphone found. Please check your microphone.';
                break;
            case 'not-allowed':
                errorMessage = 'Microphone permission denied.\n\nPlease allow microphone access in your browser settings.';
                break;
            case 'network':
                errorMessage = 'Network error. Please check your connection.';
                break;
            default:
                errorMessage = `Voice error: ${event.error}`;
        }

        if (event.error !== 'no-speech') {
            alert(errorMessage);
        }

        isVoiceListening = false;
        button.style.background = '';
        button.title = 'Voice command';
    };

    recognition.onend = () => {
        console.log('🎤 Voice recognition ended');
        isVoiceListening = false;
        button.style.background = '';
        button.title = 'Voice command';

        // Hide listening indicator
        const indicator = document.getElementById('voice-listening-indicator');
        if (indicator) {
            indicator.classList.add('hidden');
        }
    };

    try {
        recognition.start();
    } catch (error) {
        console.error('Failed to start recognition:', error);
        alert('Could not start voice recognition.\n\nPlease check microphone permissions.');
        isVoiceListening = false;
        button.style.background = '';
        button.title = 'Voice command';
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
            showCompletionAnimation(result.task_completed, `+${result.points}`);
            setTimeout(() => {
                loadDashboard();
            }, 2500);
        } else if (result.navigate_to === 'home') {
            returnToCamera();
        }
    } catch (error) {
        console.error('Error processing voice command:', error);
    }
}

// AI Chat functions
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
            // Speak the AI greeting aloud
            speakText(result.greeting);
        }
    } catch (error) {
        console.error('Error loading AI greeting:', error);
    }
}

async function sendMessage() {
    const input = document.getElementById('chat-input');
    const message = input.value.trim();

    if (!message) return;

    input.value = '';
    addMessageToChat(message, 'user');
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
        hideTypingIndicator();

        if (result.response) {
            addMessageToChat(result.response, 'ai');
            // Speak the AI response aloud
            speakText(result.response);
        } else {
            addMessageToChat('Sorry, I encountered an error.', 'ai');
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

    const chatContainer = document.getElementById('chat-container');
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function showTypingIndicator() {
    const messagesContainer = document.getElementById('chat-messages');

    const typingDiv = document.createElement('div');
    typingDiv.className = 'ai-message';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = '<div class="message-bubble ai-bubble">...</div>';

    messagesContainer.appendChild(typingDiv);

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

// Speak text using backend TTS
async function speakText(text) {
    try {
        await fetch('/api/voice/speak', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });
    } catch (error) {
        console.error('Error speaking text:', error);
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    resetInactivityTimer();
    loadDashboard();
    checkAIStatus();
    loadAIGreeting();

    // Refresh data every 30 seconds
    setInterval(() => {
        loadDashboard();
    }, 30000);
});
