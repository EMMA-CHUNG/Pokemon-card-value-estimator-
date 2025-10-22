// Main application state
let pollInterval = null;

// DOM elements
const uploadSection = document.getElementById('upload-section');
const processingSection = document.getElementById('processing-section');
const resultsSection = document.getElementById('results-section');
const errorSection = document.getElementById('error-section');

const uploadForm = document.getElementById('upload-form');
const progressFill = document.getElementById('progress-fill');
const progressText = document.getElementById('progress-text');
const statusText = document.getElementById('status-text');
const cardsDetected = document.getElementById('cards-detected');

const newAnalysisBtn = document.getElementById('new-analysis-btn');
const tryAgainBtn = document.getElementById('try-again-btn');

// Tab functionality
const tabButtons = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

tabButtons.forEach(button => {
    button.addEventListener('click', () => {
        const tabName = button.dataset.tab;

        // Remove active class from all buttons and contents
        tabButtons.forEach(btn => btn.classList.remove('active'));
        tabContents.forEach(content => content.classList.remove('active'));

        // Add active class to clicked button and corresponding content
        button.classList.add('active');
        document.getElementById(`${tabName}-tab`).classList.add('active');
    });
});

// Form submission
uploadForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const formData = new FormData(uploadForm);

    // Hide upload section, show processing
    uploadSection.classList.add('hidden');
    processingSection.classList.remove('hidden');

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || 'Upload failed');
        }

        // Start polling for status
        startStatusPolling();

    } catch (error) {
        showError(error.message);
    }
});

// Start polling for processing status
function startStatusPolling() {
    pollInterval = setInterval(async () => {
        try {
            const response = await fetch('/status');
            const status = await response.json();

            updateProcessingUI(status);

            // Stop polling when completed or error
            if (status.status === 'completed') {
                stopStatusPolling();
                await loadResults();
            } else if (status.status === 'error') {
                stopStatusPolling();
                showError(status.error || 'Unknown error occurred');
            }

        } catch (error) {
            console.error('Status polling error:', error);
        }
    }, 1000); // Poll every second
}

// Stop status polling
function stopStatusPolling() {
    if (pollInterval) {
        clearInterval(pollInterval);
        pollInterval = null;
    }
}

// Update processing UI
function updateProcessingUI(status) {
    progressFill.style.width = `${status.progress}%`;
    progressText.textContent = `${status.progress}%`;
    cardsDetected.textContent = `Cards Detected: ${status.current_card}`;

    if (status.status === 'processing') {
        statusText.textContent = `Processing frame ${status.progress}%...`;
    }
}

// Load and display results
async function loadResults() {
    try {
        const response = await fetch('/results');
        const data = await response.json();

        if (!response.ok) {
            throw new Error('Failed to load results');
        }

        displayResults(data);

        // Hide processing, show results
        processingSection.classList.add('hidden');
        resultsSection.classList.remove('hidden');

    } catch (error) {
        showError(error.message);
    }
}

// Display results
function displayResults(data) {
    const summary = data.summary;

    // Update summary values
    document.getElementById('total-cards').textContent = summary.total_cards;
    document.getElementById('total-value').textContent = `$${summary.total_value.toFixed(2)}`;
    document.getElementById('average-value').textContent = `$${summary.average_value.toFixed(2)}`;

    // Display most valuable cards
    const valuableCardsContainer = document.getElementById('valuable-cards');
    valuableCardsContainer.innerHTML = '';

    summary.most_valuable.forEach((card, index) => {
        const cardElement = createCardElement(card, index + 1);
        valuableCardsContainer.appendChild(cardElement);
    });

    // Display value by set
    const setsListContainer = document.getElementById('sets-list');
    setsListContainer.innerHTML = '';

    // Sort sets by value
    const sortedSets = Object.entries(summary.value_by_set)
        .sort((a, b) => b[1] - a[1]);

    sortedSets.forEach(([setName, value]) => {
        const setElement = createSetElement(setName, value);
        setsListContainer.appendChild(setElement);
    });

    // Display all cards
    const allCardsContainer = document.getElementById('all-cards');
    allCardsContainer.innerHTML = '';

    data.cards.forEach((card, index) => {
        const cardElement = createCardElement(card, index + 1);
        allCardsContainer.appendChild(cardElement);
    });
}

// Create card element
function createCardElement(card, number) {
    const div = document.createElement('div');
    div.className = 'card-item';

    const info = card.info;
    const value = card.value;

    div.innerHTML = `
        <div class="card-info">
            <div class="card-name">${number}. ${info.name}</div>
            <div class="card-details">
                ${info.set_name} ${info.number ? `#${info.number}` : ''} - ${info.rarity}
            </div>
        </div>
        <div class="card-value">$${value.toFixed(2)}</div>
    `;

    return div;
}

// Create set element
function createSetElement(setName, value) {
    const div = document.createElement('div');
    div.className = 'set-item';

    div.innerHTML = `
        <div class="set-name">${setName}</div>
        <div class="set-value">$${value.toFixed(2)}</div>
    `;

    return div;
}

// Show error
function showError(message) {
    processingSection.classList.add('hidden');
    errorSection.classList.remove('hidden');
    document.getElementById('error-message').textContent = message;
}

// Reset application
async function resetApp() {
    try {
        await fetch('/reset');

        // Reset UI
        uploadSection.classList.remove('hidden');
        processingSection.classList.add('hidden');
        resultsSection.classList.add('hidden');
        errorSection.classList.add('hidden');

        // Reset form
        uploadForm.reset();

        // Reset progress
        progressFill.style.width = '0%';
        progressText.textContent = '0%';
        statusText.textContent = 'Starting...';
        cardsDetected.textContent = 'Cards Detected: 0';

    } catch (error) {
        console.error('Reset error:', error);
    }
}

// Event listeners
newAnalysisBtn.addEventListener('click', resetApp);
tryAgainBtn.addEventListener('click', resetApp);

// Stop polling when page is closed
window.addEventListener('beforeunload', () => {
    stopStatusPolling();
});
