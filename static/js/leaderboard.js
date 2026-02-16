// Leaderboard View

let currentPeriod = 'week';

function returnToCamera() {
    window.location.href = '/';
}

async function loadLeaderboard(period = 'week') {
    currentPeriod = period;
    const container = document.getElementById('leaderboard-list');

    try {
        const response = await fetch(`/api/leaderboard?period=${period}&limit=20`);
        const rankings = await response.json();

        if (rankings.length === 0) {
            container.innerHTML = '<p class="loading">No data available</p>';
            return;
        }

        container.innerHTML = rankings.map((entry, index) => {
            const rankClass = index === 0 ? 'rank-1' : index === 1 ? 'rank-2' : index === 2 ? 'rank-3' : '';

            return `
                <div class="leaderboard-item ${rankClass}">
                    <div class="rank-badge">
                        ${index === 0 ? '🥇' : index === 1 ? '🥈' : index === 2 ? '🥉' : `#${entry.rank}`}
                    </div>
                    <div class="leaderboard-user">
                        <h3>${entry.display_name}</h3>
                    </div>
                    <div class="leaderboard-points">
                        ${entry.points}
                    </div>
                </div>
            `;
        }).join('');

    } catch (error) {
        console.error('Error loading leaderboard:', error);
        container.innerHTML = '<p class="loading">Error loading leaderboard</p>';
    }
}

function changePeriod(period) {
    // Update active button
    document.querySelectorAll('.period-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');

    // Load new data
    loadLeaderboard(period);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    loadLeaderboard('week');
});

// Auto-refresh every 30 seconds
setInterval(() => {
    loadLeaderboard(currentPeriod);
}, 30000);
