/**
 * Academic Assessment System - Frontend Application Logic
 * 
 * This module handles:
 * - Application state management
 * - UI section switching (home -> exam -> results)
 * - API communication with backend
 * - Question rendering and navigation
 * - Results display
 * 
 * Architecture: Single-page application with client-side state
 */

// Application state
const state = {
    examId: null,               // Current exam ID from backend
    questions: [],              // Array of question objects
    currentQuestionIndex: 0,    // Index of current question (0-based)
    userAnswers: {},            // Map of questionId -> answerIndex
    userConfidence: {},         // Map of questionId -> confidence (0-100 percentage)
    pendingConfidence: false,   // Whether waiting for confidence input
    predictedScore: null,       // Exam-level prediction: number of questions predicted correct
    pendingPrediction: false,   // Whether the exam-level prediction panel is open
    topicPredictions: {},       // Pre-exam predictions: unit -> number predicted correct
    pendingTopicPrediction: false, // Whether the topic prediction panel is open
    // Authentication state
    user: null,                 // Current user object (null if not authenticated)
    csrfToken: null            // CSRF token for authenticated requests
};

// API base URL
const API_BASE = '/api';


/**
 * Initialize application on page load.
 * Sets up event listeners for buttons and checks authentication status.
 */
function init() {
    // Authentication: Login form
    document.getElementById('login-form').addEventListener('submit', handleLogin);
    document.getElementById('show-register').addEventListener('click', (e) => {
        e.preventDefault();
        showSection('register-section');
    });
    
    // Authentication: Register form
    document.getElementById('register-form').addEventListener('submit', handleRegister);
    document.getElementById('show-login').addEventListener('click', (e) => {
        e.preventDefault();
        showSection('login-section');
    });
    
    // Home section: Topic picker and start exam button
    document.getElementById('topic-options').addEventListener('change', updateStartButton);
    document.getElementById('start-btn').addEventListener('click', startExam);
    loadTopics();
    
    // Exam section: Navigation buttons
    document.getElementById('next-btn').addEventListener('click', nextQuestion);
    document.getElementById('submit-btn').addEventListener('click', submitExam);
    
    // Results section: New exam button and view history button
    document.getElementById('new-exam-btn').addEventListener('click', resetToHome);
    document.getElementById('view-history-from-results-btn').addEventListener('click', () => {
        showHistory();
    });
    
    // History section: View history and back buttons
    document.getElementById('view-history-link').addEventListener('click', (e) => {
        e.preventDefault();
        showHistory();
    });
    document.getElementById('back-to-home-btn').addEventListener('click', () => {
        showSection('home-section');
    });
    
    // Confidence modal: Slider and confirm button
    const slider = document.getElementById('confidence-slider');
    const valueDisplay = document.getElementById('confidence-value-display');
    
    slider.addEventListener('input', (e) => {
        valueDisplay.textContent = `${e.target.value}%`;
    });
    
    document.getElementById('confirm-confidence-btn').addEventListener('click', () => {
        const confidenceValue = parseInt(slider.value);
        handleConfidence(confidenceValue);
    });
    
    // Prediction panel: Slider and confirm button
    const predictionSlider = document.getElementById('prediction-slider');
    predictionSlider.addEventListener('input', (e) => {
        updatePredictionDisplay(parseInt(e.target.value));
    });
    document.getElementById('confirm-prediction-btn').addEventListener('click', () => {
        handlePrediction(parseInt(predictionSlider.value));
    });
    
    // Topic prediction panel (before the first question)
    document.getElementById('confirm-topic-predictions-btn').addEventListener('click', confirmTopicPredictions);
    
    // Keyboard shortcut: Enter to confirm confidence / prediction
    document.addEventListener('keydown', handleKeyboardShortcut);
    
    // Check authentication status on page load
    checkAuthStatus();
    
    console.log('Application initialized');
}


/**
 * Show a specific section and hide others.
 * 
 * @param {string} sectionId - ID of section to show (home-section, exam-section, results-section)
 */
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show target section
    document.getElementById(sectionId).classList.add('active');
}


/**
 * Load the available topics (units) and render one checkbox per topic.
 * All topics start checked. If topics can't be loaded, the picker shows a
 * note and exams draw from all units (no "units" sent to the API).
 */
async function loadTopics() {
    const container = document.getElementById('topic-options');
    try {
        const response = await fetch(`${API_BASE}/exams/topics`, { credentials: 'include' });
        if (!response.ok) throw new Error(response.statusText);
        const data = await response.json();
        const topics = data.topics || [];
        if (topics.length === 0) throw new Error('No topics available');
        
        container.innerHTML = '';
        topics.forEach(topic => {
            const label = document.createElement('label');
            label.className = 'topic-option';
            
            const checkbox = document.createElement('input');
            checkbox.type = 'checkbox';
            checkbox.value = topic.unit;
            checkbox.checked = true;
            
            const name = document.createElement('span');
            name.className = 'topic-name';
            name.textContent = `Unit ${topic.unit}: ${topic.unit_name}`;
            
            const count = document.createElement('span');
            count.className = 'topic-count';
            count.textContent = `${topic.count} question${topic.count === 1 ? '' : 's'}`;
            
            label.append(checkbox, name, count);
            container.appendChild(label);
        });
    } catch (error) {
        console.error('Error loading topics:', error);
        container.innerHTML = '<span class="topic-status">Topics unavailable. Questions will come from all units.</span>';
    }
    updateStartButton();
}


/**
 * Units checked in the topic picker, or null if the picker has no topics
 * (in which case the API uses all units).
 */
function getSelectedUnits() {
    const boxes = document.querySelectorAll('#topic-options input[type="checkbox"]');
    if (boxes.length === 0) return null;
    return Array.from(boxes).filter(box => box.checked).map(box => box.value);
}


/**
 * Enable the start button only when at least one topic is selected.
 */
function updateStartButton() {
    const units = getSelectedUnits();
    const noneSelected = units !== null && units.length === 0;
    const startBtn = document.getElementById('start-btn');
    startBtn.disabled = noneSelected;
    startBtn.textContent = 'Start Exam';
    document.getElementById('topic-hint').hidden = !noneSelected;
}


/**
 * Start a new exam by calling the API and loading questions.
 * Transitions from home to exam section.
 */
async function startExam() {
    const startBtn = document.getElementById('start-btn');
    startBtn.disabled = true;
    startBtn.textContent = 'Loading...';
    
    // Get selected number of questions and topics
    const numQuestions = parseInt(document.getElementById('num-questions').value);
    const units = getSelectedUnits();
    const requestBody = { num_questions: numQuestions };
    if (units !== null) requestBody.units = units;
    
    try {
        // Call API to start exam
        const response = await fetch(`${API_BASE}/exams/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',  // Include cookies for authentication
            body: JSON.stringify(requestBody)
        });
        
        if (!response.ok) {
            // Try to get detailed error message from response
            let errorDetail = response.statusText;
            try {
                const errorData = await response.json();
                errorDetail = errorData.detail || errorData.message || response.statusText;
                // FastAPI validation errors (422) return a list of error objects
                if (Array.isArray(errorDetail)) {
                    errorDetail = errorDetail.map(d => d.msg).join('; ');
                }
            } catch (e) {
                // If response is not JSON, use status text
            }
            throw new Error(`Failed to start exam: ${errorDetail}`);
        }
        
        const data = await response.json();
        
        // Update state
        state.examId = data.exam_id;
        state.questions = data.questions;
        state.currentQuestionIndex = 0;
        state.userAnswers = {};
        state.userConfidence = {};
        state.pendingConfidence = false;
        state.predictedScore = null;
        state.topicPredictions = {};
        hidePredictionPanel();
        
        // Ask for per-topic predictions before the first question
        showSection('exam-section');
        showTopicPredictionPanel();
        
    } catch (error) {
        console.error('Error starting exam:', error);
        alert(`Failed to start exam: ${error.message}\n\nCheck browser console (F12) for details.`);
        updateStartButton();
    }
}


/**
 * Group the exam's questions by topic (unit), keeping units in numeric order.
 * 
 * @returns {Array<{unit: string, unit_name: string, count: number}>}
 */
function getExamTopics() {
    const topics = new Map();
    state.questions.forEach(q => {
        const unit = q.unit != null ? String(q.unit) : '';
        if (!topics.has(unit)) {
            topics.set(unit, { unit, unit_name: q.unit_name || 'Uncategorized', count: 0 });
        }
        topics.get(unit).count += 1;
    });
    return [...topics.values()].sort((a, b) => {
        const an = /^\d+$/.test(a.unit), bn = /^\d+$/.test(b.unit);
        if (an && bn) return parseInt(a.unit) - parseInt(b.unit);
        if (an !== bn) return an ? -1 : 1;
        return a.unit.localeCompare(b.unit);
    });
}


/**
 * Show the topic prediction panel: one slider per topic in the exam
 * ("How many of these N will you get right?"). The question view stays
 * hidden until the predictions are saved.
 */
function showTopicPredictionPanel() {
    const list = document.getElementById('topic-prediction-list');
    list.innerHTML = '';
    
    getExamTopics().forEach(topic => {
        const initial = state.topicPredictions[topic.unit] ?? Math.ceil(topic.count / 2);
        const sliderId = `topic-prediction-${topic.unit || 'none'}`;
        
        const row = document.createElement('div');
        row.className = 'topic-prediction-row';
        
        const label = document.createElement('label');
        label.className = 'topic-prediction-label';
        label.htmlFor = sliderId;
        const name = document.createElement('span');
        name.className = 'topic-prediction-name';
        name.textContent = topic.unit ? `Unit ${topic.unit}: ${topic.unit_name}` : topic.unit_name;
        const count = document.createElement('span');
        count.className = 'topic-prediction-count';
        count.textContent = `${topic.count} question${topic.count === 1 ? '' : 's'}`;
        label.append(name, count);
        
        const slider = document.createElement('input');
        slider.type = 'range';
        slider.id = sliderId;
        slider.className = 'topic-prediction-slider';
        slider.min = 0;
        slider.max = topic.count;
        slider.step = 1;
        slider.value = initial;
        slider.dataset.unit = topic.unit;
        
        const value = document.createElement('span');
        value.className = 'topic-prediction-value';
        value.setAttribute('aria-live', 'polite');
        const updateValue = () => {
            const v = parseInt(slider.value);
            value.textContent = `${v} of ${topic.count} (${Math.round(v / topic.count * 100)}%)`;
        };
        slider.addEventListener('input', updateValue);
        updateValue();
        
        row.append(label, slider, value);
        list.appendChild(row);
    });
    
    const confirmBtn = document.getElementById('confirm-topic-predictions-btn');
    confirmBtn.disabled = false;
    confirmBtn.textContent = 'Start questions';
    
    document.getElementById('question-header').style.display = 'none';
    document.getElementById('question-content').style.display = 'none';
    document.getElementById('exam-actions').style.display = 'none';
    document.getElementById('error-message').style.display = 'none';
    document.getElementById('topic-prediction-panel').style.display = 'block';
    state.pendingTopicPrediction = true;
    
    const firstSlider = list.querySelector('input');
    if (firstSlider) firstSlider.focus();
}


/**
 * Hide the topic prediction panel and restore the question view.
 */
function hideTopicPredictionPanel() {
    document.getElementById('topic-prediction-panel').style.display = 'none';
    document.getElementById('question-header').style.display = '';
    document.getElementById('question-content').style.display = '';
    document.getElementById('exam-actions').style.display = '';
    state.pendingTopicPrediction = false;
}


/**
 * Save the topic predictions to the API, then show the first question.
 * On failure the panel stays open so the student can retry.
 */
async function confirmTopicPredictions() {
    if (!state.pendingTopicPrediction) {
        return;
    }
    state.pendingTopicPrediction = false;  // Prevent double submission
    
    const confirmBtn = document.getElementById('confirm-topic-predictions-btn');
    confirmBtn.disabled = true;
    confirmBtn.textContent = 'Saving...';
    
    const predictions = {};
    document.querySelectorAll('#topic-prediction-list .topic-prediction-slider').forEach(slider => {
        predictions[slider.dataset.unit] = parseInt(slider.value);
    });
    
    try {
        const response = await fetch(`${API_BASE}/exams/${state.examId}/topic-predictions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ predictions })
        });
        if (!response.ok) {
            let detail = response.statusText;
            try {
                const errorData = await response.json();
                detail = Array.isArray(errorData.detail)
                    ? errorData.detail.map(d => d.msg).join('; ')
                    : (errorData.detail || detail);
            } catch (e) {
                // Response is not JSON; keep status text
            }
            throw new Error(detail);
        }
        
        state.topicPredictions = predictions;
        hideTopicPredictionPanel();
        renderQuestion();
    } catch (error) {
        console.error('Error saving topic predictions:', error);
        showError(`Couldn't save your predictions (${error.message}). Please try again.`);
        confirmBtn.disabled = false;
        confirmBtn.textContent = 'Start questions';
        state.pendingTopicPrediction = true;
    }
}


/**
 * Render the current question in the exam section.
 * Updates question text, options, counter, and unit information.
 */
function renderQuestion() {
    const question = state.questions[state.currentQuestionIndex];
    const totalQuestions = state.questions.length;
    const questionNumber = state.currentQuestionIndex + 1;
    
    // Update question counter with unit information
    const unitInfo = question.unit ? ` (Unit ${question.unit})` : '';
    document.getElementById('question-counter').textContent = 
        `Question ${questionNumber} of ${totalQuestions}${unitInfo}`;
    
    // Presentation only: reflect the existing question position.
    document.getElementById('question-progress').max = totalQuestions;
    document.getElementById('question-progress').value = questionNumber;

    // Update question text
    document.getElementById('question-text').innerHTML = question.question_text;
    
    // Render options
    const optionsContainer = document.getElementById('options-container');
    optionsContainer.innerHTML = '';
    
    question.options.forEach((option, index) => {
        const optionDiv = document.createElement('div');
        optionDiv.className = 'option';
        
        // Check if this option was previously selected
        const isSelected = state.userAnswers[question.id] === index;
        if (isSelected) {
            optionDiv.classList.add('selected');
        }
        
        // Create radio button
        const radio = document.createElement('input');
        radio.type = 'radio';
        radio.name = 'answer';
        radio.value = index;
        radio.id = `option-${index}`;
        radio.checked = isSelected;
        
        // Create label
        const label = document.createElement('label');
        label.htmlFor = `option-${index}`;
        label.innerHTML = option;
        
        // Add event listener for selection
        optionDiv.addEventListener('click', () => selectOption(index));
        
        optionDiv.appendChild(radio);
        optionDiv.appendChild(label);
        optionsContainer.appendChild(optionDiv);
    });
    
    // Update button visibility
    const nextBtn = document.getElementById('next-btn');
    const submitBtn = document.getElementById('submit-btn');
    
    if (state.currentQuestionIndex === totalQuestions - 1) {
        // Last question: Show submit button
        nextBtn.style.display = 'none';
        submitBtn.style.display = 'inline-block';
    } else {
        // Not last question: Show next button
        nextBtn.style.display = 'inline-block';
        submitBtn.style.display = 'none';
    }
    
    // Hide error message
    document.getElementById('error-message').style.display = 'none';
    
    // Render math with MathJax
    if (window.MathJax) {
        MathJax.typesetPromise([document.getElementById('question-text'), optionsContainer])
            .catch((err) => console.error('MathJax rendering error:', err));
    }
}


/**
 * Handle option selection.
 * Updates visual state and saves answer.
 * If confidence not yet recorded, shows confidence modal.
 * 
 * @param {number} optionIndex - Index of selected option (0-3)
 */
function selectOption(optionIndex) {
    const question = state.questions[state.currentQuestionIndex];
    
    // Save answer to state
    state.userAnswers[question.id] = optionIndex;
    
    // Update visual state
    document.querySelectorAll('.option').forEach((opt, idx) => {
        if (idx === optionIndex) {
            opt.classList.add('selected');
            opt.querySelector('input[type="radio"]').checked = true;
        } else {
            opt.classList.remove('selected');
        }
    });
    
    // Show confidence modal if not already answered
    if (state.userConfidence[question.id] === undefined) {
        showConfidenceModal(optionIndex);
    }
}


/**
 * Navigate to the next question.
 * Validates that an answer and confidence are selected.
 */
function nextQuestion() {
    const question = state.questions[state.currentQuestionIndex];
    
    // Validate that an answer is selected
    if (state.userAnswers[question.id] === undefined) {
        showError('Please select an answer before continuing.');
        return;
    }
    
    // Validate that confidence is recorded
    if (state.userConfidence[question.id] === undefined) {
        showError('Please indicate your confidence level before continuing.');
        return;
    }
    
    // Move to next question
    state.currentQuestionIndex++;
    renderQuestion();
}


/**
 * Validate the final answer, then ask for an exam-level score prediction.
 * The actual submission happens in sendSubmission() once the prediction is confirmed.
 */
function submitExam() {
    const question = state.questions[state.currentQuestionIndex];
    
    // Validate that last answer is selected
    if (state.userAnswers[question.id] === undefined) {
        showError('Please select an answer before submitting.');
        return;
    }
    
    // Validate that confidence is recorded
    if (state.userConfidence[question.id] === undefined) {
        showError('Please indicate your confidence level before submitting.');
        return;
    }
    
    showPredictionPanel();
}


/**
 * Show the exam-level prediction panel ("How many did you get right?").
 * Hides the question and navigation while the student makes their prediction.
 */
function showPredictionPanel() {
    const total = state.questions.length;
    const initial = state.predictedScore !== null ? state.predictedScore : Math.ceil(total / 2);
    
    const slider = document.getElementById('prediction-slider');
    slider.max = total;
    slider.value = initial;
    document.getElementById('prediction-max-label').textContent = total;
    document.getElementById('prediction-subtext').textContent =
        `You answered ${total} question${total === 1 ? '' : 's'}. Predict your score before you see it.`;
    updatePredictionDisplay(initial);
    
    const confirmBtn = document.getElementById('confirm-prediction-btn');
    confirmBtn.disabled = false;
    confirmBtn.textContent = 'Submit Exam';
    
    document.getElementById('question-content').style.display = 'none';
    document.getElementById('exam-actions').style.display = 'none';
    document.getElementById('error-message').style.display = 'none';
    document.getElementById('prediction-panel').style.display = 'block';
    state.pendingPrediction = true;
    slider.focus();
}


/**
 * Hide the prediction panel and restore the question view.
 */
function hidePredictionPanel() {
    document.getElementById('prediction-panel').style.display = 'none';
    document.getElementById('question-content').style.display = '';
    document.getElementById('exam-actions').style.display = '';
    state.pendingPrediction = false;
}


/**
 * Update the live prediction readout, e.g. "3 of 5 (60%)".
 * 
 * @param {number} value - Predicted number of correct answers
 */
function updatePredictionDisplay(value) {
    const total = state.questions.length;
    const pct = total > 0 ? Math.round(value / total * 100) : 0;
    document.getElementById('prediction-value-display').textContent = `${value} of ${total} (${pct}%)`;
}


/**
 * Record the exam-level prediction and submit the exam.
 * 
 * @param {number} predicted - Predicted number of correct answers (0..total)
 */
function handlePrediction(predicted) {
    if (!state.pendingPrediction) {
        return;
    }
    state.predictedScore = predicted;
    sendSubmission();
}


/**
 * Submit exam answers, confidence, and the exam-level prediction to the API and show results.
 */
async function sendSubmission() {
    const confirmBtn = document.getElementById('confirm-prediction-btn');
    confirmBtn.disabled = true;
    confirmBtn.textContent = 'Submitting...';
    state.pendingPrediction = false;
    
    try {
        // Convert numeric keys to strings for JSON
        const answersForAPI = {};
        const confidenceForAPI = {};
        for (const [qId, answerIdx] of Object.entries(state.userAnswers)) {
            answersForAPI[qId.toString()] = answerIdx;
        }
        for (const [qId, conf] of Object.entries(state.userConfidence)) {
            confidenceForAPI[qId.toString()] = conf;
        }
        
        // Call API to submit exam
        const response = await fetch(`${API_BASE}/exams/${state.examId}/submit`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ 
                answers: answersForAPI,
                confidence: confidenceForAPI,
                predicted_score: state.predictedScore
            })
        });
        
        if (!response.ok) {
            throw new Error(`Failed to submit exam: ${response.statusText}`);
        }
        
        const results = await response.json();
        
        // Show results
        hidePredictionPanel();
        showSection('results-section');
        renderResults(results);
        
        // Update auth status to show/hide history button
        updateAuthStatus();
        
    } catch (error) {
        console.error('Error submitting exam:', error);
        // Keep the prediction panel open so the student can retry
        showError('Failed to submit exam. Please try again.');
        confirmBtn.disabled = false;
        confirmBtn.textContent = 'Submit Exam';
        state.pendingPrediction = true;
    }
}


/**
 * Render exam results in the results section.
 * Groups questions by unit for better organization.
 * Displays Brier Score, Bias Score, and calibration indicators.
 * 
 * @param {Object} data - Results data from API
 * @param {number} data.score - Number of correct answers
 * @param {number} data.total - Total number of questions
 * @param {number} data.percentage - Score percentage
 * @param {number} data.brier_score - Calibration metric (0=perfect, 1=worst)
 * @param {number} data.bias_score - Bias metric (-1 to 1, negative=underconfident, positive=overconfident)
 * @param {Array} data.results - Array of result objects
 */
function renderResults(data) {
    // Render score summary with Brier Score
    const scoreSummary = document.getElementById('score-summary');
    
    // Build confidence vs performance comparison section HTML
    let comparisonSectionHTML = '';
    if (data.average_confidence !== null && data.average_confidence !== undefined && 
        data.percentage !== null && data.percentage !== undefined) {
        
        const avgConfidence = parseFloat(data.average_confidence);
        const accuracy = parseFloat(data.percentage);
        const difference = avgConfidence - accuracy;
        
        // Determine calibration state
        let differenceClass = '';
        let differenceLabel = '';
        let differenceIcon = '';
        
        if (Math.abs(difference) <= 5) {
            differenceClass = 'well-calibrated';
            differenceLabel = 'Well-calibrated on average ✓';
            differenceIcon = '⚖️';
        } else if (difference > 5) {
            differenceClass = 'overconfident';
            differenceLabel = 'Overconfidence';
            differenceIcon = '📈';
        } else {
            differenceClass = 'underconfident';
            differenceLabel = 'Underconfidence';
            differenceIcon = '📉';
        }
        
        comparisonSectionHTML = `
            <div class="calibration-comparison">
                <h3>Confidence vs. Performance</h3>
                
                <div class="comparison-bar-container">
                    <div class="comparison-label">
                        <span class="comparison-label-text">Average Confidence</span>
                        <span class="comparison-label-value" style="color: #174d3c;">${avgConfidence.toFixed(1)}%</span>
                    </div>
                    <div class="comparison-bar-background">
                        <div class="comparison-bar-fill comparison-bar-confidence" style="width: ${avgConfidence}%;"></div>
                    </div>
                </div>
                
                <div class="comparison-bar-container">
                    <div class="comparison-label">
                        <span class="comparison-label-text">Actual Accuracy</span>
                        <span class="comparison-label-value" style="color: #236443;">${accuracy.toFixed(1)}%</span>
                    </div>
                    <div class="comparison-bar-background">
                        <div class="comparison-bar-fill comparison-bar-accuracy" style="width: ${accuracy}%;"></div>
                    </div>
                </div>
                
                <div class="comparison-difference ${differenceClass}">
                    <div class="comparison-difference-label">Difference</div>
                    <div class="comparison-difference-value">
                        ${difference >= 0 ? '+' : ''}${difference.toFixed(1)} percentage points
                    </div>
                    <div class="comparison-difference-interpretation">
                        ${differenceIcon} ${differenceLabel}
                    </div>
                </div>
            </div>
        `;
    }
    
    // Build exam-level prediction vs actual section HTML
    let predictionSectionHTML = '';
    if (data.predicted_score !== null && data.predicted_score !== undefined) {
        const predicted = data.predicted_score;
        const predictedPct = data.total > 0 ? predicted / data.total * 100 : 0;
        const actualPct = parseFloat(data.percentage);
        const error = data.prediction_error !== null && data.prediction_error !== undefined
            ? data.prediction_error
            : predicted - data.score;
        
        let predictionClass = 'well-calibrated';
        let predictionLabel = 'Spot on ✓';
        let predictionIcon = '🎯';
        if (error > 0) {
            predictionClass = 'overconfident';
            predictionLabel = `Overestimated by ${error} question${error === 1 ? '' : 's'}`;
            predictionIcon = '📈';
        } else if (error < 0) {
            predictionClass = 'underconfident';
            predictionLabel = `Underestimated by ${-error} question${error === -1 ? '' : 's'}`;
            predictionIcon = '📉';
        }
        
        predictionSectionHTML = `
            <div class="calibration-comparison prediction-comparison">
                <h3>Your Prediction vs. Actual Score</h3>
                
                <div class="comparison-bar-container">
                    <div class="comparison-label">
                        <span class="comparison-label-text">Predicted Score</span>
                        <span class="comparison-label-value" style="color: #174d3c;">${predicted} / ${data.total} (${predictedPct.toFixed(0)}%)</span>
                    </div>
                    <div class="comparison-bar-background">
                        <div class="comparison-bar-fill comparison-bar-confidence" style="width: ${predictedPct}%;"></div>
                    </div>
                </div>
                
                <div class="comparison-bar-container">
                    <div class="comparison-label">
                        <span class="comparison-label-text">Actual Score</span>
                        <span class="comparison-label-value" style="color: #236443;">${data.score} / ${data.total} (${actualPct.toFixed(0)}%)</span>
                    </div>
                    <div class="comparison-bar-background">
                        <div class="comparison-bar-fill comparison-bar-accuracy" style="width: ${actualPct}%;"></div>
                    </div>
                </div>
                
                <div class="comparison-difference ${predictionClass}">
                    <div class="comparison-difference-label">Difference</div>
                    <div class="comparison-difference-value">
                        ${error > 0 ? '+' : ''}${error} question${Math.abs(error) === 1 ? '' : 's'}
                    </div>
                    <div class="comparison-difference-interpretation">
                        ${predictionIcon} ${predictionLabel}
                    </div>
                </div>
            </div>
        `;
    }
    
    // Per-topic predictions are shown inside each topic's dropdown below
    const topicPredictionsByUnit = {};
    (data.topic_predictions || []).forEach(topic => {
        topicPredictionsByUnit[String(topic.unit || 0)] = topic;
    });
    
    // Build calibration section HTML
    let calibrationSectionHTML = '';
    
    // Average Confidence
    let averageConfidenceHTML = '';
    if (data.average_confidence !== null && data.average_confidence !== undefined) {
        averageConfidenceHTML = `
            <div style="margin-bottom: 20px;">
                <div style="font-size: 0.9rem; color: #58665b; margin-bottom: 5px;">Average Confidence</div>
                <div style="font-size: 2rem; font-weight: bold; color: #174d3c;">${data.average_confidence.toFixed(1)}%</div>
            </div>
        `;
    }
    
    // Brier Score
    let brierScoreHTML = '';
    if (data.brier_score !== null && data.brier_score !== undefined) {
        // Determine calibration quality
        let calibrationLabel = '';
        let calibrationColor = '';
        if (data.brier_score <= 0.20) {
            calibrationLabel = 'Excellent calibration ✓';
            calibrationColor = '#236443';
        } else if (data.brier_score <= 0.40) {
            calibrationLabel = 'Good calibration ✓';
            calibrationColor = '#174d3c';
        } else if (data.brier_score <= 0.60) {
            calibrationLabel = 'Poor calibration';
            calibrationColor = '#895219';
        } else {
            calibrationLabel = 'Very poor calibration';
            calibrationColor = '#a52b2b';
        }
        
        brierScoreHTML = `
            <div style="margin-bottom: 20px;">
                <div style="font-size: 0.9rem; color: #58665b; margin-bottom: 5px;">Brier Score</div>
                <div style="font-size: 2rem; font-weight: bold; color: #174d3c;">${data.brier_score.toFixed(3)}</div>
                <div style="font-size: 1rem; color: ${calibrationColor}; margin-top: 5px;">${calibrationLabel}</div>
            </div>
        `;
    }
    
    // Bias Score
    let biasScoreHTML = '';
    if (data.bias_score !== null && data.bias_score !== undefined) {
        // Determine bias interpretation
        let biasLabel = '';
        let biasColor = '';
        let biasIcon = '';
        let biasExplanation = '';
        
        if (Math.abs(data.bias_score) <= 0.10) {
            biasLabel = 'Well-calibrated ✓';
            biasColor = '#236443';
            biasIcon = '⚖️';
            biasExplanation = 'Your confidence matches your performance';
        } else if (data.bias_score > 0.10) {
            if (data.bias_score <= 0.30) {
                biasLabel = 'Slightly overconfident';
                biasColor = '#895219';
            } else {
                biasLabel = 'Overconfident';
                biasColor = '#a52b2b';
            }
            biasIcon = '📈';
            biasExplanation = 'You tend to be confident even when incorrect';
        } else {  // bias_score < -0.10
            if (data.bias_score >= -0.30) {
                biasLabel = 'Slightly underconfident';
                biasColor = '#174d3c';
            } else {
                biasLabel = 'Underconfident';
                biasColor = '#58665b';
            }
            biasIcon = '📉';
            biasExplanation = 'You tend to lack confidence even when correct';
        }
        
        biasScoreHTML = `
            <div>
                <div style="font-size: 0.9rem; color: #58665b; margin-bottom: 5px;">
                    ${biasIcon} Bias Score
                </div>
                <div style="font-size: 2rem; font-weight: bold; color: #174d3c;">
                    ${data.bias_score >= 0 ? '+' : ''}${data.bias_score.toFixed(3)}
                </div>
                <div style="font-size: 1rem; color: ${biasColor}; margin-top: 5px;">
                    ${biasLabel}
                </div>
                <div style="font-size: 0.85rem; color: #526055; margin-top: 10px;">
                    ${biasExplanation}
                </div>
            </div>
        `;
    }
    
    // Combine all under Calibration header if any exist
    if (averageConfidenceHTML || brierScoreHTML || biasScoreHTML) {
        calibrationSectionHTML = `
            <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid #b7bdb0;">
                <h3 style="font-size: 1.2rem; color: #24312d; margin-bottom: 15px;">Calibration</h3>
                ${averageConfidenceHTML}
                ${brierScoreHTML}
                ${biasScoreHTML}
            </div>
        `;
    }
    
    scoreSummary.innerHTML = `
        <div>
            <h3 style="font-size: 1.2rem; color: #24312d; margin-bottom: 15px;">Accuracy</h3>
            <div class="score">${data.score} / ${data.total}</div>
            <div class="percentage">${data.percentage}%</div>
        </div>
        ${predictionSectionHTML}
        ${comparisonSectionHTML}
        ${calibrationSectionHTML}
    `;
    
    // Group results by unit
    const resultsByUnit = {};
    data.results.forEach((result, index) => {
        const question = state.questions.find(q => q.id === result.question_id);
        const unit = result.unit || (question && question.unit) || 0;
        const unitName = result.unit_name || (question && question.unit_name) || 'Uncategorized';
        
        if (!resultsByUnit[unit]) {
            resultsByUnit[unit] = {
                unitName: unitName,
                results: []
            };
        }
        
        resultsByUnit[unit].results.push({
            ...result,
            originalIndex: index,
            unit: unit,
            unitName: unitName
        });
    });
    
    // Sort units by number
    const sortedUnits = Object.keys(resultsByUnit).sort((a, b) => parseInt(a) - parseInt(b));
    
    // Render results grouped by unit
    const resultsDetails = document.getElementById('results-details');
    let htmlContent = '';
    
    sortedUnits.forEach(unit => {
        const unitData = resultsByUnit[unit];
        const unitResults = unitData.results;
        const unitCorrect = unitResults.filter(r => r.is_correct).length;
        const unitTotal = unitResults.length;
        
        // Calculate unit-specific confidence vs performance
        let unitComparisonHTML = '';
        const resultsWithConfidence = unitResults.filter(r => r.confidence !== null && r.confidence !== undefined);
        
        if (resultsWithConfidence.length > 0) {
            // Calculate unit average confidence
            const unitConfidenceSum = resultsWithConfidence.reduce((sum, r) => sum + r.confidence, 0);
            const unitAvgConfidence = unitConfidenceSum / resultsWithConfidence.length;
            
            // Calculate unit accuracy
            const unitAccuracy = (unitCorrect / unitTotal) * 100;
            
            // Calculate difference
            const unitDifference = unitAvgConfidence - unitAccuracy;
            
            // Determine calibration state
            let unitDiffClass = '';
            let unitDiffLabel = '';
            let unitDiffIcon = '';
            
            if (Math.abs(unitDifference) <= 5) {
                unitDiffClass = 'well-calibrated';
                unitDiffLabel = 'Well-calibrated ✓';
                unitDiffIcon = '⚖️';
            } else if (unitDifference > 5) {
                unitDiffClass = 'overconfident';
                unitDiffLabel = 'Overconfidence';
                unitDiffIcon = '📈';
            } else {
                unitDiffClass = 'underconfident';
                unitDiffLabel = 'Underconfidence';
                unitDiffIcon = '📉';
            }
            
            unitComparisonHTML = `
                <div class="calibration-comparison" style="margin: 0; border-radius: 0; border-bottom: 1px solid #a5ae9f;">
                    <h4 style="font-size: 1rem; color: #24312d; margin-bottom: 15px; font-weight: 600;">Confidence vs. Performance</h4>
                    
                    <div class="comparison-bar-container">
                        <div class="comparison-label">
                            <span class="comparison-label-text">Average Confidence</span>
                            <span class="comparison-label-value" style="color: #174d3c;">${unitAvgConfidence.toFixed(1)}%</span>
                        </div>
                        <div class="comparison-bar-background">
                            <div class="comparison-bar-fill comparison-bar-confidence" style="width: ${unitAvgConfidence}%;"></div>
                        </div>
                    </div>
                    
                    <div class="comparison-bar-container">
                        <div class="comparison-label">
                            <span class="comparison-label-text">Actual Accuracy</span>
                            <span class="comparison-label-value" style="color: #236443;">${unitAccuracy.toFixed(1)}%</span>
                        </div>
                        <div class="comparison-bar-background">
                            <div class="comparison-bar-fill comparison-bar-accuracy" style="width: ${unitAccuracy}%;"></div>
                        </div>
                    </div>
                    
                    <div class="comparison-difference ${unitDiffClass}">
                        <div class="comparison-difference-label">Difference</div>
                        <div class="comparison-difference-value" style="font-size: 1.3rem;">
                            ${unitDifference >= 0 ? '+' : ''}${unitDifference.toFixed(1)} percentage points
                        </div>
                        <div class="comparison-difference-interpretation" style="font-size: 0.9rem;">
                            ${unitDiffIcon} ${unitDiffLabel}
                        </div>
                    </div>
                </div>
            `;
        }
        
        const unitPct = unitTotal > 0 ? Math.round(unitCorrect / unitTotal * 100) : 0;
        const unitTitle = unit !== '0' ? `Unit ${unit}: ${unitData.unitName}` : unitData.unitName;
        const topicPredictionHTML = buildTopicPredictionBlock(topicPredictionsByUnit[unit]);
        
        // Collapsed by default: the summary row shows only topic accuracy
        htmlContent += `
            <details class="unit-section">
                <summary class="unit-header">
                    <h3>${escapeHtml(unitTitle)}</h3>
                    <span class="unit-score">${unitCorrect} / ${unitTotal} correct · ${unitPct}%</span>
                    <span class="unit-chevron" aria-hidden="true">▾</span>
                </summary>
                <div class="unit-details">
                ${topicPredictionHTML}
                ${unitComparisonHTML}
                
                <div class="questions-container">
        `;
        
        unitResults.forEach((result) => {
            const questionNum = result.originalIndex + 1;
            const resultClass = result.is_correct ? 'result-correct' : 'result-incorrect';
            const resultIcon = result.is_correct ? '✓' : '✗';
            const resultText = result.is_correct ? 'Correct' : 'Incorrect';
            
            // Determine header text (use review.title if available, otherwise a default)
            let headerText = `Question ${questionNum}`;
            if (result.review && result.review.title) {
                headerText = `Q${questionNum}: ${result.review.title}`;
            }
            
            // Confidence display
            let confidenceText = 'N/A';
            let confidenceColor = '#58665b';
            if (result.confidence !== null && result.confidence !== undefined) {
                confidenceText = `${result.confidence}%`;
                if (result.confidence >= 70) {
                    confidenceColor = '#236443';
                } else if (result.confidence >= 40) {
                    confidenceColor = '#174d3c';
                } else {
                    confidenceColor = '#895219';
                }
            }
            
            // Build the question feedback content
            let feedbackHTML = '';
            
            // Check if we have the new format (choices with explanations)
            if (result.choices && Array.isArray(result.choices)) {
                // New format with rich explanations
                
                // Find user's selected choice and correct choice
                const userChoice = result.user_answer !== null 
                    ? result.choices[result.user_answer] 
                    : null;
                const correctChoice = result.choices[result.correct_answer];
                
                feedbackHTML = `
                    <div class="question-feedback-content">
                        <div class="feedback-section">
                            <h4>Question</h4>
                            <p>${result.question_text}</p>
                        </div>
                        
                        <div class="feedback-section">
                            <h4>Your Answer</h4>
                            <div class="answer-box ${result.is_correct ? 'correct-answer-box' : 'incorrect-answer-box'}">
                                <div class="answer-text">
                                    ${userChoice ? userChoice.text : 'Not answered'}
                                </div>
                                <div class="answer-meta">
                                    <span class="result-badge ${resultClass}">
                                        ${resultIcon} ${resultText}
                                    </span>
                                    <span class="confidence-badge" style="color: ${confidenceColor};">
                                        Confidence: ${confidenceText}
                                    </span>
                                </div>
                            </div>
                        </div>
                        
                        <div class="feedback-section">
                            <h4>Correct Answer</h4>
                            <div class="answer-box correct-answer-box">
                                <div class="answer-text">
                                    ${correctChoice.text}
                                </div>
                            </div>
                            <div class="explanation-box">
                                <strong>Explanation:</strong> ${correctChoice.explanation}
                            </div>
                        </div>
                `;
                
                // Show misconception feedback only if answered incorrectly
                if (!result.is_correct && userChoice && userChoice.misconception_id) {
                    feedbackHTML += `
                        <div class="feedback-section misconception-section">
                            <h4>Misconception Associated with Your Answer</h4>
                            <div class="misconception-box">
                                ${userChoice.explanation}
                            </div>
                            <p class="misconception-note">
                                Note: This describes a common misunderstanding associated with this answer choice,
                                not necessarily a statement of your beliefs.
                            </p>
                        </div>
                    `;
                }
                
                // Show learning objective and related concepts if available
                if (result.review) {
                    if (result.review.learning_objective) {
                        feedbackHTML += `
                            <div class="feedback-section">
                                <h4>Learning Objective</h4>
                                <p>${result.review.learning_objective}</p>
                            </div>
                        `;
                    }
                    
                    if (result.review.related_concepts && result.review.related_concepts.length > 0) {
                        const conceptsHTML = result.review.related_concepts
                            .map(concept => `<span class="concept-tag">${concept}</span>`)
                            .join('');
                        feedbackHTML += `
                            <div class="feedback-section">
                                <h4>Related Concepts</h4>
                                <div class="concepts-container">
                                    ${conceptsHTML}
                                </div>
                            </div>
                        `;
                    }
                }
                
                feedbackHTML += `</div>`;
                
            } else {
                // Fallback to old format (for backwards compatibility)
                const userAnswer = result.user_answer !== null 
                    ? result.options[result.user_answer] 
                    : 'Not answered';
                const correctAnswer = result.options[result.correct_answer];
                
                feedbackHTML = `
                    <div class="question-feedback-content">
                        <div class="feedback-section">
                            <h4>Question</h4>
                            <p>${result.question_text}</p>
                        </div>
                        
                        <div class="feedback-section">
                            <h4>Your Answer</h4>
                            <div class="answer-box ${result.is_correct ? 'correct-answer-box' : 'incorrect-answer-box'}">
                                ${userAnswer}
                            </div>
                            <div class="answer-meta">
                                <span class="result-badge ${resultClass}">
                                    ${resultIcon} ${resultText}
                                </span>
                                <span class="confidence-badge" style="color: ${confidenceColor};">
                                    Confidence: ${confidenceText}
                                </span>
                            </div>
                        </div>
                        
                        <div class="feedback-section">
                            <h4>Correct Answer</h4>
                            <div class="answer-box correct-answer-box">
                                ${correctAnswer}
                            </div>
                        </div>
                    </div>
                `;
            }
            
            // Generate unique ID for accordion
            const accordionId = `question-${questionNum}`;
            
            htmlContent += `
                <div class="question-card">
                    <div class="question-header ${resultClass}" onclick="toggleQuestion('${accordionId}')">
                        <div class="question-header-content">
                            <span class="result-icon">${resultIcon}</span>
                            <span class="question-title">${headerText}</span>
                        </div>
                        <span class="expand-icon" id="${accordionId}-icon">▼</span>
                    </div>
                    <div class="question-content" id="${accordionId}" style="display: none;">
                        ${feedbackHTML}
                    </div>
                </div>
            `;
        });
        
        htmlContent += `
                </div>
                </div>
            </details>
        `;
    });
    
    resultsDetails.innerHTML = htmlContent;
    
    // Render math with MathJax in results
    if (window.MathJax) {
        MathJax.typesetPromise([resultsDetails])
            .catch((err) => console.error('MathJax rendering error:', err));
    }
}


/**
 * Escape text for safe insertion into HTML strings.
 * 
 * @param {string} text
 * @returns {string}
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text == null ? '' : String(text);
    return div.innerHTML;
}


/**
 * Build the prediction panel shown inside one topic's dropdown on the results page:
 * predicted vs actual for that topic.
 * 
 * @param {Object|undefined} topic - one entry of data.topic_predictions from the API
 * @returns {string} HTML ('' if no topic predictions were made for this exam)
 */
function buildTopicPredictionBlock(topic) {
    if (!topic) {
        return '';
    }
    
    if (topic.predicted === null || topic.predicted === undefined) {
        return `
            <div class="calibration-comparison topic-result">
                <h4>Your Prediction</h4>
                <p class="text-muted">No prediction made for this topic.</p>
            </div>`;
    }
    
    const actualPct = topic.total > 0 ? topic.correct / topic.total * 100 : 0;
    const predictedPct = topic.total > 0 ? topic.predicted / topic.total * 100 : 0;
    const error = topic.prediction_error ?? (topic.predicted - topic.correct);
    let cls = 'well-calibrated';
    let label = '🎯 Spot on';
    if (error > 0) {
        cls = 'overconfident';
        label = `📈 Overestimated by ${error}`;
    } else if (error < 0) {
        cls = 'underconfident';
        label = `📉 Underestimated by ${-error}`;
    }
    
    return `
        <div class="calibration-comparison topic-result">
            <div class="topic-result-header">
                <h4>Your Prediction vs. Actual</h4>
                <span class="topic-result-verdict comparison-difference ${cls}">
                    <span class="comparison-difference-interpretation">${label}</span>
                </span>
            </div>
            <div class="comparison-bar-container">
                <div class="comparison-label">
                    <span class="comparison-label-text">Predicted</span>
                    <span class="comparison-label-value" style="color: #174d3c;">${topic.predicted} / ${topic.total}</span>
                </div>
                <div class="comparison-bar-background">
                    <div class="comparison-bar-fill comparison-bar-confidence" style="width: ${predictedPct}%;"></div>
                </div>
            </div>
            <div class="comparison-bar-container">
                <div class="comparison-label">
                    <span class="comparison-label-text">Actual</span>
                    <span class="comparison-label-value" style="color: #236443;">${topic.correct} / ${topic.total}</span>
                </div>
                <div class="comparison-bar-background">
                    <div class="comparison-bar-fill comparison-bar-accuracy" style="width: ${actualPct}%;"></div>
                </div>
            </div>
        </div>`;
}


/**
 * Reset application to home screen for a new exam.
 */
function resetToHome() {
    // Clear state
    state.examId = null;
    state.questions = [];
    state.currentQuestionIndex = 0;
    state.userAnswers = {};
    state.userConfidence = {};
    state.pendingConfidence = false;
    state.predictedScore = null;
    state.topicPredictions = {};
    hidePredictionPanel();
    hideTopicPredictionPanel();
    
    // Reset start button (stays disabled if no topic is selected)
    updateStartButton();
    
    // Show home section
    showSection('home-section');
}


/**
 * Show confidence modal after user selects an answer.
 * 
 * @param {number} selectedOptionIndex - Index of the selected answer
 */
function showConfidenceModal(selectedOptionIndex) {
    const question = state.questions[state.currentQuestionIndex];
    const selectedAnswer = question.options[selectedOptionIndex];
    const questionNumber = state.currentQuestionIndex + 1;
    const totalQuestions = state.questions.length;
    const unitInfo = question.unit ? ` (Unit ${question.unit})` : '';
    
    // Update modal content
    document.querySelector('#confidence-selected-answer strong').textContent = selectedAnswer;
    document.getElementById('confidence-progress').textContent = 
        `Question ${questionNumber} of ${totalQuestions}${unitInfo}`;
    
    // Reset slider to 50%
    const slider = document.getElementById('confidence-slider');
    slider.value = 50;
    document.getElementById('confidence-value-display').textContent = '50%';
    
    // Show modal
    document.getElementById('confidence-modal').style.display = 'block';
    state.pendingConfidence = true;
}


/**
 * Hide confidence modal.
 */
function hideConfidenceModal() {
    document.getElementById('confidence-modal').style.display = 'none';
    state.pendingConfidence = false;
}


/**
 * Handle confidence selection from slider.
 * 
 * @param {number} confidence - Confidence percentage (0-100)
 */
function handleConfidence(confidence) {
    const question = state.questions[state.currentQuestionIndex];
    
    // Save confidence to state
    state.userConfidence[question.id] = confidence;
    
    // Hide modal
    hideConfidenceModal();
    
    console.log(`Confidence recorded: ${confidence}%`);
}


/**
 * Handle keyboard shortcuts.
 * Enter = Confirm topic predictions, confidence, or exam-level prediction (only when a panel is open)
 * 
 * @param {KeyboardEvent} event - Keyboard event
 */
function handleKeyboardShortcut(event) {
    // Enter confirms the topic predictions when that panel is open
    if (state.pendingTopicPrediction) {
        if (event.key === 'Enter') {
            event.preventDefault();
            confirmTopicPredictions();
        }
        return;
    }
    
    // Enter confirms the exam-level prediction when that panel is open
    if (state.pendingPrediction) {
        if (event.key === 'Enter') {
            event.preventDefault();
            const predictionValue = parseInt(document.getElementById('prediction-slider').value);
            handlePrediction(predictionValue);
        }
        return;
    }
    
    // Only handle shortcuts when confidence modal is open
    if (!state.pendingConfidence) {
        return;
    }
    
    if (event.key === 'Enter') {
        event.preventDefault();
        const slider = document.getElementById('confidence-slider');
        const confidenceValue = parseInt(slider.value);
        handleConfidence(confidenceValue);
    }
}


/**
 * Show error message in exam section.
 * 
 * @param {string} message - Error message to display
 */
function showError(message) {
    const errorDiv = document.getElementById('error-message');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}


/**
 * Toggle the visibility of a question's feedback content.
 * 
 * @param {string} questionId - ID of the question element to toggle
 */
function toggleQuestion(questionId) {
    const content = document.getElementById(questionId);
    const icon = document.getElementById(`${questionId}-icon`);
    
    if (content.style.display === 'none') {
        content.style.display = 'block';
        icon.textContent = '▲';
    } else {
        content.style.display = 'none';
        icon.textContent = '▼';
    }
}

// Make toggleQuestion globally accessible
window.toggleQuestion = toggleQuestion;


/**
 * Check authentication status on page load.
 * If authenticated, shows home section. Otherwise shows login.
 */
async function checkAuthStatus() {
    try {
        const response = await fetch(`${API_BASE}/auth/me`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const user = await response.json();
            state.user = user;
            
            // Get CSRF token
            const csrfResponse = await fetch(`${API_BASE}/auth/csrf-token`, {
                credentials: 'include'
            });
            if (csrfResponse.ok) {
                const csrfData = await csrfResponse.json();
                state.csrfToken = csrfData.csrf_token;
            }
            
            // Update UI
            updateAuthStatus();
            showSection('home-section');
        } else {
            // Not authenticated - show login
            showSection('login-section');
        }
    } catch (error) {
        console.error('Error checking auth status:', error);
        showSection('login-section');
    }
}


/**
 * Update authentication status display in header.
 */
function updateAuthStatus() {
    const authStatus = document.getElementById('auth-status');
    const historyLinkContainer = document.getElementById('history-link-container');
    const viewHistoryFromResultsBtn = document.getElementById('view-history-from-results-btn');
    
    if (state.user) {
        authStatus.innerHTML = `
            <span class="user-email">${state.user.email}</span>
            <span class="logout-link" onclick="handleLogout()">Logout</span>
        `;
        // Show history link on home page
        if (historyLinkContainer) {
            historyLinkContainer.style.display = 'block';
        }
        // Show history button on results page
        if (viewHistoryFromResultsBtn) {
            viewHistoryFromResultsBtn.style.display = 'inline-block';
        }
    } else {
        authStatus.innerHTML = '';
        // Hide history link on home page
        if (historyLinkContainer) {
            historyLinkContainer.style.display = 'none';
        }
        // Hide history button on results page
        if (viewHistoryFromResultsBtn) {
            viewHistoryFromResultsBtn.style.display = 'none';
        }
    }
}


/**
 * Handle login form submission.
 */
async function handleLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    const errorDiv = document.getElementById('login-error');
    const submitBtn = e.target.querySelector('button[type="submit"]');
    
    // Disable button
    submitBtn.disabled = true;
    submitBtn.textContent = 'Logging in...';
    errorDiv.style.display = 'none';
    
    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({ email, password })
        });
        
        if (response.ok) {
            const data = await response.json();
            state.user = data.user;
            state.csrfToken = data.csrf_token;
            
            // Update UI
            updateAuthStatus();
            showSection('home-section');
            
            // Clear form
            document.getElementById('login-form').reset();
        } else {
            const error = await response.json();
            errorDiv.textContent = error.detail || 'Login failed';
            errorDiv.style.display = 'block';
        }
    } catch (error) {
        console.error('Login error:', error);
        errorDiv.textContent = 'Network error. Please try again.';
        errorDiv.style.display = 'block';
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Login';
    }
}


/**
 * Handle register form submission.
 */
async function handleRegister(e) {
    e.preventDefault();
    
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    const passwordConfirm = document.getElementById('register-password-confirm').value;
    const errorDiv = document.getElementById('register-error');
    const submitBtn = e.target.querySelector('button[type="submit"]');
    
    // Validate passwords match
    if (password !== passwordConfirm) {
        errorDiv.textContent = 'Passwords do not match';
        errorDiv.style.display = 'block';
        return;
    }
    
    // Disable button
    submitBtn.disabled = true;
    submitBtn.textContent = 'Registering...';
    errorDiv.style.display = 'none';
    
    try {
        const response = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        if (response.ok) {
            // Registration successful - show login form
            alert('Registration successful! Please log in.');
            showSection('login-section');
            
            // Pre-fill email in login form
            document.getElementById('login-email').value = email;
            
            // Clear register form
            document.getElementById('register-form').reset();
        } else {
            const error = await response.json();
            
            // Parse validation errors
            if (error.detail && Array.isArray(error.detail)) {
                const errors = error.detail.map(err => err.msg).join(', ');
                errorDiv.textContent = errors;
            } else {
                errorDiv.textContent = error.detail || 'Registration failed';
            }
            errorDiv.style.display = 'block';
        }
    } catch (error) {
        console.error('Registration error:', error);
        errorDiv.textContent = 'Network error. Please try again.';
        errorDiv.style.display = 'block';
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Register';
    }
}


/**
 * Handle logout.
 */
async function handleLogout() {
    if (!state.csrfToken) {
        // No CSRF token - just clear state and show login
        state.user = null;
        state.csrfToken = null;
        updateAuthStatus();
        showSection('login-section');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/auth/logout`, {
            method: 'POST',
            headers: {
                'X-CSRF-Token': state.csrfToken
            },
            credentials: 'include'
        });
        
        if (response.ok) {
            state.user = null;
            state.csrfToken = null;
            updateAuthStatus();
            showSection('login-section');
        }
    } catch (error) {
        console.error('Logout error:', error);
        // Even if logout fails, clear local state
        state.user = null;
        state.csrfToken = null;
        updateAuthStatus();
        showSection('login-section');
    }
}


/**
 * Show exam history section and load data.
 */
async function showHistory() {
    showSection('history-section');
    
    // Load statistics
    await loadStatistics();
    
    // Load exam history
    await loadExamHistory();
    
    // Load performance history charts
    await loadPerformanceCharts();
}


/**
 * Load and display user statistics.
 */
async function loadStatistics() {
    const summaryDiv = document.getElementById('statistics-summary');
    
    try {
        const response = await fetch(`${API_BASE}/exams/statistics`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const stats = await response.json();
            
            if (stats.total_exams === 0) {
                summaryDiv.innerHTML = `
                    <div style="grid-column: 1 / -1; text-align: center; color: #58665b;">
                        No completed exams yet. Take an exam to see your statistics!
                    </div>
                `;
            } else {
                summaryDiv.innerHTML = `
                    <div class="stat-item">
                        <div class="stat-label">Total Exams</div>
                        <div class="stat-value">${stats.total_exams}</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-label">Accuracy</div>
                        <div class="stat-value">${stats.accuracy ? stats.accuracy.toFixed(1) : 'N/A'}<span class="stat-unit">%</span></div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-label">Avg Confidence</div>
                        <div class="stat-value">${stats.average_confidence ? stats.average_confidence.toFixed(1) : 'N/A'}<span class="stat-unit">%</span></div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-label">Brier Score</div>
                        <div class="stat-value">${stats.average_brier_score ? stats.average_brier_score.toFixed(3) : 'N/A'}</div>
                    </div>
                `;
            }
        } else {
            summaryDiv.innerHTML = '<div style="color: #a52b2b;">Failed to load statistics</div>';
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
        summaryDiv.innerHTML = '<div style="color: #a52b2b;">Error loading statistics</div>';
    }
}


/**
 * Load and display exam history.
 */
async function loadExamHistory() {
    const historyList = document.getElementById('history-list');
    
    try {
        const response = await fetch(`${API_BASE}/exams/history?limit=50`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            
            if (data.exams.length === 0) {
                historyList.innerHTML = `
                    <div class="history-empty">
                        <p>No exam history yet.</p>
                        <p>Take your first exam to start tracking your progress!</p>
                    </div>
                `;
            } else {
                historyList.innerHTML = data.exams.map(exam => renderHistoryItem(exam)).join('');
            }
        } else {
            historyList.innerHTML = '<div style="color: #a52b2b;">Failed to load exam history</div>';
        }
    } catch (error) {
        console.error('Error loading exam history:', error);
        historyList.innerHTML = '<div style="color: #a52b2b;">Error loading exam history</div>';
    }
}


/**
 * Render a single history item.
 */
function renderHistoryItem(exam) {
    const date = new Date(exam.completed_at);
    const dateStr = date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'});
    
    // Determine score color
    let scoreClass = 'poor';
    if (exam.percentage >= 80) scoreClass = 'good';
    else if (exam.percentage >= 60) scoreClass = 'medium';
    
    // History only contains submitted exams, so score is always present
    const scoreDisplay = `${exam.score}/${exam.total_questions} (${exam.percentage.toFixed(0)}%)`;
    
    return `
        <div class="history-item" onclick="viewExamResults(${exam.id})">
            <div class="history-item-header">
                <div class="history-item-date">${dateStr}</div>
                <div class="history-item-score ${scoreClass}">${scoreDisplay}</div>
            </div>
            <div class="history-item-details">
                <span>${exam.total_questions} questions</span>
                ${exam.predicted_score !== null && exam.predicted_score !== undefined
                    ? `<span>•</span><span>Predicted ${exam.predicted_score}/${exam.total_questions}</span>`
                    : ''}
            </div>
        </div>
    `;
}


/**
 * View results for a specific exam from history.
 */
async function viewExamResults(examId) {
    try {
        const response = await fetch(`${API_BASE}/exams/${examId}/results`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const results = await response.json();
            
            // Show results section
            showSection('results-section');
            renderResults(results);
            
            // Update auth status to show/hide history button
            updateAuthStatus();
        } else {
            alert('Failed to load exam results');
        }
    } catch (error) {
        console.error('Error loading exam results:', error);
        alert('Error loading exam results');
    }
}


/**
 * Load and display performance history charts.
 */
let performanceChart = null;

async function loadPerformanceCharts() {
    const chartSection = document.getElementById('performance-history');
    
    try {
        const response = await fetch(`${API_BASE}/exams/trends`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            const trends = data.trends;
            
            if (trends && trends.length >= 2) {
                // Show chart section
                chartSection.style.display = 'block';
                
                // Set up chart toggle buttons
                setupChartToggle();
                
                // Render both charts
                renderPerformanceChart(trends);
                renderCalibrationChart(trends);
            } else {
                // Hide chart section if not enough data
                chartSection.style.display = 'none';
            }
        }
    } catch (error) {
        console.error('Error loading performance charts:', error);
        chartSection.style.display = 'none';
    }
}


/**
 * Set up chart toggle button handlers.
 */
function setupChartToggle() {
    const performanceBtn = document.getElementById('show-performance-chart');
    const calibrationBtn = document.getElementById('show-calibration-chart');
    const performanceContainer = document.getElementById('performance-chart-container');
    const calibrationContainer = document.getElementById('calibration-chart-container');
    const performanceExplanation = document.getElementById('performance-explanation');
    const calibrationExplanation = document.getElementById('calibration-explanation');
    
    performanceBtn.addEventListener('click', () => {
        performanceBtn.classList.add('active');
        calibrationBtn.classList.remove('active');
        performanceContainer.style.display = 'block';
        calibrationContainer.style.display = 'none';
        performanceExplanation.style.display = 'block';
        calibrationExplanation.style.display = 'none';
    });
    
    calibrationBtn.addEventListener('click', () => {
        calibrationBtn.classList.add('active');
        performanceBtn.classList.remove('active');
        calibrationContainer.style.display = 'block';
        performanceContainer.style.display = 'none';
        calibrationExplanation.style.display = 'block';
        performanceExplanation.style.display = 'none';
    });
}


/**
 * Render performance chart (accuracy and confidence).
 */
function renderPerformanceChart(trends) {
    const canvas = document.getElementById('performance-chart');
    const ctx = canvas.getContext('2d');
    
    // Destroy existing chart if it exists
    if (performanceChart) {
        performanceChart.destroy();
    }
    
    // Prepare data
    const labels = trends.map(t => `Exam ${t.exam_number}`);
    const accuracy = trends.map(t => t.accuracy);
    const confidence = trends.map(t => t.average_confidence);
    const predicted = trends.map(t => (t.predicted_percentage === undefined ? null : t.predicted_percentage));
    const hasPredictions = predicted.some(v => v !== null);
    
    // Create chart
    performanceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Answer Accuracy (%)',
                    data: accuracy,
                    borderColor: '#236443',
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true
                },
                {
                    label: 'Average Confidence (%)',
                    data: confidence,
                    borderColor: '#174d3c',
                    backgroundColor: 'rgba(74, 158, 255, 0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true
                },
                // Exam-level predicted score (only exams with a prediction have points)
                ...(hasPredictions ? [{
                    label: 'Predicted Score (%)',
                    data: predicted,
                    borderColor: '#895219',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    borderDash: [6, 4],
                    tension: 0.3,
                    spanGaps: true,
                    fill: false
                }] : [])
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: {
                        color: '#24312d',
                        padding: 15,
                        font: {
                            size: 12
                        }
                    }
                },
                title: {
                    display: true,
                    text: 'Performance Over Time',
                    color: '#24312d',
                    font: {
                        size: 16,
                        weight: 'bold'
                    },
                    padding: {
                        bottom: 20
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    borderColor: '#b7bdb0',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: true
                }
            },
            scales: {
                x: {
                    grid: {
                        color: '#b7bdb0'
                    },
                    ticks: {
                        color: '#526055'
                    }
                },
                y: {
                    min: 0,
                    max: 100,
                    grid: {
                        color: '#b7bdb0'
                    },
                    ticks: {
                        color: '#526055',
                        callback: function(value) {
                            return value + '%';
                        }
                    },
                    title: {
                        display: true,
                        text: 'Percentage (%)',
                        color: '#526055'
                    }
                }
            }
        }
    });
}


/**
 * Render calibration charts: Brier score (top) and calibration bias (bottom),
 * stacked over a shared exam axis so each metric keeps its own natural scale.
 */
const CALIBRATION_Y_AXIS_WIDTH = 56; // fixed so both charts' x positions line up

function calibrationChartOptions({ title, subtitle, showXLabels, yScale }) {
    return {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
            mode: 'index',
            intersect: false
        },
        plugins: {
            legend: { display: false },
            title: {
                display: true,
                text: title,
                align: 'start',
                color: '#24312d',
                font: { size: 14, weight: 'bold' },
                padding: { bottom: subtitle ? 2 : 10 }
            },
            subtitle: {
                display: Boolean(subtitle),
                text: subtitle || '',
                align: 'start',
                color: '#526055',
                font: { size: 12 },
                padding: { bottom: 10 }
            },
            tooltip: {
                backgroundColor: 'rgba(0, 0, 0, 0.8)',
                titleColor: '#fff',
                bodyColor: '#fff',
                borderColor: '#b7bdb0',
                borderWidth: 1,
                padding: 12,
                displayColors: false,
                callbacks: {
                    label: function(context) {
                        if (context.parsed.y === null) return '';
                        return `${context.dataset.label}: ${context.parsed.y.toFixed(3)}`;
                    }
                }
            }
        },
        scales: {
            x: {
                grid: { color: '#b7bdb0' },
                // Labels are always laid out (so both charts reserve the same
                // edge padding and line up), but hidden on the upper chart.
                ticks: {
                    color: showXLabels ? '#526055' : 'transparent'
                },
                afterFit: showXLabels ? undefined : (scale) => { scale.height = 6; }
            },
            y: {
                type: 'linear',
                position: 'left',
                afterFit: (scale) => { scale.width = CALIBRATION_Y_AXIS_WIDTH; },
                ticks: {
                    callback: (value) => value.toFixed(2)
                },
                ...yScale
            }
        }
    };
}

let brierChart = null;
let biasChart = null;

function renderCalibrationChart(trends) {
    if (brierChart) brierChart.destroy();
    if (biasChart) biasChart.destroy();

    const labels = trends.map(t => `Exam ${t.exam_number}`);
    const brierScores = trends.map(t => t.brier_score);
    const biasScores = trends.map(t => t.bias_score);

    // Brier: 0 (perfect) to 1 (worst). Start at 0.5 but grow if a score exceeds it.
    brierChart = new Chart(document.getElementById('calibration-brier-chart'), {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Brier Score',
                data: brierScores,
                borderColor: '#895219',
                backgroundColor: 'rgba(137, 82, 25, 0.12)',
                borderWidth: 2,
                tension: 0.3,
                fill: 'origin'
            }]
        },
        options: calibrationChartOptions({
            title: 'Brier Score',
            subtitle: 'Lower is better · 0 = perfect',
            showXLabels: false,
            yScale: {
                min: 0,
                suggestedMax: 0.5,
                max: 1,
                grid: { color: '#b7bdb0' },
                ticks: { color: '#895219', callback: (value) => value.toFixed(2) }
            }
        })
    });

    // Bias: -1 (underconfident) to +1 (overconfident), 0 = well calibrated.
    // Symmetric range keeps the zero line in the middle of the panel.
    const maxAbsBias = Math.max(0.5, ...biasScores.filter(b => b !== null).map(Math.abs));
    const biasLimit = Math.min(1, Math.ceil(maxAbsBias * 10) / 10);

    biasChart = new Chart(document.getElementById('calibration-bias-chart'), {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Calibration Bias',
                data: biasScores,
                borderColor: '#754b86',
                borderWidth: 2,
                tension: 0.3,
                fill: {
                    target: 'origin',
                    above: 'rgba(137, 82, 25, 0.15)',  // overconfident
                    below: 'rgba(23, 77, 60, 0.15)'    // underconfident
                }
            }]
        },
        options: calibrationChartOptions({
            title: 'Calibration Bias',
            subtitle: 'Above 0 = overconfident · below 0 = underconfident',
            showXLabels: true,
            yScale: {
                min: -biasLimit,
                max: biasLimit,
                grid: {
                    // Emphasize the "well calibrated" zero line
                    color: (ctx) => ctx.tick.value === 0 ? '#24312d' : '#b7bdb0',
                    lineWidth: (ctx) => ctx.tick.value === 0 ? 1.5 : 1
                },
                ticks: {
                    color: '#754b86',
                    stepSize: biasLimit / 2,
                    callback: (value) => (value > 0 ? '+' : '') + value.toFixed(2)
                }
            }
        })
    });
}


// Initialize app when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
