// Transcendence Clock - cache bust 2026-12-29
// Controlled by time.json

async function loadTime() {
    try {
        const response = await fetch('time.json?t=' + Date.now());
        if (!response.ok) {
            throw new Error('Failed to load time.json');
        }
        const data = await response.json();
        setClock(data.minutesToMidnight);

        if (data.lastUpdated) {
            console.log('Last updated:', data.lastUpdated);
        }
        if (data.note) {
            console.log('Note:', data.note);
        }
    } catch (err) {
        console.error('Could not load time.json', err);
        setClock(18); // fallback only if fetch fails
    }
}

function setClock(minutes) {
    minutes = Math.max(0, Math.min(60, Number(minutes) || 18));

    const totalMinutesFromMidnight = 24 * 60 - minutes;
    const hours = Math.floor(totalMinutesFromMidnight / 60) % 24;
    const mins  = totalMinutesFromMidnight % 60;

    const hourAngle   = (hours % 12) * 30 + mins * 0.5;
    const minuteAngle = mins * 6;
    const secondAngle = 0;

    const hourHand   = document.getElementById('hour-hand');
    const minuteHand = document.getElementById('minute-hand');
    const secondHand = document.getElementById('second-hand');

    if (hourHand) {
        hourHand.style.transform = `translateX(-50%) rotate(${hourAngle}deg)`;
    }
    if (minuteHand) {
        minuteHand.style.transform = `translateX(-50%) rotate(${minuteAngle}deg)`;
    }
    if (secondHand) {
        secondHand.style.transform = `translateX(-50%) rotate(${secondAngle}deg)`;
    }

    const displayHours = String(hours).padStart(2, '0');
    const displayMins  = String(mins).padStart(2, '0');

    const timeEl = document.getElementById('symbolic-time');
    if (timeEl) {
        timeEl.textContent = `${displayHours}:${displayMins}`;
    }

    const labelEl = document.getElementById('minutes-label');
    if (labelEl) {
        if (minutes === 0) {
            labelEl.textContent = 'Midnight reached';
        } 