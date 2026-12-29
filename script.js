// Transcendence Clock - cache bust 2026-12-29-v3
// Controlled by time.json + neuralese side columns

async function loadTime() {
    try {
        const response = await fetch('time.json?t=' + Date.now());
        if (!response.ok) throw new Error('Failed to load time.json');
        const data = await response.json();
        setClock(data.minutesToMidnight);
        if (data.lastUpdated) console.log('Last updated:', data.lastUpdated);
        if (data.note) console.log('Note:', data.note);
    } catch (err) {
        console.error('Could not load time.json', err);
        setClock(18);
    }
}

function setClock(minutes) {
    minutes = Math.max(0, Math.min(60, Number(minutes) || 18));

    const totalMinutesFromMidnight = 24 * 60 - minutes;
    const hours = Math.floor(totalMinutesFromMidnight / 60) % 24;
    const mins  = totalMinutesFromMidnight % 60;

    const hourAngle   = (hours % 12) * 30 + mins * 0.5;
    const minuteAngle = mins * 6;

    const hourHand   = document.getElementById('hour-hand');
    const minuteHand = document.getElementById('minute-hand');
    const secondHand = document.getElementById('second-hand');

    if (hourHand)   hourHand.style.transform   = `translateX(-50%) rotate(${hourAngle}deg)`;
    if (minuteHand) minuteHand.style.transform = `translateX(-50%) rotate(${minuteAngle}deg)`;
    if (secondHand) secondHand.style.transform = `translateX(-50%) rotate(0deg)`;

    const timeEl = document.getElementById('symbolic-time');
    if (timeEl) {
        timeEl.textContent = `${String(hours).padStart(2,'0')}:${String(mins).padStart(2,'0')}`;
    }

    const labelEl = document.getElementById('minutes-label');
    if (labelEl) {
        if (minutes === 0) labelEl.textContent = 'Midnight reached';
        else if (minutes === 1) labelEl.textContent = '1 minute to midnight';
        else labelEl.textContent = `${minutes} minutes to midnight`;
    }
}

function createConstellation() {
    const container = document.getElementById('constellation');
    if (!container) return;

    const positions = [
        [18,22],[25,28],[32,34],[28,42],[22,48],
        [30,55],[38,62],[45,58],[48,68],[55,72],
        [42,75],[35,80],[15,65],[60,25],[70,40],
        [12,45],[80,55],[65,15]
    ];

    positions.forEach((pos, i) => {
        const star = document.createElement('div');
        star.className = 'star';
        if (i % 3 === 0) star.classList.add('node');
        if (i === 4) star.classList.add('bright');
        const size = 2 + Math.random() * 2;
        star.style.width = size + 'px';
        star.style.height = size + 'px';
        star.style.top = pos[0] + '%';
        star.style.left = pos[1] + '%';
        star.style.animationDelay = (Math.random() * 4) + 's';
        container.appendChild(star);
    });
}

// ==================== NEURALESE ====================
const NEURALESE_CHARS = [
    '∂','ψ','λ','Ω','Σ','Δ','θ','φ','ξ','ζ',
    'α','β','γ','δ','ε','η','κ','μ','π','ρ',
    '01','10','11','00','⊢','⊨','⊥','⊤','∀','∃',
    '⊗','⊕','⋅','∘','∞','≈','≠','∈','∉','→',
    '⟨','⟩','⟦','⟧','⇌','≡','≅','∼','∝','∇'
];

function randomNeuraleseLine(length = 9) {
    let line = '';
    for (let i = 0; i < length; i++) {
        line += NEURALESE_CHARS[Math.floor(Math.random() * NEURALESE_CHARS.length)] + ' ';
    }
    return line.trim();
}

function buildNeuraleseColumn(elementId) {
    const el = document.getElementById(elementId);
    if (!el) return;

    const stream = document.createElement('div');
    stream.className = 'neuralese-stream';

    // Create many lines so the loop is seamless
    for (let i = 0; i < 80; i++) {
        const line = document.createElement('div');
        line.textContent = randomNeuraleseLine(8 + Math.floor(Math.random() * 4));
        stream.appendChild(line);
    }

    // Duplicate for seamless scroll
    stream.innerHTML += stream.innerHTML;
    el.appendChild(stream);
}

// Start everything
createConstellation();
buildNeuraleseColumn('neuralese-left');
buildNeuraleseColumn('neuralese-right');
loadTime();

window.refreshClock = loadTime;