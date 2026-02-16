// Recognition View - SSE and Auto-redirect

let eventSource = null;
let recognitionTimeout = null;

// Initialize SSE connection
function initializeSSE() {
    eventSource = new EventSource('/api/recognition/stream');

    eventSource.onopen = () => {
        console.log('SSE connection established');
        updateStatus('connected', 'Connected');
    };

    eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('Recognition event:', data);

        if (data.type === 'recognition' && data.user) {
            handleRecognition(data.user);
        }
    };

    eventSource.onerror = (error) => {
        console.error('SSE error:', error);
        updateStatus('disconnected', 'Connection lost');

        // Retry connection after 5 seconds
        setTimeout(() => {
            eventSource.close();
            initializeSSE();
        }, 5000);
    };
}

// Handle user recognition
function handleRecognition(user) {
    // Clear any existing timeout
    if (recognitionTimeout) {
        clearTimeout(recognitionTimeout);
    }

    // Show welcome overlay
    const overlay = document.getElementById('recognition-overlay');
    const welcomeText = document.getElementById('welcome-text');
    const redirectMessage = document.getElementById('redirect-message');

    welcomeText.textContent = `Welcome back, ${user.display_name}!`;
    redirectMessage.textContent = 'Loading your dashboard...';
    overlay.classList.remove('hidden');

    // Redirect to dashboard after 2 seconds
    recognitionTimeout = setTimeout(() => {
        window.location.href = `/dashboard/${user.id}`;
    }, 2000);
}

// Update connection status
function updateStatus(status, text) {
    const statusDot = document.getElementById('connection-status');
    const statusText = document.getElementById('status-text');

    if (status === 'connected') {
        statusDot.classList.add('connected');
    } else {
        statusDot.classList.remove('connected');
    }

    statusText.textContent = text;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    console.log('Initializing recognition view...');
    initializeSSE();
});

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (eventSource) {
        eventSource.close();
    }
});
