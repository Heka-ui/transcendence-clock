// ============================================
// Transcendence Clock – Symbolic AI Time
// ============================================
// This value will later be set by an agent.
// For now it is the single source of truth.
// Lower number = closer to midnight.
// ============================================

let minutesToMidnight = 18;   // ← Agent will update this later

// --------------------------------------------

function setClock(minutes) {
    // Clamp to sensible range (0–60 for this symbolic clock)
    minutes = Math.max(0, Math.min(60, minutes));

    // Convert minutes-to-midnight into a clock time
    // 0 min  → 00:00 (midnight)
    // 60 min → 23:00
    const totalMinutesFromMidnight = 24 * 60 - minutes;
    const hours = Math.floor(totalMinutesFromMidnight / 60) % 24;
    const mins  = totalMinutesFromMidnight % 60;

    // Calculate hand angles
    const hourAngle   = (hours % 12) * 30 + mins * 0.5;   // 30° per hour
    const minuteAngle = mins * 6;                         // 6° per minute
    const secondAngle = 0;                                // fixed for symbolic time

    document.getElementById('hour-hand').style.transform =
        `translateX(-50%) rotate(${hourAngle}deg)`;

    document.getElementById('minute-hand').style.transform =
        `translateX(-50%) rotate(${minuteAngle}deg)`;

    document.getElementById('second-hand').style.transform =
        `translateX(-50%) rotate(${secondAngle}deg)`;

    // Digital display
    const displayHours = String(hours).padStart(2, '0');
    const displayMins  = String(mins).padStart(2, '0');
    document.getElementById('symbolic-time').textContent = `${displayHours}:${displayMins}`;

    // Label
    const label = minutes === 0
        ? "Midnight reached"
        : minutes === 1
            ? "1 minute to midnight"
            : `${minutes} minutes to midnight`;

    document.getElementById('minutes-label').textContent = label;
}

// Create constellation stars
function createConstellation() {
    const container = document.getElementById('constellation');
    const positions = [
        [18, 22], [25, 28], [32, 34], [28, 42], [22, 48],
        [30, 55], [38, 62], [45, 58], [48, 68], [55, 72],
        [42, 75], [35, 80], [15, 65], [60, 25], [70, 40],
        [12, 45], [80, 55], [65, 15]
    ];

    positions.forEach((pos, i) => {
        const star = document.createElement('div');
        star.className = 'star';
        if (i % 3 === 0) star.classList.add('node');
        if (i === 4) star.classList.add('bright');

        const size = 2 + Math.random() * 2;
        star.style.width  = `${size}px`;
        star.style.height = `${size}px`;
        star.style.top    = `${pos[0]}%`;
        star.style.left   = `${pos[1]}%`;
        star.style.animationDelay = `${Math.random() * 4}s`;

        container.appendChild(star);
    });
}

// Initialize
createConstellation();
setClock(minutesToMidnight);

// Expose for future agent control
window.setMinutesToMidnight = function(value) {
    minutesToMidnight = value;
    setClock(value);
};