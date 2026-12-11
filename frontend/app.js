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
    assessment: null,           // "pretest" during the study pre-test (study.js); null for practice
    calibration: true,          // false: questions only (no confidence, no predictions); fixed per exam
    // Authentication state
    user: null,                 // Current user object (null if not authenticated)
    csrfToken: null,            // CSRF token for authenticated requests
    resetToken: null            // Token from a password reset email link
};

// API base URL
const API_BASE = '/api';


/**
 * Initialize application on page load.
 * Sets up event listeners for buttons and checks authentication status.
 */
/**
 * Sidebar Light / Dark / Auto switch. The theme itself is applied by the
 * inline script in index.html (window.calibrTheme) so it is set before first paint.
 */
function setupThemeSwitch() {
    const buttons = document.querySelectorAll('[data-theme-choice]');
    if (!window.calibrTheme || buttons.length === 0) return;
    const sync = () => {
        const pref = window.calibrTheme.get();
        buttons.forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.themeChoice === pref)));
    };
    buttons.forEach(btn => btn.addEventListener('click', () => {
        window.calibrTheme.set(btn.dataset.themeChoice);
        sync();
    }));
    sync();
}

function init() {
    setupThemeSwitch();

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
    
    // Authentication: Forgot / reset password and email verification
    setupAccountEmailFlows();
    
    // Home section: Topic picker and start exam button
    document.getElementById('topic-options').addEventListener('change', updateStartButton);
    document.getElementById('start-btn').addEventListener('click', startExam);
    document.getElementById('calibration-toggle').addEventListener('change', updateCalibrationHint);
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
    
    // Confidence panel: slider and number box stay in sync; Confirm validates
    setupConfidenceInputs();
    document.getElementById('confirm-confidence-btn').addEventListener('click', confirmConfidence);
    
    // Answer choices: a click anywhere on an option row selects it
    document.getElementById('options-list').addEventListener('click', (e) => {
        const row = e.target.closest('.option');
        if (row && e.target === row) row.querySelector('input[type="radio"]').click();
    });
    
    // History list: each attempt is a button
    document.getElementById('history-list').addEventListener('click', (e) => {
        const item = e.target.closest('[data-exam-id]');
        if (item) viewExamResults(Number(item.dataset.examId));
    });
    
    // Logout (rendered into the header by updateAuthStatus)
    document.getElementById('auth-status').addEventListener('click', (e) => {
        if (e.target.closest('[data-logout]')) handleLogout();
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
    
    // Assessment notes on the results page
    setupNotes();
    
    // Check authentication status on page load, then act on any link
    // from a password reset or verification email
    const emailLink = readEmailLink();
    checkAuthStatus(!emailLink).then(() => {
        if (emailLink) handleEmailLink(emailLink);
    });
    
    console.log('Application initialized');
}


const SECTION_TITLES = {
    'login-section': 'Login',
    'register-section': 'Register',
    'forgot-password-section': 'Reset password',
    'reset-password-section': 'Choose a new password',
    'verify-email-section': 'Confirm your email',
    'home-section': 'Practice',
    'history-section': 'Exam history',
    'exam-section': 'Exam',
    'results-section': 'Exam results',
    'primer-section': 'How Calibr works',
    'resources-section': 'Study Resources',
    'study-intro-section': 'Study introduction',
    'study-consent-section': 'Participant information and consent',
    'study-survey-section': 'Background survey',
    'study-pretest-section': 'Pre-test instructions',
    'study-pretest-done-section': 'Pre-test submitted'
};


/**
 * Tell the onboarding layer (onboarding.js) that a workflow step happened.
 * Fires a `calibr:<name>` event on document; nothing here depends on a listener.
 */
function emitStep(name, detail = {}) {
    document.dispatchEvent(new CustomEvent(`calibr:${name}`, { detail }));
}

/**
 * Show a specific section and hide others.
 * Updates the page title and, unless moveFocus is false, moves keyboard focus
 * to the section's heading so screen reader and keyboard users land on the
 * new content instead of a button that just disappeared.
 * 
 * @param {string} sectionId - ID of section to show (home-section, exam-section, results-section)
 * @param {boolean} [moveFocus=true]
 */
function showSection(sectionId, moveFocus = true) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show target section
    const section = document.getElementById(sectionId);
    section.classList.add('active');
    document.title = `${SECTION_TITLES[sectionId] || 'Calibr'} | Calibr`;
    
    if (moveFocus) {
        // First visible heading (a section can hold hidden panels with their own h2)
        const heading = [...section.querySelectorAll('h2')].find(h => h.getClientRects().length > 0);
        if (heading) focusElement(heading);
    }
    emitStep('section', { id: sectionId });
}


/**
 * Move focus to an element that is not normally focusable (a heading or panel).
 */
function focusElement(el) {
    if (!el) return;
    if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1');
    el.focus();
}


/**
 * Announce a short message to screen readers without moving focus.
 */
function announceExamStatus(message) {
    const live = document.getElementById('exam-status');
    live.textContent = '';
    // A fresh text node after clearing makes repeated messages announce again
    setTimeout(() => { live.textContent = message; }, 50);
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
    emitStep('topics-loaded');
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
    document.getElementById('topic-hint').textContent = noneSelected ? 'Choose at least one topic to start.' : '';
}


/**
 * Keep the hint under the calibration switch in step with it: it says what the
 * current setting does. (Read with the checkbox through aria-describedby, so no
 * live announcement: the checkbox announces its own state.)
 */
const CALIBRATION_HINTS = {
    on: 'Rate how sure you are of each answer and predict your score, then compare them with your results.',
    off: 'Questions only: no confidence ratings, predictions or calibration results for this exam.'
};
function updateCalibrationHint() {
    const on = document.getElementById('calibration-toggle').checked;
    document.getElementById('calibration-hint').textContent = on ? CALIBRATION_HINTS.on : CALIBRATION_HINTS.off;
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
    // The guided first practice (onboarding tour) is labelled in History
    const guided = Boolean(window.calibrOnboarding && window.calibrOnboarding.isTourActive());
    if (guided) requestBody.guided = true;
    // Calibration can be turned off for a practice, never for the guided one (it teaches calibration)
    requestBody.calibration = guided || document.getElementById('calibration-toggle').checked;
    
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
        state.assessment = null;
        state.calibration = data.calibration_enabled !== false;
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
        // (with calibration off there are none: go straight to the questions)
        showSection('exam-section', false);
        emitStep('exam-started', { guided, calibration: state.calibration });
        if (state.calibration) {
            showTopicPredictionPanel();
        } else {
            hideTopicPredictionPanel();
            renderQuestion();
            focusElement(document.getElementById('question-text'));
        }
        
    } catch (error) {
        console.error('Error starting exam:', error);
        alert(`Failed to start exam: ${error.message}\n\nCheck browser console (F12) for details.`);
        updateStartButton();
    }
}


/**
 * Start (or resume) a study assessment such as the pre-test, from the attempt
 * the server returned (POST /api/study/pretest, called by study.js).
 *
 * Differences from practice: questions come in a fixed order, there are no
 * topic or score predictions (they aren't part of the assessment's format),
 * each confirmed answer and confidence rating is kept on this device so an
 * interrupted session resumes at the first unanswered question, and
 * submitting shows a confirmation instead of results (no score or feedback).
 *
 * @param {Object} data - {exam_id, assessment, questions}
 */
function startAssessment(data) {
    state.assessment = data.assessment;
    state.calibration = true; // study assessments always collect confidence
    state.examId = data.exam_id;
    state.questions = data.questions;
    state.userAnswers = {};
    state.userConfidence = {};
    state.pendingConfidence = false;
    state.predictedScore = null;
    state.topicPredictions = {};
    state.pendingTopicPrediction = false;
    hidePredictionPanel();
    hideTopicPredictionPanel();

    // Restore answers confirmed before an interruption
    const draft = readAssessmentDraft();
    state.questions.forEach(q => {
        const answer = draft.answers[q.id];
        const confidence = draft.confidence[q.id];
        if (Number.isInteger(answer) && Number.isInteger(confidence)) {
            state.userAnswers[q.id] = answer;
            state.userConfidence[q.id] = confidence;
        }
    });
    const firstOpen = state.questions.findIndex(q => !(q.id in state.userConfidence));
    state.currentQuestionIndex = firstOpen === -1 ? state.questions.length - 1 : firstOpen;

    showSection('exam-section', false);
    emitStep('exam-started', { assessment: state.assessment });
    renderQuestion();
    focusElement(document.getElementById('question-text'));
}

function assessmentDraftKey() {
    return `calibr-assessment-draft:${state.examId}`;
}

function readAssessmentDraft() {
    try {
        const saved = JSON.parse(localStorage.getItem(assessmentDraftKey()) || 'null');
        if (saved && typeof saved.answers === 'object' && typeof saved.confidence === 'object') return saved;
    } catch (e) { /* unreadable: start fresh */ }
    return { answers: {}, confidence: {} };
}

function saveAssessmentDraft() {
    try {
        localStorage.setItem(assessmentDraftKey(),
            JSON.stringify({ answers: state.userAnswers, confidence: state.userConfidence }));
    } catch (e) { /* storage blocked: answers are still kept for this visit */ }
}

function clearAssessmentDraft() {
    try { localStorage.removeItem(assessmentDraftKey()); } catch (e) { /* storage blocked */ }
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
        value.setAttribute('aria-hidden', 'true'); // the slider's aria-valuetext says the same
        const updateValue = () => {
            const v = parseInt(slider.value);
            value.textContent = `${v} of ${topic.count} (${Math.round(v / topic.count * 100)}%)`;
            slider.setAttribute('aria-valuetext', `${v} of ${topic.count} correct`);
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
    emitStep('topic-predictions-shown');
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
        focusElement(document.getElementById('question-text'));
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
    
    // Render options (inside the fieldset; the legend names the group)
    const optionsContainer = document.getElementById('options-list');
    optionsContainer.innerHTML = '';
    document.getElementById('options-legend').textContent =
        `Answer choices for question ${questionNumber} of ${totalQuestions}`;
    document.getElementById('options-container').removeAttribute('aria-describedby');
    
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
        
        // Selection by mouse, touch or keyboard (Space / arrow keys) all fire 'change'
        radio.addEventListener('change', () => selectOption(index));
        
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
    emitStep('question-shown', { index: state.currentQuestionIndex, total: totalQuestions });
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
    
    document.getElementById('options-container').removeAttribute('aria-describedby');
    if (document.getElementById('error-message').style.display !== 'none') {
        document.getElementById('error-message').style.display = 'none';
    }
    
    // Show confidence modal if not already answered (never with calibration off)
    if (state.calibration && state.userConfidence[question.id] === undefined) {
        showConfidenceModal(optionIndex);
    }
}


/**
 * Validation helper: report what is missing on the current question and put
 * focus on the control that fixes it.
 *
 * @returns {boolean} true if the question has an answer and, with calibration
 *                    on, a confidence
 */
function validateCurrentQuestion(action) {
    const question = state.questions[state.currentQuestionIndex];
    if (state.userAnswers[question.id] === undefined) {
        showError(`Please select an answer before ${action}. Choose one of the answer choices above.`);
        const fieldset = document.getElementById('options-container');
        fieldset.setAttribute('aria-describedby', 'error-message');
        const first = fieldset.querySelector('input[type="radio"]');
        if (first) first.focus();
        return false;
    }
    if (state.calibration && state.userConfidence[question.id] === undefined) {
        showError(`Please indicate your confidence level before ${action}. Enter a number from 0 to 100 or use the slider.`);
        if (!state.pendingConfidence) showConfidenceModal(state.userAnswers[question.id]);
        document.getElementById('confidence-number').focus();
        return false;
    }
    return true;
}


/**
 * Navigate to the next question.
 * Validates that an answer and confidence are selected.
 */
function nextQuestion() {
    // Validate that an answer and a confidence are recorded
    if (!validateCurrentQuestion('continuing')) return;
    
    // Move to next question; focus its text so it is read out next
    state.currentQuestionIndex++;
    renderQuestion();
    focusElement(document.getElementById('question-text'));
}


/**
 * Validate the final answer, then ask for an exam-level score prediction.
 * The actual submission happens in sendSubmission() once the prediction is confirmed.
 */
function submitExam() {
    // Validate that the last answer and its confidence are recorded
    if (!validateCurrentQuestion('submitting')) return;
    
    // A study assessment, or a practice with calibration off, has no score
    // prediction: submit straight away
    if (state.assessment || !state.calibration) {
        sendSubmission();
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
    emitStep('prediction-shown');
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
    document.getElementById('prediction-slider').setAttribute('aria-valuetext', `${value} of ${total} correct`);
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
            // With calibration off the server accepts answers only
            body: JSON.stringify(state.calibration
                ? { answers: answersForAPI, confidence: confidenceForAPI, predicted_score: state.predictedScore }
                : { answers: answersForAPI })
        });
        
        if (!response.ok) {
            throw new Error(`Failed to submit exam: ${response.statusText}`);
        }
        
        const results = await response.json();
        
        // A study assessment (the pre-test) shows no results, only a
        // confirmation, which study.js displays
        if (state.assessment) {
            clearAssessmentDraft();
            const assessment = state.assessment;
            state.assessment = null;
            emitStep('assessment-submitted', { assessment, examId: results.exam_id });
            return;
        }
        
        // Show results
        hidePredictionPanel();
        showSection('results-section');
        renderResults(results);
        
        // Update auth status to show/hide history button
        updateAuthStatus();
        emitStep('results', { data: results, fresh: true });
        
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
    const total = data.total;
    const accuracy = parseFloat(data.percentage);
    const hasConfidence = data.average_confidence !== null && data.average_confidence !== undefined;
    const hasPrediction = data.predicted_score !== null && data.predicted_score !== undefined;
    const avgConfidence = hasConfidence ? parseFloat(data.average_confidence) : null;
    const calibrationOff = data.calibration_enabled === false;

    // --- Summary: score, prediction, confidence in one row ---
    const stats = [];
    stats.push(`
        <div class="result-stat">
            <div class="result-stat-head">
                <p class="result-label">Score</p>
                ${notePinButtonHTML('accuracy')}
            </div>
            <div class="result-big">${data.score}<small> / ${total}</small></div>
            <div class="result-sub">${formatPct(accuracy)}% correct</div>
        </div>`);

    let predictedPct = null;
    if (hasPrediction) {
        const predicted = data.predicted_score;
        predictedPct = total > 0 ? predicted / total * 100 : 0;
        const error = data.prediction_error ?? (predicted - data.score);
        const verdict = error === 0
            ? '<span class="verdict is-good">Spot on</span>'
            : `<span class="verdict is-off">${Math.abs(error)} too ${error > 0 ? 'high' : 'low'}</span>`;
        stats.push(`
            <div class="result-stat">
                <p class="result-label">You predicted</p>
                <div class="result-big">${predicted}<small> / ${total}</small></div>
                <div class="result-sub">${verdict}</div>
            </div>`);
    }

    if (hasConfidence) {
        const gap = avgConfidence - accuracy;
        const verdict = calibrationVerdict(gap);
        stats.push(`
            <div class="result-stat">
                <p class="result-label">Avg. confidence</p>
                <div class="result-big">${formatPct(avgConfidence)}<small>%</small></div>
                <div class="result-sub"><span class="verdict ${verdict.cls}">${gapText(gap)}</span></div>
            </div>`);
    }

    const plotRows = [];
    if (predictedPct !== null) plotRows.push({ label: 'Predicted', value: predictedPct });
    if (hasConfidence) plotRows.push({ label: 'Confidence', value: avgConfidence });

    // --- Calibration: Brier and Bias, one verdict scale shared with the gap above ---
    let calibrationHTML = '';
    const hasBrier = data.brier_score !== null && data.brier_score !== undefined;
    const hasBias = data.bias_score !== null && data.bias_score !== undefined;
    if (hasConfidence || hasBrier || hasBias) {
        let items = '';
        if (hasBrier) {
            const brier = brierVerdict(data.brier_score);
            items += `
                <div class="calib-item">
                    <div class="calib-key">Brier score <small>lower is better · 0 to 1</small></div>
                    <div class="calib-value"><div class="result-num">${data.brier_score.toFixed(2)}</div><div class="verdict ${brier.cls}">${brier.label}</div></div>
                </div>`;
        }
        if (hasBias) {
            const bias = calibrationVerdict(data.bias_score * 100);
            items += `
                <div class="calib-item">
                    <div class="calib-key">Bias <small>confidence minus accuracy</small></div>
                    <div class="calib-value"><div class="result-num">${data.bias_score >= 0 ? '+' : '−'}${Math.abs(data.bias_score).toFixed(2)}</div><div class="verdict ${bias.cls}">${bias.label}</div></div>
                </div>`;
        }
        calibrationHTML = `
            <div class="calib">
                <div class="result-section-head">
                    <h3 class="result-label">Calibration</h3>
                    ${notePinButtonHTML('calibration')}
                </div>
                ${items ? `<div class="calib-grid">${items}</div>` : ''}
                ${items ? `
                <details class="calib-explain">
                    <summary>What do these mean?</summary>
                    <p>The Brier score measures how close each confidence was to the outcome: 0 is perfect. Bias shows the direction: above zero, you were more sure than your results support; below zero, less sure.</p>
                </details>` : ''}
                ${noteSlotHTML('calibration', 'Add a note about confidence & calibration')}
            </div>`;
    }

    document.getElementById('score-summary').innerHTML = `
        <h3 class="visually-hidden">Summary</h3>
        <p class="results-plain">${escapeHtml(plainLanguageSummary(data, accuracy, avgConfidence))}</p>
        <div class="result-stats" style="--stat-count: ${stats.length};">${stats.join('')}</div>
        ${calibrationOff ? '<p class="results-calibration-off">Calibration was off for this practice.</p>' : ''}
        ${plotRows.length ? dotPlotHTML(plotRows, accuracy) : ''}
        ${noteSlotHTML('accuracy', 'Add a note about your score')}
        ${calibrationHTML}
    `;

    // Per-topic predictions are shown in each topic's row below
    const topicPredictionsByUnit = {};
    (data.topic_predictions || []).forEach(topic => {
        topicPredictionsByUnit[String(topic.unit || 0)] = topic;
    });

    // Group results by unit
    const resultsByUnit = {};
    data.results.forEach((result, index) => {
        const question = state.questions.find(q => q.id === result.question_id);
        const unit = result.unit || (question && question.unit) || 0;
        const unitName = result.unit_name || (question && question.unit_name) || 'Uncategorized';
        if (!resultsByUnit[unit]) {
            resultsByUnit[unit] = { unitName: unitName, results: [] };
        }
        resultsByUnit[unit].results.push({ ...result, originalIndex: index, unit: unit, unitName: unitName });
    });
    const sortedUnits = Object.keys(resultsByUnit).sort((a, b) => parseInt(a) - parseInt(b));

    // Header context: which topics, how many questions
    document.getElementById('results-meta').textContent = [
        ...sortedUnits.map(unit => resultsByUnit[unit].unitName),
        `${total} question${total === 1 ? '' : 's'}`
    ].join(' · ');

    // --- Topics: collapsed rows that can be compared without opening ---
    let htmlContent = '<h3 class="result-label results-topics-label">By topic</h3><div class="results-topics">';

    sortedUnits.forEach(unit => {
        const unitData = resultsByUnit[unit];
        const unitResults = unitData.results;
        const unitCorrect = unitResults.filter(r => r.is_correct).length;
        const unitTotal = unitResults.length;
        const unitAccuracy = unitTotal > 0 ? unitCorrect / unitTotal * 100 : 0;

        let unitPlotHTML = '';
        const withConfidence = unitResults.filter(r => r.confidence !== null && r.confidence !== undefined);
        if (withConfidence.length > 0) {
            const unitConfidence = withConfidence.reduce((sum, r) => sum + r.confidence, 0) / withConfidence.length;
            unitPlotHTML = dotPlotHTML([{ label: 'Confidence', value: unitConfidence }], unitAccuracy);
        }

        const unitTitle = unit !== '0' ? `Unit ${unit}: ${unitData.unitName}` : unitData.unitName;
        const unitMeta = `${unit !== '0' ? `Unit ${unit} · ` : ''}${unitTotal} question${unitTotal === 1 ? '' : 's'}`;
        // Topic notes need the unit the API knows (questions without one can't be grouped)
        const rawUnit = data.results[unitResults[0].originalIndex].unit;
        const topicAnchor = rawUnit != null && rawUnit !== '' ? `topic:${rawUnit}` : null;

        htmlContent += `
            <details class="unit-section">
                <summary class="unit-header">
                    <span class="unit-title"><h3>${escapeHtml(unitData.unitName)}</h3><small>${unitMeta}</small></span>
                    <span class="unit-bar" aria-hidden="true"><span style="width: ${unitAccuracy}%;"></span></span>
                    <span class="unit-score">${unitCorrect}/${unitTotal}<span class="visually-hidden"> correct</span></span>
                    ${topicPredictionChipHTML(topicPredictionsByUnit[unit])}
                    ${topicAnchor ? notePinButtonHTML(topicAnchor, { inSummary: true }) : ''}
                    <span class="unit-chevron" aria-hidden="true">▾</span>
                </summary>
                <div class="unit-details">
                    ${unitPlotHTML}
                    ${topicAnchor ? noteSlotHTML(topicAnchor, `Add a note about ${unitTitle}`) : ''}
                    <div class="questions-container">
        `;

        unitResults.forEach((result) => {
            const questionNum = result.originalIndex + 1;
            const hasQConfidence = result.confidence !== null && result.confidence !== undefined;
            const confidentMiss = !result.is_correct && hasQConfidence && result.confidence >= 70;
            const questionAnchor = `question:${result.question_id}`;
            const title = result.review && result.review.title ? result.review.title : `Question ${questionNum}`;

            htmlContent += `
                <details class="question-card">
                    <summary class="question-header">
                        <span class="result-mark ${result.is_correct ? 'is-correct' : 'is-incorrect'}" aria-hidden="true">${result.is_correct ? RESULT_CHECK_SVG : RESULT_CROSS_SVG}</span>
                        <span class="question-title"><span class="question-num">Q${questionNum}</span> ${title}<span class="visually-hidden">, ${result.is_correct ? 'correct' : 'incorrect'}</span>${confidentMiss ? '<span class="confident-miss">Confident miss</span>' : ''}</span>
                        <span class="question-confidence">${hasQConfidence ? `${result.confidence}% sure` : ''}</span>
                        ${notePinButtonHTML(questionAnchor, { small: true, inSummary: true })}
                    </summary>
                    <div class="question-content">
                        ${questionFeedbackHTML(result)}
                        ${noteSlotHTML(questionAnchor, `Add a note about Q${questionNum}`)}
                    </div>
                </details>
            `;
        });

        htmlContent += `
                    </div>
                </div>
            </details>
        `;
    });
    htmlContent += '</div>';

    const resultsDetails = document.getElementById('results-details');
    resultsDetails.innerHTML = htmlContent;

    // Render math with MathJax in results
    if (window.MathJax) {
        MathJax.typesetPromise([resultsDetails])
            .catch((err) => console.error('MathJax rendering error:', err));
    }

    // Notes are independent of the results above: a failure here never blocks them
    loadNotesForResults(data);
}


// Correct/incorrect marks, drawn so they look the same on every device
// (the ✓/✗ characters vary by font and can render as emoji on some phones)
const RESULT_CHECK_SVG = '<svg viewBox="0 0 16 16" focusable="false"><path d="M3 8.5l3.2 3L13 4.5"/></svg>';
const RESULT_CROSS_SVG = '<svg viewBox="0 0 16 16" focusable="false"><path d="M4 4l8 8M12 4l-8 8"/></svg>';


/**
 * Answer review for one question: the question, your answer vs. the correct one,
 * the explanation, and (if wrong) the misconception tied to your answer.
 *
 * @param {Object} result - one entry of data.results from the API
 * @returns {string} HTML
 */
function questionFeedbackHTML(result) {
    const newFormat = result.choices && Array.isArray(result.choices);
    const options = newFormat ? result.choices.map(c => c.text) : result.options;
    const userChoice = newFormat && result.user_answer !== null ? result.choices[result.user_answer] : null;
    const correctChoice = newFormat ? result.choices[result.correct_answer] : null;
    const userText = result.user_answer !== null && result.user_answer !== undefined
        ? options[result.user_answer] : 'Not answered';
    const correctText = options[result.correct_answer];

    let html = `
        <div class="question-feedback-content">
            <p class="feedback-question">${result.question_text}</p>
            <dl class="answer-list">
                ${result.is_correct
                    ? `<dt>Your answer</dt><dd class="answer-right">${userText} <span class="answer-tag">Correct</span></dd>`
                    : `<dt>Your answer</dt><dd class="answer-wrong">${userText}</dd>
                       <dt>Correct</dt><dd class="answer-right">${correctText}</dd>`}
            </dl>`;

    if (correctChoice && correctChoice.explanation) {
        html += `<p class="feedback-explanation">${correctChoice.explanation}</p>`;
    }
    if (!result.is_correct && userChoice && userChoice.misconception_id) {
        html += `<p class="feedback-misconception"><strong>Common misconception behind this answer:</strong> ${userChoice.explanation}</p>`;
    }
    if (result.review && result.review.learning_objective) {
        html += `<p class="feedback-meta"><strong>Learning objective:</strong> ${result.review.learning_objective}</p>`;
    }
    if (result.review && result.review.related_concepts && result.review.related_concepts.length > 0) {
        html += `<div class="concepts-container">${result.review.related_concepts
            .map(concept => `<span class="concept-tag">${concept}</span>`).join('')}</div>`;
    }
    return html + '</div>';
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
 * One or two plain sentences relating confidence to performance, built from the
 * same numbers and verdicts shown on the page (no new calculations).
 */
function plainLanguageSummary(data, accuracy, avgConfidence) {
    const parts = [`You answered ${data.score} of ${data.total} questions correctly (${formatPct(accuracy)}%).`];
    if (avgConfidence !== null) {
        const gap = avgConfidence - accuracy;
        const rounded = Math.round(gap);
        const relation = rounded === 0
            ? 'the same as your accuracy'
            : `${Math.abs(rounded)} percentage points ${rounded > 0 ? 'higher' : 'lower'} than your accuracy`;
        parts.push(`Your average confidence was ${formatPct(avgConfidence)}%, ${relation}: ${calibrationVerdict(gap).label.toLowerCase()}.`);
    }
    if (data.brier_score !== null && data.brier_score !== undefined) {
        parts.push(`Your Brier score was ${data.brier_score.toFixed(2)} (${brierVerdict(data.brier_score).label.toLowerCase()}; 0 is perfect, lower is better).`);
    }
    return parts.join(' ');
}


/** A percentage without a trailing ".0": 70, 66.7. */
function formatPct(value) {
    return String(Math.round(value * 10) / 10);
}


/**
 * One verdict for "confidence minus accuracy", used for the exam, each topic and
 * the Bias score, so the page never gives two different verdicts for one gap.
 *
 * @param {number} gapPts - average confidence minus accuracy, in percentage points
 * @returns {{cls: string, label: string}}
 */
function calibrationVerdict(gapPts) {
    const size = Math.abs(gapPts);
    if (size <= 5) return { cls: 'is-good', label: 'Well calibrated' };
    const direction = gapPts > 0 ? 'overconfident' : 'underconfident';
    return { cls: 'is-off', label: size <= 30 ? `Slightly ${direction}` : direction[0].toUpperCase() + direction.slice(1) };
}


/** "+8 pts over accuracy", "5 pts under accuracy" or "Matches accuracy". */
function gapText(gapPts) {
    const rounded = Math.round(gapPts);
    if (rounded === 0) return 'Matches accuracy';
    return `${rounded > 0 ? '+' : '−'}${Math.abs(rounded)} pts ${rounded > 0 ? 'over' : 'under'} accuracy`;
}


/** Brier score verdict (0 is perfect). */
function brierVerdict(brier) {
    if (brier <= 0.20) return { cls: 'is-good', label: 'Excellent' };
    if (brier <= 0.40) return { cls: 'is-good', label: 'Good' };
    if (brier <= 0.60) return { cls: 'is-off', label: 'Poor' };
    return { cls: 'is-bad', label: 'Very poor' };
}


/**
 * Dot plot on a shared 0–100 axis: each row's value against actual accuracy,
 * with the gap between them highlighted. The last row is always "Actual".
 *
 * @param {Array<{label: string, value: number}>} rows
 * @param {number} actual - accuracy, 0–100
 * @returns {string} HTML
 */
function dotPlotHTML(rows, actual) {
    const clamp = v => Math.max(0, Math.min(100, v));
    const a = clamp(actual);
    const rowHTML = (label, value, isActual) => {
        const v = clamp(value);
        const gap = isActual ? '' : `<span class="dp-gap" style="left: ${Math.min(v, a)}%; width: ${Math.abs(v - a)}%;"></span>`;
        return `
            <div class="dp-row${isActual ? ' is-actual' : ''}">
                <span class="dp-label">${label}</span>
                <span class="dp-track">${gap}<span class="dp-ref" style="left: ${a}%;"></span><span class="dp-dot" style="left: ${v}%;"></span></span>
                <span class="dp-value">${formatPct(value)}%</span>
            </div>`;
    };
    const summary = [...rows.map(r => `${r.label} ${formatPct(r.value)}%`), `actual ${formatPct(actual)}%`].join(', ');
    return `
        <div class="dot-plot" role="img" aria-label="${escapeAttr(summary)}">
            ${rows.map(r => rowHTML(r.label, r.value, false)).join('')}
            ${rowHTML('Actual', actual, true)}
            <div class="dp-axis" aria-hidden="true"><span></span><span class="dp-ticks"><span>0</span><span>50</span><span>100</span></span><span></span></div>
        </div>`;
}


/**
 * Prediction chip for a topic's summary row: "predicted 4", amber when it missed.
 *
 * @param {Object|undefined} topic - one entry of data.topic_predictions from the API
 * @returns {string} HTML ('' if no topic predictions were made for this exam)
 */
function topicPredictionChipHTML(topic) {
    if (!topic) return '';
    if (topic.predicted === null || topic.predicted === undefined) {
        return '<span class="prediction-chip">no prediction</span>';
    }
    const error = topic.prediction_error ?? (topic.predicted - topic.correct);
    if (error === 0) {
        return `<span class="prediction-chip">predicted ${topic.predicted} ✓<span class="visually-hidden"> (spot on)</span></span>`;
    }
    return `<span class="prediction-chip is-off">predicted ${topic.predicted}<span class="visually-hidden"> (${Math.abs(error)} too ${error > 0 ? 'high' : 'low'})</span></span>`;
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
    
    // Calibration is on by default for every new exam; turning it off is a choice each time
    state.calibration = true;
    document.getElementById('calibration-toggle').checked = true;
    updateCalibrationHint();
    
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
    
    // Start with no value: a preset (e.g. 50%) would anchor the student's estimate
    setConfidenceDraft(null);
    clearConfidenceError();
    
    // Show modal (it follows the answer choices, so Tab reaches it next)
    const wasOpen = state.pendingConfidence;
    document.getElementById('confidence-modal').style.display = 'block';
    state.pendingConfidence = true;
    if (!wasOpen) {
        announceExamStatus('Answer selected. Next, rate your confidence below the answer choices.');
        emitStep('confidence-shown');
    }
}


// ----------------------------------------------------------------------------
// Confidence inputs: a 0–100 slider and a number box that always agree.
// Neither has a value until the student sets one; both feed the same integer
// into handleConfidence(), so scoring is identical whichever is used.
// createConfidenceInput() is the component; the exam panel and the study's
// pre-test demonstration (study.js) both use it.
// ----------------------------------------------------------------------------

/**
 * Wire a slider and a number box into one confidence input.
 *
 * @param {Object} o
 * @param {HTMLInputElement} o.slider - range input, 0..100
 * @param {HTMLInputElement} o.number - number input, 0..100
 * @param {function(number|null)} [o.onChange] - called with each new value
 * @returns {{get: function(): (number|null), set: function((number|null), Object=)}}
 */
function createConfidenceInput({ slider, number, onChange = () => {} }) {
    let value = null; // integer 0..100, or null when not set yet

    /** Set (or clear, with null) the confidence shown by both controls. */
    function set(next, { from = null } = {}) {
        value = next;
        if (next === null) {
            slider.classList.add('is-unset');
            slider.value = 50; // hidden thumb; range inputs can't be empty
            slider.setAttribute('aria-valuetext', 'Not set');
            if (from !== 'number') number.value = '';
        } else {
            slider.classList.remove('is-unset');
            if (from !== 'slider') slider.value = next;
            slider.setAttribute('aria-valuetext', `${next} percent`);
            if (from !== 'number') number.value = next;
        }
        if (from) onChange(next);
    }

    slider.addEventListener('input', () => set(parseInt(slider.value, 10), { from: 'slider' }));
    number.addEventListener('input', () => {
        const typed = parseConfidenceInput(number.value);
        if (Number.isNaN(typed)) return; // keep the last valid value; the caller explains on confirm
        set(typed, { from: 'number' });
    });

    return { get: () => value, set };
}

let examConfidence = null; // the exam panel's confidence input (setupConfidenceInputs)

/** Parse the number box: an integer 0..100, null if empty, NaN if invalid. */
function parseConfidenceInput(raw) {
    const text = String(raw).trim();
    if (text === '') return null;
    if (!/^\d+$/.test(text)) return NaN;
    const value = Number(text);
    return value >= 0 && value <= 100 ? value : NaN;
}

/** Set (or clear, with null) the exam panel's confidence. */
function setConfidenceDraft(value) {
    examConfidence.set(value);
}

function showConfidenceError(message) {
    const error = document.getElementById('confidence-error');
    error.textContent = message;
    error.hidden = false;
    document.getElementById('confidence-number').setAttribute('aria-invalid', 'true');
}

function clearConfidenceError() {
    const error = document.getElementById('confidence-error');
    error.textContent = '';
    error.hidden = true;
    document.getElementById('confidence-number').removeAttribute('aria-invalid');
}

function setupConfidenceInputs() {
    examConfidence = createConfidenceInput({
        slider: document.getElementById('confidence-slider'),
        number: document.getElementById('confidence-number'),
        onChange: clearConfidenceError,
    });
}

/**
 * Confirm button / Enter: validate, then record the confidence.
 * Errors are shown next to the number box and focus goes there.
 */
function confirmConfidence() {
    if (!state.pendingConfidence) return;
    const number = document.getElementById('confidence-number');
    const typed = parseConfidenceInput(number.value);
    if (Number.isNaN(typed)) {
        showConfidenceError('Confidence must be a whole number from 0 to 100.');
        number.focus();
        return;
    }
    if (examConfidence.get() === null) {
        showConfidenceError('Enter your confidence from 0 to 100, or use the slider, then confirm.');
        number.focus();
        return;
    }
    handleConfidence(examConfidence.get());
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
    if (state.assessment) saveAssessmentDraft();
    
    // Hide modal
    hideConfidenceModal();
    document.getElementById('error-message').style.display = 'none';
    
    // The panel's button is gone: continue from the visible Next / Submit button
    const next = document.getElementById('next-btn');
    const submit = document.getElementById('submit-btn');
    (next.style.display !== 'none' ? next : submit).focus();
    announceExamStatus(`Confidence of ${confidence}% saved.`);
    emitStep('confidence-saved');
    
    console.log(`Confidence recorded: ${confidence}%`);
}


/**
 * Handle keyboard shortcuts.
 * Enter = Confirm topic predictions, confidence, or exam-level prediction (only when a panel is open)
 * 
 * @param {KeyboardEvent} event - Keyboard event
 */
function handleKeyboardShortcut(event) {
    // Only Enter, only inside the open panel, and never on a button or link
    // (those already act on Enter; elsewhere Enter must keep its usual meaning)
    if (event.key !== 'Enter' || event.target.closest('button, a, summary, textarea')) return;
    const inPanel = (id) => document.getElementById(id).contains(event.target);
    
    // Enter confirms the topic predictions when that panel is open
    if (state.pendingTopicPrediction && inPanel('topic-prediction-panel')) {
        if (event.key === 'Enter') {
            event.preventDefault();
            confirmTopicPredictions();
        }
        return;
    }
    
    // Enter confirms the exam-level prediction when that panel is open
    if (state.pendingPrediction && inPanel('prediction-panel')) {
        if (event.key === 'Enter') {
            event.preventDefault();
            const predictionValue = parseInt(document.getElementById('prediction-slider').value);
            handlePrediction(predictionValue);
        }
        return;
    }
    
    // Only handle shortcuts when confidence modal is open
    if (!state.pendingConfidence || !inPanel('confidence-modal')) {
        return;
    }
    
    event.preventDefault();
    confirmConfidence();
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
 * Check authentication status on page load.
 * If authenticated, shows home section. Otherwise shows login.
 * Pass showLanding = false to only load the user (an email link picks the screen).
 */
async function checkAuthStatus(showLanding = true) {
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
            if (showLanding) showSection('home-section', false);
        } else {
            // Not authenticated - show login
            if (showLanding) showSection('login-section', false);
            emitStep('auth', { user: null });
        }
    } catch (error) {
        console.error('Error checking auth status:', error);
        if (showLanding) showSection('login-section', false);
        emitStep('auth', { user: null });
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
            <span class="user-email">${escapeHtml(state.user.email)}</span>
            <button type="button" class="logout-link" data-logout>Logout</button>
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
    updateVerifyBanner();
    emitStep('auth', { user: state.user });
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
    setNotice('login-notice', '');
    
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
            
            // Update UI. During the study, study.js sends the participant to
            // their next onboarding stage instead of Practice.
            updateAuthStatus();
            if (!studyHandlesLanding()) showSection('home-section');
            
            // Clear form
            document.getElementById('login-form').reset();
        } else {
            const error = await response.json();
            errorDiv.textContent = error.detail || 'Login failed';
            errorDiv.style.display = 'block';
            document.getElementById('login-email').focus();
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
        errorDiv.textContent = 'Passwords do not match. Re-enter the same password in Confirm Password.';
        errorDiv.style.display = 'block';
        const confirmInput = document.getElementById('register-password-confirm');
        confirmInput.setAttribute('aria-invalid', 'true');
        confirmInput.focus();
        return;
    }
    document.getElementById('register-password-confirm').removeAttribute('aria-invalid');
    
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
        
        if (response.ok && studyHandlesLanding() && await signInAfterRegistering(email, password)) {
            // Study participant: signed in, and study.js moves on to the survey
            document.getElementById('register-form').reset();
        } else if (response.ok) {
            // Registration successful - show login form
            setNotice('login-notice', `Account created. We sent a link to ${email} to confirm your email. Log in to continue.`);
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
 * True while the evaluation study is running for a signed-out visitor or a
 * participant (study.js), which then decides where they land after signing in.
 */
function studyHandlesLanding() {
    return Boolean(window.calibrStudy && window.calibrStudy.isRunning());
}


/**
 * Sign a newly registered study participant straight in, so onboarding can
 * continue to the survey without a separate login.
 *
 * @returns {Promise<boolean>} false if signing in failed (the usual
 *          "Account created, log in" path is used instead)
 */
async function signInAfterRegistering(email, password) {
    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            credentials: 'include',
            body: JSON.stringify({ email, password })
        });
        if (!response.ok) return false;
        const data = await response.json();
        state.user = data.user;
        state.csrfToken = data.csrf_token;
        updateAuthStatus();
        return true;
    } catch (error) {
        return false;
    }
}


/**
 * Turn an error response body into readable text.
 * FastAPI validation errors arrive as a list of {msg}.
 */
function errorDetailText(error, fallback) {
    if (error && Array.isArray(error.detail)) {
        return error.detail.map(err => String(err.msg).replace(/^Value error, /, '')).join(', ');
    }
    return (error && error.detail) || fallback;
}


/**
 * Show (or with an empty message, clear) a status line such as #login-notice.
 */
function setNotice(id, message) {
    const el = document.getElementById(id);
    if (el) el.textContent = message;
}


function showFormError(errorDiv, message) {
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}


/**
 * Wire up the forgot-password, reset-password and email-verification screens.
 */
function setupAccountEmailFlows() {
    document.getElementById('show-forgot-password').addEventListener('click', (e) => {
        e.preventDefault();
        // Carry over an email already typed into the login form
        document.getElementById('forgot-email').value = document.getElementById('login-email').value;
        setNotice('forgot-notice', '');
        document.getElementById('forgot-error').style.display = 'none';
        showSection('forgot-password-section');
    });
    document.querySelectorAll('.back-to-login').forEach(link => link.addEventListener('click', (e) => {
        e.preventDefault();
        showSection('login-section');
    }));
    document.getElementById('reset-request-new').addEventListener('click', (e) => {
        e.preventDefault();
        setNotice('forgot-notice', '');
        showSection('forgot-password-section');
    });
    document.getElementById('forgot-password-form').addEventListener('submit', handleForgotPassword);
    document.getElementById('reset-password-form').addEventListener('submit', handleResetPassword);
    document.getElementById('resend-verification-btn').addEventListener('click', handleResendVerification);
    document.getElementById('verify-email-continue').addEventListener('click', () => {
        showSection(state.user ? 'home-section' : 'login-section');
    });
}


/**
 * Read a password reset or verification link (#reset-password?token=... or
 * #verify-email?token=...) and remove the token from the address bar so it
 * isn't left in browser history.
 */
function readEmailLink() {
    const match = window.location.hash.match(/^#(reset-password|verify-email)\?(.*)$/);
    if (!match) return null;
    const token = new URLSearchParams(match[2]).get('token');
    history.replaceState(null, '', window.location.pathname + window.location.search);
    return token ? { kind: match[1], token } : null;
}


function handleEmailLink(link) {
    if (link.kind === 'reset-password') {
        state.resetToken = link.token;
        document.getElementById('reset-password-form').reset();
        document.getElementById('reset-error').style.display = 'none';
        showSection('reset-password-section');
    } else {
        verifyEmail(link.token);
    }
}


async function handleForgotPassword(e) {
    e.preventDefault();
    const email = document.getElementById('forgot-email').value;
    const errorDiv = document.getElementById('forgot-error');
    const submitBtn = e.target.querySelector('button[type="submit"]');

    submitBtn.disabled = true;
    submitBtn.textContent = 'Sending...';
    errorDiv.style.display = 'none';
    setNotice('forgot-notice', '');

    try {
        const response = await fetch(`${API_BASE}/auth/forgot-password`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email })
        });
        const data = await response.json();
        if (response.ok) {
            setNotice('forgot-notice', `${data.message} Check your inbox (and spam folder). The link works for a limited time.`);
        } else {
            showFormError(errorDiv, errorDetailText(data, 'Could not send the reset link. Please try again.'));
            document.getElementById('forgot-email').focus();
        }
    } catch (error) {
        console.error('Forgot password error:', error);
        showFormError(errorDiv, 'Network error. Please try again.');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Send reset link';
    }
}


async function handleResetPassword(e) {
    e.preventDefault();
    const password = document.getElementById('reset-password').value;
    const confirmInput = document.getElementById('reset-password-confirm');
    const errorDiv = document.getElementById('reset-error');
    const submitBtn = e.target.querySelector('button[type="submit"]');

    if (password !== confirmInput.value) {
        showFormError(errorDiv, 'Passwords do not match. Re-enter the same password in Confirm new password.');
        confirmInput.setAttribute('aria-invalid', 'true');
        confirmInput.focus();
        return;
    }
    confirmInput.removeAttribute('aria-invalid');

    if (!state.resetToken) {
        showFormError(errorDiv, 'This page needs the link from your reset email. Request a new link to continue.');
        return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = 'Saving...';
    errorDiv.style.display = 'none';

    try {
        const response = await fetch(`${API_BASE}/auth/reset-password`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ token: state.resetToken, password })
        });
        const data = await response.json();
        if (response.ok) {
            // The server logged out every session, including this one
            state.resetToken = null;
            state.user = null;
            state.csrfToken = null;
            updateAuthStatus();
            e.target.reset();
            setNotice('login-notice', 'Your password has been changed. Log in with your new password.');
            showSection('login-section');
        } else {
            if (response.status === 400) state.resetToken = null; // token is spent or expired
            showFormError(errorDiv, errorDetailText(data, 'Could not reset the password. Please try again.'));
            document.getElementById('reset-password').focus();
        }
    } catch (error) {
        console.error('Reset password error:', error);
        showFormError(errorDiv, 'Network error. Please try again.');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Set new password';
    }
}


async function verifyEmail(token) {
    const status = document.getElementById('verify-email-status');
    const continueBtn = document.getElementById('verify-email-continue');
    status.textContent = 'Confirming your email…';
    continueBtn.hidden = true;
    showSection('verify-email-section');

    try {
        const response = await fetch(`${API_BASE}/auth/verify-email`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ token })
        });
        const data = await response.json();
        if (response.ok) {
            status.textContent = 'Thanks, your email is confirmed.';
            if (state.user) {
                state.user.email_verified = true;
                updateVerifyBanner();
            }
        } else {
            status.textContent = errorDetailText(data, 'This verification link is invalid or has expired.');
        }
    } catch (error) {
        console.error('Verify email error:', error);
        status.textContent = 'Network error. Please open the link again.';
    }
    continueBtn.textContent = state.user ? 'Continue to practice' : 'Continue to login';
    continueBtn.hidden = false;
}


/**
 * Show the "confirm your email" banner to logged-in users who haven't yet.
 */
function updateVerifyBanner() {
    const banner = document.getElementById('verify-banner');
    if (!banner) return;
    const needsVerify = !!(state.user && !state.user.email_verified);
    banner.hidden = !needsVerify;
    if (needsVerify) {
        document.getElementById('verify-banner-email').textContent = state.user.email;
    } else {
        setNotice('verify-banner-status', '');
    }
}


async function handleResendVerification() {
    const btn = document.getElementById('resend-verification-btn');
    btn.disabled = true;
    setNotice('verify-banner-status', '');
    try {
        const response = await fetch(`${API_BASE}/auth/resend-verification`, {
            method: 'POST',
            headers: { 'X-CSRF-Token': state.csrfToken || '' },
            credentials: 'include'
        });
        const data = await response.json();
        setNotice('verify-banner-status', response.ok
            ? data.message
            : errorDetailText(data, 'Could not send a new link. Please try again later.'));
    } catch (error) {
        console.error('Resend verification error:', error);
        setNotice('verify-banner-status', 'Network error. Please try again.');
    } finally {
        btn.disabled = false;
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
                    <div style="grid-column: 1 / -1; text-align: center; color: var(--studio-muted);">
                        No completed exams yet. Take an exam to see your statistics!
                    </div>
                `;
            } else {
                // Confidence and Brier come only from exams with calibration on
                const fmt = (v, digits) => (v === null || v === undefined ? 'N/A' : v.toFixed(digits));
                const calibrated = stats.calibrated_exams ?? stats.total_exams;
                const coverage = calibrated < stats.total_exams
                    ? `<div class="stat-note">From ${calibrated} of ${stats.total_exams} exams</div>`
                    : '';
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
                        <div class="stat-value">${fmt(stats.average_confidence, 1)}${stats.average_confidence == null ? '' : '<span class="stat-unit">%</span>'}</div>
                        ${coverage}
                    </div>
                    <div class="stat-item">
                        <div class="stat-label">Brier Score</div>
                        <div class="stat-value">${fmt(stats.average_brier_score, 3)}</div>
                        ${coverage}
                    </div>
                `;
            }
        } else {
            summaryDiv.innerHTML = '<div style="color: var(--studio-bad);">Failed to load statistics</div>';
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
        summaryDiv.innerHTML = '<div style="color: var(--studio-bad);">Error loading statistics</div>';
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
            historyList.innerHTML = '<div style="color: var(--studio-bad);">Failed to load exam history</div>';
        }
    } catch (error) {
        console.error('Error loading exam history:', error);
        historyList.innerHTML = '<div style="color: var(--studio-bad);">Error loading exam history</div>';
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
        <button type="button" class="history-item" data-exam-id="${Number(exam.id)}">
            <span class="history-item-header">
                <span class="history-item-date">${dateStr}</span>
                <span class="history-item-score ${scoreClass}"><span class="visually-hidden">Score </span>${scoreDisplay}</span>
            </span>
            <span class="history-item-details">
                <span>${exam.total_questions} questions</span>
                ${exam.is_guided ? '<span aria-hidden="true">•</span><span class="history-guided">Guided practice</span>' : ''}
                ${exam.calibration_enabled === false ? '<span aria-hidden="true">•</span><span class="history-calibration-off">Accuracy only</span>' : ''}
                ${exam.predicted_score !== null && exam.predicted_score !== undefined
                    ? `<span aria-hidden="true">•</span><span>Predicted ${exam.predicted_score}/${exam.total_questions}</span>`
                    : ''}
                <span class="visually-hidden">. View results</span>
            </span>
        </button>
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
            emitStep('results', { data: results, fresh: false });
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
let lastTrends = null; // kept so charts can be redrawn in the new theme's colors

/** Chart colors, read from the active theme's CSS tokens. */
function chartColors() {
    const css = getComputedStyle(document.documentElement);
    const v = (name) => css.getPropertyValue(name).trim();
    return {
        ink: v('--studio-ink'),
        muted: v('--studio-muted'),
        grid: v('--studio-line-strong'),
        good: v('--studio-good'),
        accent: v('--studio-forest'),
        amber: v('--studio-amber'),
        purple: v('--studio-chart-purple')
    };
}

/** '#rrggbb' or '#rgb' plus alpha -> 'rgba(...)' for translucent chart fills. */
function withAlpha(hex, alpha) {
    let h = hex.replace('#', '');
    if (h.length === 3) h = h.split('').map(ch => ch + ch).join('');
    const n = parseInt(h, 16);
    return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
}

document.addEventListener('calibr:themechange', () => {
    if (lastTrends && performanceChart) {
        renderPerformanceChart(lastTrends);
        renderCalibrationChart(lastTrends);
    }
});

async function loadPerformanceCharts() {
    const chartSection = document.getElementById('performance-history');
    
    try {
        const response = await fetch(`${API_BASE}/exams/trends`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const data = await response.json();
            const trends = data.trends;
            emitStep('history', { trendCount: trends ? trends.length : 0 });
            
            lastTrends = trends && trends.length >= 2 ? trends : null;
            if (trends && trends.length >= 2) {
                // Show chart section
                chartSection.style.display = 'block';
                
                // Set up chart toggle buttons
                setupChartToggle();
                
                // Render both charts, plus the same numbers as a table
                renderPerformanceChart(trends);
                renderCalibrationChart(trends);
                renderChartDataTable(trends);
                renderCalibrationCoverage(trends);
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
let chartToggleReady = false;
function setupChartToggle() {
    if (chartToggleReady) return; // showHistory() runs on every visit
    chartToggleReady = true;
    const performanceBtn = document.getElementById('show-performance-chart');
    const calibrationBtn = document.getElementById('show-calibration-chart');
    const performanceContainer = document.getElementById('performance-chart-container');
    const calibrationContainer = document.getElementById('calibration-chart-container');
    const performanceExplanation = document.getElementById('performance-explanation');
    const calibrationExplanation = document.getElementById('calibration-explanation');
    
    performanceBtn.addEventListener('click', () => {
        performanceBtn.classList.add('active');
        calibrationBtn.classList.remove('active');
        performanceBtn.setAttribute('aria-pressed', 'true');
        calibrationBtn.setAttribute('aria-pressed', 'false');
        performanceContainer.style.display = 'block';
        calibrationContainer.style.display = 'none';
        performanceExplanation.style.display = 'block';
        calibrationExplanation.style.display = 'none';
    });
    
    calibrationBtn.addEventListener('click', () => {
        calibrationBtn.classList.add('active');
        performanceBtn.classList.remove('active');
        calibrationBtn.setAttribute('aria-pressed', 'true');
        performanceBtn.setAttribute('aria-pressed', 'false');
        calibrationContainer.style.display = 'block';
        performanceContainer.style.display = 'none';
        calibrationExplanation.style.display = 'block';
        performanceExplanation.style.display = 'none';
    });
}


/**
 * Under the calibration charts: say which exams they cover when some were
 * taken with calibration off (those exams keep their number but have no point).
 */
function renderCalibrationCoverage(trends) {
    const note = document.getElementById('calibration-coverage');
    const calibrated = trends.filter(t => t.calibration_enabled !== false).length;
    note.hidden = calibrated === trends.length;
    note.textContent = calibrated === 0
        ? 'None of your exams had calibration on, so there is nothing to plot yet.'
        : `Based on ${calibrated} of ${trends.length} exams. Exams taken with calibration off have no point here.`;
}


/**
 * Text alternative for the history charts: one row per exam with every plotted value.
 */
function renderChartDataTable(trends) {
    const fmt = (v, digits) => (v === null || v === undefined ? '—' : Number(v).toFixed(digits));
    const signed = (v) => (v === null || v === undefined ? '—' : `${v > 0 ? '+' : v < 0 ? '−' : ''}${Math.abs(v).toFixed(3)}`);
    const rows = trends.map(t => `
        <tr>
            <th scope="row">Exam ${escapeHtml(t.exam_number)}${t.calibration_enabled === false ? ' <small>(calibration off)</small>' : ''}</th>
            <td>${fmt(t.accuracy, 1)}%</td>
            <td>${fmt(t.average_confidence, 1)}%</td>
            <td>${t.predicted_percentage === null || t.predicted_percentage === undefined ? '—' : `${fmt(t.predicted_percentage, 1)}%`}</td>
            <td>${fmt(t.brier_score, 3)}</td>
            <td>${signed(t.bias_score)}</td>
        </tr>`).join('');
    document.getElementById('chart-data-table').innerHTML = `
        <table class="results-table">
            <caption class="visually-hidden">Performance and calibration for each exam, oldest first</caption>
            <thead><tr>
                <th scope="col">Exam</th><th scope="col">Accuracy</th><th scope="col">Avg. confidence</th>
                <th scope="col">Predicted score</th><th scope="col">Brier score (lower is better)</th>
                <th scope="col">Bias (+ over, − under)</th>
            </tr></thead>
            <tbody>${rows}</tbody>
        </table>`;
}


/**
 * Render performance chart (accuracy and confidence).
 */
function renderPerformanceChart(trends) {
    const canvas = document.getElementById('performance-chart');
    const ctx = canvas.getContext('2d');
    const c = chartColors();
    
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
                    borderColor: c.good,
                    backgroundColor: 'rgba(40, 167, 69, 0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true
                },
                {
                    label: 'Average Confidence (%)',
                    data: confidence,
                    borderColor: c.accent,
                    backgroundColor: 'rgba(74, 158, 255, 0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    spanGaps: true, // exams with calibration off have no confidence
                    fill: true
                },
                // Exam-level predicted score (only exams with a prediction have points)
                ...(hasPredictions ? [{
                    label: 'Predicted Score (%)',
                    data: predicted,
                    borderColor: c.amber,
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
                        color: c.ink,
                        padding: 15,
                        font: {
                            size: 12
                        }
                    }
                },
                title: {
                    display: true,
                    text: 'Performance Over Time',
                    color: c.ink,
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
                    borderColor: c.grid,
                    borderWidth: 1,
                    padding: 12,
                    displayColors: true
                }
            },
            scales: {
                x: {
                    grid: {
                        color: c.grid
                    },
                    ticks: {
                        color: c.muted
                    }
                },
                y: {
                    min: 0,
                    max: 100,
                    grid: {
                        color: c.grid
                    },
                    ticks: {
                        color: c.muted,
                        callback: function(value) {
                            return value + '%';
                        }
                    },
                    title: {
                        display: true,
                        text: 'Percentage (%)',
                        color: c.muted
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
    const c = chartColors();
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
                color: c.ink,
                font: { size: 14, weight: 'bold' },
                padding: { bottom: subtitle ? 2 : 10 }
            },
            subtitle: {
                display: Boolean(subtitle),
                text: subtitle || '',
                align: 'start',
                color: c.muted,
                font: { size: 12 },
                padding: { bottom: 10 }
            },
            tooltip: {
                backgroundColor: 'rgba(0, 0, 0, 0.8)',
                titleColor: '#fff',
                bodyColor: '#fff',
                borderColor: c.grid,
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
                grid: { color: c.grid },
                // Labels are always laid out (so both charts reserve the same
                // edge padding and line up), but hidden on the upper chart.
                ticks: {
                    color: showXLabels ? c.muted : 'transparent'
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
    const c = chartColors();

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
                borderColor: c.amber,
                backgroundColor: withAlpha(c.amber, 0.12),
                borderWidth: 2,
                tension: 0.3,
                spanGaps: true, // exams with calibration off have no point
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
                grid: { color: c.grid },
                ticks: { color: c.amber, callback: (value) => value.toFixed(2) }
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
                borderColor: c.purple,
                borderWidth: 2,
                tension: 0.3,
                spanGaps: true, // exams with calibration off have no point
                fill: {
                    target: 'origin',
                    above: withAlpha(c.amber, 0.15),  // overconfident
                    below: withAlpha(c.accent, 0.15)    // underconfident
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
                    color: (ctx) => ctx.tick.value === 0 ? c.ink : c.grid,
                    lineWidth: (ctx) => ctx.tick.value === 0 ? 1.5 : 1
                },
                ticks: {
                    color: c.purple,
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


// ============================================================================
// Assessment Notes (results page)
// ============================================================================
//
// Free-form notes on one exam attempt, each optionally "related to" one result.
// Associations nest like the results page: the assessment (general, overall
// accuracy, confidence & calibration) > a topic (unit) > a question (by its
// stable question id). Stored server-side per attempt.

const NOTE_FIXED_ASSOCIATIONS = [
    { value: 'general', label: 'General Assessment', pickerLabel: 'General' },
    { value: 'accuracy', label: 'Overall Accuracy', pickerLabel: 'Overall accuracy' },
    { value: 'calibration', label: 'Confidence & Calibration', pickerLabel: 'Confidence & calibration' }
];

/** The assessment-level choices for this attempt: no "calibration" when it was taken with calibration off. */
function noteFixedAssociations() {
    return notesState.calibrationEnabled
        ? NOTE_FIXED_ASSOCIATIONS
        : NOTE_FIXED_ASSOCIATIONS.filter(o => o.value !== 'calibration');
}

const notesState = {
    examId: null,          // Attempt whose notes are shown
    calibrationEnabled: true, // false when the attempt was taken with calibration off
    notes: [],             // Saved notes for that attempt
    topics: [],            // [{unit, name, title, questions: [{value, number, title, isCorrect, confidence}]}]
    metricHints: {},       // association value -> short figure shown in the picker (e.g. '6 / 10')
    drafts: {},            // examId -> {content, association, inline: {anchor: {open, content}}}: unsaved writing
    editing: null,         // {noteId, mode: 'edit'|'move', content, association} while a note is edited or moved
    confirmingDelete: null, // noteId awaiting delete confirmation
    busy: false            // A save/update/delete request is in flight
};


/**
 * Encode an API association as a picker value, and back:
 * 'general' | 'accuracy' | 'calibration' | 'topic:<unit>' | 'question:<id>'.
 */
function associationToValue(association) {
    if (!association || !association.type) return 'general';
    if (association.type === 'question' || association.type === 'topic') {
        return `${association.type}:${association.id}`;
    }
    return association.type;
}

function valueToAssociation(value) {
    for (const type of ['question', 'topic']) {
        if (value && value.startsWith(`${type}:`)) return { type, id: value.slice(type.length + 1) };
    }
    return { type: value || 'general', id: null };
}


/** Where a picker value sits in the tree: {topic, question} (either may be null). */
function locateAssociation(value) {
    for (const topic of notesState.topics) {
        if (value === `topic:${topic.unit}`) return { topic, question: null };
        const question = topic.questions.find(q => q.value === value);
        if (question) return { topic, question };
    }
    return { topic: null, question: null };
}


/**
 * The chosen association as breadcrumb segments, from the assessment down.
 * Each segment: {text, spoken}. The last one is the selected item.
 */
function associationPath(value) {
    const fixed = NOTE_FIXED_ASSOCIATIONS.find(o => o.value === value);
    if (fixed) return [{ text: 'Assessment', spoken: 'Assessment' }, { text: fixed.pickerLabel, spoken: fixed.pickerLabel }];
    const { topic, question } = locateAssociation(value);
    if (!topic) {
        const type = valueToAssociation(value).type;
        return [{ text: 'Assessment', spoken: 'Assessment' }, { text: type === 'topic' ? 'Topic' : 'Question', spoken: type }];
    }
    if (!question) return [{ text: 'Assessment', spoken: 'Assessment' }, { text: topic.title, spoken: topic.title }];
    return [
        { text: 'Assessment', spoken: 'Assessment' },
        { text: topic.short, spoken: topic.short },
        { text: `Q${question.number}: ${question.title}`, spoken: `Question ${question.number}, ${question.title}` }
    ];
}


/** Label shown on a saved note's chip. */
function associationLabel(association) {
    const value = associationToValue(association);
    const fixed = NOTE_FIXED_ASSOCIATIONS.find(o => o.value === value);
    if (fixed) return fixed.label;
    const { topic, question } = locateAssociation(value);
    if (!topic) return association.type === 'topic' ? 'Topic' : 'Question';
    return question ? `${topic.short} › Q${question.number}: ${question.title}` : topic.title;
}


/** Plain-text, shortened description of a question for the picker. */
function shortQuestionDescription(result) {
    if (result.review && result.review.title) return result.review.title;
    const div = document.createElement('div');
    div.innerHTML = result.question_text || '';
    const text = (div.textContent || '').replace(/\s+/g, ' ').trim();
    return text.length > 60 ? `${text.slice(0, 57).trimEnd()}…` : text;
}


/**
 * Build the picker tree from the results payload: topics in the same order as
 * the results page, each with its questions numbered as on that page.
 */
function buildAssociationTree(data) {
    const byUnit = new Map();
    (data.results || []).forEach((result, index) => {
        const unit = result.unit != null && result.unit !== '' ? String(result.unit) : '';
        if (!byUnit.has(unit)) {
            const name = result.unit_name || 'Uncategorized';
            byUnit.set(unit, {
                unit,
                name,
                title: unit ? `Unit ${unit} · ${name}` : name,
                short: unit ? `Unit ${unit}` : name,
                questions: []
            });
        }
        byUnit.get(unit).questions.push({
            value: `question:${result.question_id}`,
            number: index + 1,
            title: shortQuestionDescription(result) || `Question ${index + 1}`,
            isCorrect: Boolean(result.is_correct),
            confidence: result.confidence
        });
    });
    const sortKey = unit => (/^\d+$/.test(unit) ? [0, parseInt(unit, 10), ''] : [1, 0, unit || '￿']);
    return [...byUnit.values()].sort((a, b) => {
        const ka = sortKey(a.unit), kb = sortKey(b.unit);
        return ka[0] - kb[0] || ka[1] - kb[1] || ka[2].localeCompare(kb[2]);
    });
}


// ----------------------------------------------------------------------------
// "Related to" picker: Assessment > Topic > Question
// ----------------------------------------------------------------------------
//
// A button shows the chosen path as a breadcrumb. It opens a panel with two
// columns: the assessment-level choices and topics on the left, and the open
// topic's "Whole topic" + questions on the right. On narrow screens the panel
// shows one level at a time with a back row. Keyboard: arrows move, → opens a
// topic, ← goes back, Enter/Space selects, Esc closes.

const PICKER_NARROW = window.matchMedia('(max-width: 600px)');
let pickerCount = 0;

// One set of listeners for every picker on the page (pickers in the notes list
// are rebuilt on each render, so they don't add their own)
function eachAssociationPicker(fn) {
    document.querySelectorAll('.assoc-picker').forEach(host => host.assocPicker && fn(host.assocPicker));
}
document.addEventListener('click', (e) => eachAssociationPicker(p => p.closeIfOutside(e)));
PICKER_NARROW.addEventListener?.('change', () => eachAssociationPicker(p => p.relayout()));

function createAssociationPicker(host, { value = 'general', labelledBy, onChange } = {}) {
    const uid = `assoc-picker-${++pickerCount}`;
    const st = { value, open: false, topic: null, level: 'root' };
    const narrow = () => PICKER_NARROW.matches;
    host.classList.add('assoc-picker');

    const findTopic = unit => notesState.topics.find(t => t.unit === unit);

    function optionHTML({ key, main, aside = '', selected = false, opens = false, isOpen = false, extraClass = '' }) {
        return `<button type="button" class="assoc-opt${isOpen ? ' is-open' : ''}${extraClass}" data-key="${escapeAttr(key)}"
                role="option" aria-selected="${selected}"${opens ? ' aria-haspopup="listbox"' : ''} tabindex="-1">
            <span class="assoc-check" aria-hidden="true">${selected ? '✓' : ''}</span>
            <span class="assoc-main">${main}</span>
            <span class="assoc-aside">${aside}${opens ? '<span aria-hidden="true"> ›</span>' : ''}</span>
        </button>`;
    }

    function rootColumnHTML() {
        const { topic: selectedTopic } = locateAssociation(st.value);
        let html = `<div class="assoc-col" data-col="root" role="listbox" aria-label="Assessment">
            <div class="assoc-col-head">Assessment</div>`;
        noteFixedAssociations().forEach(o => {
            html += optionHTML({
                key: `a:${o.value}`, main: escapeHtml(o.pickerLabel),
                aside: escapeHtml(notesState.metricHints[o.value] || ''), selected: st.value === o.value
            });
        });
        if (notesState.topics.length) {
            html += `<div class="assoc-group" aria-hidden="true">Topics</div>`;
            notesState.topics.forEach(t => {
                const right = t.questions.filter(q => q.isCorrect).length;
                const contains = selectedTopic === t;
                html += optionHTML({
                    key: `t:${t.unit}`,
                    main: contains ? `<strong>${escapeHtml(t.title)}</strong>` : escapeHtml(t.title),
                    aside: `<span class="visually-hidden">${right} of ${t.questions.length} correct</span><span aria-hidden="true">${right}/${t.questions.length}</span>`,
                    opens: true, isOpen: !narrow() && st.topic === t.unit
                });
            });
        }
        return html + '</div>';
    }

    function topicColumnHTML() {
        const t = findTopic(st.topic);
        if (!t) {
            return `<div class="assoc-col" data-col="topic"><p class="assoc-empty">Choose a topic to see its questions.</p></div>`;
        }
        const right = t.questions.filter(q => q.isCorrect).length;
        let html = `<div class="assoc-col" data-col="topic" role="listbox" aria-label="${escapeAttr(t.title)}">`;
        if (narrow()) {
            html += `<button type="button" class="assoc-opt assoc-back" data-key="back" tabindex="-1">
                <span aria-hidden="true">‹</span><span class="assoc-main">Assessment</span><span></span></button>`;
        }
        html += `<div class="assoc-col-head"><span>${escapeHtml(t.title)}</span>
            <span class="assoc-col-score">${right} of ${t.questions.length} correct</span></div>`;
        // Questions without a unit can't be grouped as a topic, only picked one by one
        if (t.unit) {
            html += optionHTML({ key: `T:${t.unit}`, main: 'Whole topic', selected: st.value === `topic:${t.unit}` });
            html += `<div class="assoc-group" aria-hidden="true">Questions</div>`;
        }
        t.questions.forEach(q => {
            const confidence = q.confidence != null ? ` ${q.confidence}%` : '';
            html += optionHTML({
                key: `q:${q.value}`,
                main: `<span class="assoc-qnum">Q${q.number}</span>${escapeHtml(q.title)}`,
                aside: `<span class="${q.isCorrect ? 'assoc-ok' : 'assoc-wrong'}" aria-hidden="true">${q.isCorrect ? '✓' : '✗'}</span>`
                    + `<span class="visually-hidden">${q.isCorrect ? 'correct' : 'incorrect'}${confidence ? `, confidence${confidence}` : ''}</span>`
                    + `<span aria-hidden="true">${confidence}</span>`,
                selected: st.value === q.value
            });
        });
        return html + '</div>';
    }

    function columnsHTML() {
        if (narrow()) return st.level === 'topic' ? topicColumnHTML() : rootColumnHTML();
        return rootColumnHTML() + topicColumnHTML();
    }

    function render(focusKey) {
        const path = associationPath(st.value);
        const crumbs = path.map((seg, i) => `${i ? '<span class="assoc-crumb-sep" aria-hidden="true">›</span>' : ''}`
            + `<span class="assoc-crumb${i === path.length - 1 ? ' is-leaf' : ''}">${escapeHtml(seg.text)}</span>`).join('');
        const spoken = path.map(seg => seg.spoken).join(', ');
        host.innerHTML = `
            <div class="assoc-control">
                <button type="button" class="assoc-trigger" id="${uid}-trigger" aria-haspopup="listbox"
                    aria-expanded="${st.open}" aria-controls="${uid}-panel"
                    aria-labelledby="${labelledBy ? `${labelledBy} ` : ''}${uid}-trigger-text">
                    <span class="assoc-crumbs" aria-hidden="true">${crumbs}</span>
                    <span class="visually-hidden" id="${uid}-trigger-text">${escapeHtml(spoken)}</span>
                    <span class="assoc-caret" aria-hidden="true">▾</span>
                </button>
                ${st.value !== 'general' ? `<button type="button" class="assoc-clear" data-clear aria-label="Reset to General" title="Reset to General">×</button>` : ''}
            </div>
            ${st.open ? `<div class="assoc-panel${narrow() ? ' is-narrow' : ''}" id="${uid}-panel"><div class="assoc-cols">${columnsHTML()}</div></div>` : ''}`;
        keepPanelOnScreen();
        focus(focusKey);
    }

    /** Shift the floating panel left if it would run past the right edge of the window. */
    function keepPanelOnScreen() {
        const panel = host.querySelector('.assoc-panel:not(.is-narrow)');
        if (!panel) return;
        const gutter = 16;
        const overflow = panel.getBoundingClientRect().right - (document.documentElement.clientWidth - gutter);
        if (overflow > 0) {
            const room = host.getBoundingClientRect().left - gutter;
            panel.style.left = `${-Math.max(0, Math.min(overflow, room))}px`;
        }
    }

    /** Re-render only the panel's columns (keeps the trigger and scroll position stable). */
    function renderColumns(focusKey) {
        const cols = host.querySelector('.assoc-cols');
        if (!cols) return render(focusKey);
        const rootScroll = cols.querySelector('[data-col="root"]')?.scrollTop || 0;
        cols.innerHTML = columnsHTML();
        const root = cols.querySelector('[data-col="root"]');
        if (root) root.scrollTop = rootScroll;
        focus(focusKey);
    }

    function focus(key) {
        if (!key) return;
        if (key === 'trigger') { host.querySelector('.assoc-trigger')?.focus(); return; }
        const target = host.querySelector(`.assoc-opt[data-key="${CSS.escape(key)}"]`)
            || host.querySelector('.assoc-panel .assoc-opt');
        if (target) {
            target.focus();
            target.scrollIntoView?.({ block: 'nearest' });
        }
    }

    /** Key of the option holding the current value, once the panel shows it. */
    function currentKey() {
        if (st.value.startsWith('question:')) return `q:${st.value}`;
        if (st.value.startsWith('topic:')) return `T:${st.value.slice(6)}`;
        return `a:${st.value}`;
    }

    function open() {
        const { topic } = locateAssociation(st.value);
        st.topic = topic ? topic.unit : (notesState.topics[0] ? notesState.topics[0].unit : null);
        st.level = narrow() && topic ? 'topic' : 'root';
        st.open = true;
        render(currentKey());
    }

    function close(returnFocus = true) {
        if (!st.open) return;
        st.open = false;
        render(returnFocus ? 'trigger' : null);
    }

    function choose(value) {
        const changed = value !== st.value;
        st.value = value;
        st.open = false;
        render('trigger');
        if (changed && onChange) onChange(value);
    }

    function openTopic(unit, focusKey) {
        st.topic = unit;
        st.level = 'topic';
        renderColumns(focusKey);
    }

    host.addEventListener('click', (e) => {
        if (e.target.closest('[data-clear]')) {
            choose('general');
            return;
        }
        if (e.target.closest('.assoc-trigger')) {
            st.open ? close() : open();
            return;
        }
        const option = e.target.closest('.assoc-opt');
        if (!option) return;
        const key = option.dataset.key;
        const kind = key.slice(0, 1), id = key.slice(2);
        if (key === 'back') { st.level = 'root'; renderColumns(`t:${st.topic}`); }
        else if (kind === 'a') choose(id);
        else if (kind === 't') openTopic(id, narrow() ? null : key);
        else if (kind === 'T') choose(`topic:${id}`);
        else if (kind === 'q') choose(id);
        if (kind === 't' && narrow()) focus(findTopic(id)?.unit ? `T:${id}` : 'back');
    });

    // Pointing at a topic shows its questions (two-column layout only)
    host.addEventListener('mouseover', (e) => {
        if (!st.open || narrow()) return;
        const option = e.target.closest('.assoc-opt[data-key^="t:"]');
        if (option && st.topic !== option.dataset.key.slice(2)) {
            st.topic = option.dataset.key.slice(2);
            renderColumns();
        }
    });

    host.addEventListener('keydown', (e) => {
        if (!st.open) {
            if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && e.target.closest('.assoc-trigger')) {
                e.preventDefault();
                open();
            }
            return;
        }
        if (e.key === 'Escape') {
            e.preventDefault();
            e.stopPropagation(); // don't also cancel a note edit
            close();
            return;
        }
        const option = e.target.closest('.assoc-opt');
        if (!option) {
            if (e.key === 'ArrowDown') { e.preventDefault(); focus(currentKey()); }
            return;
        }
        const column = option.closest('.assoc-col');
        const options = [...column.querySelectorAll('.assoc-opt')];
        const index = options.indexOf(option);
        const key = option.dataset.key;
        if (e.key === 'ArrowDown') { e.preventDefault(); options[Math.min(index + 1, options.length - 1)].focus(); }
        else if (e.key === 'ArrowUp') { e.preventDefault(); options[Math.max(index - 1, 0)].focus(); }
        else if (e.key === 'Home') { e.preventDefault(); options[0].focus(); }
        else if (e.key === 'End') { e.preventDefault(); options[options.length - 1].focus(); }
        else if (e.key === 'ArrowRight' && key.startsWith('t:')) {
            e.preventDefault();
            const unit = key.slice(2);
            const first = findTopic(unit)?.unit ? `T:${unit}` : `q:${findTopic(unit)?.questions[0]?.value}`;
            openTopic(unit, first);
        } else if (e.key === 'ArrowLeft' && column.dataset.col === 'topic') {
            e.preventDefault();
            st.level = 'root';
            renderColumns(`t:${st.topic}`);
        }
    });

    // Close when focus or a click leaves the picker
    host.addEventListener('focusout', (e) => {
        if (st.open && e.relatedTarget && !host.contains(e.relatedTarget)) close(false);
    });
    // Hooks for the shared document/viewport listeners below
    host.assocPicker = {
        // composedPath, not contains(): the clicked element may already have been re-rendered away
        closeIfOutside(event) { if (st.open && !event.composedPath().includes(host)) close(false); },
        relayout() {
            if (!st.open) return;
            st.level = narrow() && locateAssociation(st.value).topic ? 'topic' : 'root';
            render();
        }
    };

    render();
    return {
        get value() { return st.value; },
        set(value) { st.value = value; st.open = false; render(); },
        refresh() { render(); }
    };
}


/**
 * Call a notes endpoint. Returns parsed JSON (or null for 204); throws an Error
 * carrying the API's message on failure.
 */
async function notesRequest(path, options = {}) {
    const response = await fetch(`${API_BASE}/exams/${notesState.examId}/notes${path}`, {
        credentials: 'include',
        ...options,
        headers: { 'Content-Type': 'application/json', ...(options.headers || {}) }
    });
    if (!response.ok) {
        let message = `Request failed (${response.status})`;
        try {
            const body = await response.json();
            if (typeof body.detail === 'string') message = body.detail;
        } catch (_) { /* non-JSON error body */ }
        throw new Error(message);
    }
    return response.status === 204 ? null : response.json();
}


/**
 * Show a brief confirmation (or error) for a note action: a toast near the bottom
 * of the window plus a screen-reader announcement. `showNoteId` adds a "Show"
 * button that scrolls to that note (used when it lands somewhere else on the page).
 */
let noteStatusTimer = null;
function setNoteStatus(message, isError = false, showNoteId = null) {
    const toast = document.getElementById('note-toast');
    const live = document.getElementById('note-status');
    clearTimeout(noteStatusTimer);
    live.textContent = message || '';
    if (!message) {
        toast.hidden = true;
        toast.innerHTML = '';
        return;
    }
    toast.classList.toggle('is-error', isError);
    toast.innerHTML = `<span class="note-toast-text">${escapeHtml(message)}</span>`
        + (showNoteId != null
            ? `<button type="button" class="note-toast-btn" data-note-show="${escapeAttr(showNoteId)}">Show</button>` : '')
        + `<button type="button" class="note-toast-close" data-note-toast-close aria-label="Dismiss message">×</button>`;
    toast.hidden = false;
    noteToastDelay = isError ? 10000 : 6000;
    hideNoteToastLater();
}

let noteToastDelay = 6000;
function hideNoteToastLater() {
    clearTimeout(noteStatusTimer);
    noteStatusTimer = setTimeout(() => { document.getElementById('note-toast').hidden = true; }, noteToastDelay);
}

/** The toast never times out while the pointer or keyboard focus is on it (WCAG 2.2.1). */
function setupNoteToast() {
    const toast = document.getElementById('note-toast');
    const pause = () => clearTimeout(noteStatusTimer);
    toast.addEventListener('mouseenter', pause);
    toast.addEventListener('focusin', pause);
    toast.addEventListener('mouseleave', () => { if (!toast.contains(document.activeElement)) hideNoteToastLater(); });
    toast.addEventListener('focusout', (e) => { if (!toast.contains(e.relatedTarget) && !toast.matches(':hover')) hideNoteToastLater(); });
}


/** Enable "Add Note" only when there is non-whitespace text and nothing is saving. */
function updateAddNoteButton() {
    const text = document.getElementById('note-content').value;
    document.getElementById('add-note-btn').disabled = notesState.busy || !text.trim();
}


/**
 * Unsaved writing for the current attempt: the bottom form's text and "Related to"
 * value, plus each section's inline composer ({anchor: {open, content}}).
 */
function attemptDraft(examId = notesState.examId) {
    if (!notesState.drafts[examId]) {
        notesState.drafts[examId] = { content: '', association: 'general', inline: {} };
    }
    return notesState.drafts[examId];
}


/** Remember the unsaved new note in the bottom form for the current attempt. */
function saveNoteDraft() {
    if (notesState.examId == null) return;
    const draft = attemptDraft();
    draft.content = document.getElementById('note-content').value;
    draft.association = newNotePicker ? newNotePicker.value : 'general';
}


let newNotePicker = null;   // "Related to" picker on the bottom new-note form


/** Reflection prompt shown in an empty note box, matched to what the note is about. */
const NOTE_SCOPE_PROMPTS = {
    assessment: 'How did your results compare with your expectations? Which strategies or approaches were effective?',
    topic: 'What concepts would you like to revisit? How do the concepts relate within this topic?',
    question: 'Did the explanation match your reasoning? What influenced your confidence in this answer?'
};

function noteScopePrompt(value) {
    if (value && value.startsWith('question:')) return NOTE_SCOPE_PROMPTS.question;
    if (value && value.startsWith('topic:')) return NOTE_SCOPE_PROMPTS.topic;
    return NOTE_SCOPE_PROMPTS.assessment;   // general, accuracy, calibration
}

/** Match the bottom form's prompt to its "Related to" choice. */
function updateNotePlaceholder() {
    const value = newNotePicker ? newNotePicker.value : 'general';
    document.getElementById('note-content').placeholder = noteScopePrompt(value);
}
let editNotePicker = null;  // "Move to" picker on the note being moved


// ----------------------------------------------------------------------------
// Pinned notes: each note shows in the results section it is related to
// ----------------------------------------------------------------------------
//
// renderResults() puts a slot (data-note-anchor) and a header button
// (data-note-pin) in each section a note can be about: overall accuracy,
// calibration, every topic and every question. The anchor is the association
// value ('accuracy', 'calibration', 'topic:<unit>', 'question:<id>'). General
// notes, and any note whose section isn't on the page, stay in the bottom
// notebook, which also lists every pinned note as a jump link.

const NOTE_ICON_SVG = '<svg class="note-pin-icon" viewBox="0 0 16 16" aria-hidden="true" focusable="false">'
    + '<path d="M3 2.5h7l3 3v8H3z"/><path d="M5.5 7h5M5.5 9.5h5M5.5 12h3"/></svg>';

/**
 * Header button for a section's notes; filled in by renderAllNotes().
 * Inside a <summary> (topic and question rows) it is a plain note-count badge
 * instead: a button there would be nested in the summary's own button role and
 * unreachable for screen readers (WCAG 4.1.2). Expanding the row shows the
 * notes and its "+ Add a note" control.
 */
function notePinButtonHTML(anchor, { small = false, inSummary = false } = {}) {
    const cls = `note-pin-btn${small ? ' note-pin-btn--small' : ''}`;
    if (inSummary) {
        return `<span class="${cls}" data-note-pin="${escapeAttr(anchor)}" data-count-only hidden></span>`;
    }
    return `<button type="button" class="${cls}" data-note-pin="${escapeAttr(anchor)}" hidden></button>`;
}

/** Where a section's notes and its "+ Add a note" row go; filled in by renderAllNotes(). */
function noteSlotHTML(anchor, prompt) {
    return `<div class="note-pins" data-note-anchor="${escapeAttr(anchor)}" data-note-prompt="${escapeAttr(prompt)}"></div>`;
}

/** Anchors on the page, in page order. */
function pageNoteAnchors() {
    return [...document.querySelectorAll('#results-section [data-note-anchor]')].map(el => el.dataset.noteAnchor);
}

/** Short name for a section, for buttons and messages: "Calibration", "Unit 6", "Q4". */
function anchorShortLabel(value) {
    if (value === 'calibration') return 'Calibration';
    const fixed = NOTE_FIXED_ASSOCIATIONS.find(o => o.value === value);
    if (fixed) return fixed.pickerLabel;
    const { topic, question } = locateAssociation(value);
    if (question) return `Q${question.number}`;
    if (topic) return topic.short;
    return value.startsWith('topic:') ? 'Topic' : 'Question';
}

/** The topic anchor a question anchor belongs to, or null. */
function parentTopicAnchor(value) {
    if (!value.startsWith('question:')) return null;
    const { topic } = locateAssociation(value);
    return topic && topic.unit ? `topic:${topic.unit}` : null;
}

/** Notes in a section. A topic also counts the notes on its questions. */
function notesInSection(anchor) {
    return notesState.notes.filter(note => {
        const value = associationToValue(note.association);
        return value === anchor || (anchor.startsWith('topic:') && parentTopicAnchor(value) === anchor);
    });
}

/** Safe fragment of an anchor for element ids. */
function noteDomId(anchor) {
    return anchor.replace(/[^A-Za-z0-9_-]/g, c => `_${c.charCodeAt(0)}`);
}

/** CSS attribute selector for a note's button. */
function noteButtonSelector(action, noteId) {
    return `[data-action="${action}"][data-note-id="${CSS.escape(String(noteId))}"]`;
}

/** Open any collapsed topic, question or notebook that contains `el`. */
function openNoteAncestors(el) {
    for (let node = el && el.parentElement; node; node = node.parentElement) {
        if (node.tagName === 'DETAILS') node.open = true;
    }
}

/** Scroll to a saved note, opening whatever it sits in, and highlight it briefly. */
function revealNote(noteId) {
    const item = document.getElementById(`note-${noteId}`);
    if (!item) return;
    openNoteAncestors(item);
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    item.scrollIntoView({ block: 'center', behavior: reduceMotion ? 'auto' : 'smooth' });
    item.classList.remove('is-flash');
    void item.offsetWidth; // restart the highlight if it is already showing
    item.classList.add('is-flash');
    setTimeout(() => item.classList.remove('is-flash'), 1600);
    item.setAttribute('tabindex', '-1');
    item.focus({ preventScroll: true });
}

/** Open a section's inline composer (keeping any draft) and put the cursor in it. */
function openInlineComposer(anchor) {
    const inline = attemptDraft().inline;
    inline[anchor] = { open: true, content: inline[anchor] ? inline[anchor].content : '' };
    const slot = document.querySelector(`#results-section [data-note-anchor="${CSS.escape(anchor)}"]`);
    openNoteAncestors(slot);
    renderAllNotes(`[data-note-compose="${CSS.escape(anchor)}"]`);
}


/** Wire up the note form and the notes on the results page. Called once from init(). */
function setupNotes() {
    const form = document.getElementById('note-form');
    const textarea = document.getElementById('note-content');
    newNotePicker = createAssociationPicker(document.getElementById('note-association'), {
        labelledBy: 'note-association-label',
        onChange: () => { saveNoteDraft(); updateNotePlaceholder(); }
    });

    textarea.addEventListener('input', () => { saveNoteDraft(); updateAddNoteButton(); });
    textarea.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
            e.preventDefault();
            form.requestSubmit();
        }
    });
    form.addEventListener('submit', (e) => {
        e.preventDefault();
        addNote();
    });

    // Opening an empty notebook goes straight to the writing box
    document.getElementById('notes-dropdown').addEventListener('toggle', (e) => {
        if (e.target.open && notesState.notes.length === 0 && !textarea.value) textarea.focus();
    });

    // Everything else is delegated: the slots and lists are re-rendered
    const section = document.getElementById('results-section');
    // Capture phase, so a note button inside a question header or topic summary
    // doesn't also toggle that section
    section.addEventListener('click', handleNotePinClick, true);
    section.addEventListener('click', handleNoteClick);
    section.addEventListener('input', handleNoteInput);
    section.addEventListener('keydown', handleNoteKeydown);
    setupNoteToast();
}


/** A section's note button: show its notes, or start a note there if it has none. */
function handleNotePinClick(event) {
    const pin = event.target.closest('[data-note-pin]');
    if (!pin) return;
    event.preventDefault();
    event.stopPropagation();
    const anchor = pin.dataset.notePin;
    const order = pageNoteAnchors();
    const notes = notesInSection(anchor).sort((a, b) =>
        order.indexOf(associationToValue(a.association)) - order.indexOf(associationToValue(b.association)));
    if (notes.length) {
        revealNote(notes[0].note_id);
    } else if (!notesState.busy) {
        openInlineComposer(anchor);
    }
}


/** Buttons on saved notes, inline composers, the index and the toast. */
function handleNoteClick(event) {
    const button = event.target.closest('button');
    if (!button) return;
    const data = button.dataset;

    if (data.noteShow !== undefined) { revealNote(data.noteShow); return; }
    if (data.noteToastClose !== undefined) { setNoteStatus(''); return; }
    if (notesState.busy) return;

    if (data.noteOpen) { openInlineComposer(data.noteOpen); return; }
    if (data.noteClose) {
        attemptDraft().inline[data.noteClose] = { open: false, content: '' };
        renderAllNotes(`[data-note-open="${CSS.escape(data.noteClose)}"]`);
        return;
    }
    if (data.noteAdd) { addInlineNote(data.noteAdd); return; }
    if (!data.action) return;

    const noteId = data.noteId;
    const note = notesState.notes.find(n => String(n.note_id) === noteId);
    switch (data.action) {
        case 'edit':
        case 'move':
            if (!note) return;
            notesState.confirmingDelete = null;
            notesState.editing = {
                noteId,
                mode: data.action,
                content: note.content,
                association: associationToValue(note.association)
            };
            renderAllNotes(data.action === 'edit' ? '.note-edit-text' : '.note-move-picker .assoc-trigger');
            break;
        case 'cancel-edit':
            notesState.editing = null;
            renderAllNotes(noteButtonSelector('edit', noteId));
            break;
        case 'save-edit':
            saveNoteEdit();
            break;
        case 'delete':
            notesState.editing = null;
            notesState.confirmingDelete = noteId;
            // Focus "Keep note" so an accidental Enter doesn't delete
            renderAllNotes(noteButtonSelector('cancel-delete', noteId));
            break;
        case 'cancel-delete':
            notesState.confirmingDelete = null;
            renderAllNotes(noteButtonSelector('delete', noteId));
            break;
        case 'confirm-delete':
            deleteNote(noteId);
            break;
    }
}


/** Keep typed text in state so re-rendering never loses it. */
function handleNoteInput(event) {
    const target = event.target;
    if (target.matches('.note-edit-text') && notesState.editing) {
        notesState.editing.content = target.value;
        const saveBtn = target.closest('.note-item').querySelector('[data-action="save-edit"]');
        if (saveBtn) saveBtn.disabled = notesState.busy || !target.value.trim();
    } else if (target.dataset.noteCompose) {
        const anchor = target.dataset.noteCompose;
        attemptDraft().inline[anchor] = { open: true, content: target.value };
        const addBtn = target.closest('.note-composer').querySelector('[data-note-add]');
        if (addBtn) addBtn.disabled = notesState.busy || !target.value.trim();
    }
}


/** Esc cancels an edit, move or delete; Ctrl/⌘+Enter saves an edit or an inline note. */
function handleNoteKeydown(event) {
    const target = event.target;
    if (event.key === 'Escape' && target.closest('.note-item') && (notesState.editing || notesState.confirmingDelete)) {
        event.preventDefault();
        const noteId = notesState.editing ? notesState.editing.noteId : notesState.confirmingDelete;
        notesState.editing = null;
        notesState.confirmingDelete = null;
        renderAllNotes(noteButtonSelector('edit', noteId));
    } else if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
        if (target.matches('.note-edit-text')) {
            event.preventDefault();
            saveNoteEdit();
        } else if (target.dataset.noteCompose) {
            event.preventDefault();
            addInlineNote(target.dataset.noteCompose);
        }
    }
}


/**
 * Prepare notes for the results just rendered and load them.
 * Only completed attempts with an id get notes; otherwise notes stay hidden.
 */
async function loadNotesForResults(data) {
    const section = document.getElementById('assessment-notes');
    const examId = data && data.exam_id;
    setNoteStatus('');
    if (examId == null) {
        section.hidden = true;
        return;
    }

    const sameAttempt = notesState.examId === examId;
    notesState.examId = examId;
    if (!sameAttempt) {
        notesState.notes = [];
        notesState.editing = null;
        notesState.confirmingDelete = null;
    }

    // Picker tree: topics and questions as numbered on the results page
    notesState.topics = buildAssociationTree(data);
    notesState.calibrationEnabled = data.calibration_enabled !== false;
    notesState.metricHints = {
        accuracy: data.total ? `${data.score} / ${data.total}` : '',
        calibration: data.brier_score != null ? `Brier ${Number(data.brier_score).toFixed(2)}` : ''
    };

    // Restore this attempt's unsaved writing, if any
    const draft = attemptDraft(examId);
    // Collapsed for a newly opened attempt, unless there's unsaved text to come back to
    if (!sameAttempt) document.getElementById('notes-dropdown').open = Boolean(draft.content.trim());
    document.getElementById('note-content').value = draft.content;
    newNotePicker.set(draft.association);
    updateNotePlaceholder();
    updateAddNoteButton();
    section.hidden = false;
    renderAllNotes();

    try {
        const body = await notesRequest('');
        if (notesState.examId !== examId) return; // user moved to another attempt
        notesState.notes = body.notes;
        renderAllNotes();
    } catch (error) {
        if (notesState.examId !== examId) return;
        console.error('Error loading notes:', error);
        setNoteStatus(`Couldn't load your saved notes: ${error.message}`, true);
    }
}


/** Message after a new note is saved: where it went, with "Show" if that's elsewhere on the page. */
function announceNewNote(note, fromAnchor) {
    const value = associationToValue(note.association);
    if (value === 'general' || !pageNoteAnchors().includes(value)) {
        setNoteStatus('Note saved.');
    } else if (value === fromAnchor) {
        setNoteStatus(`Note saved to ${anchorShortLabel(value)}.`);
    } else {
        setNoteStatus(`Saved and pinned to ${anchorShortLabel(value)}.`, false, note.note_id);
    }
}


/** Save the note in the bottom form as a new note. */
async function addNote() {
    const textarea = document.getElementById('note-content');
    const content = textarea.value.trim();
    if (!content || notesState.busy) return;

    const examId = notesState.examId;
    notesState.busy = true;
    updateAddNoteButton();
    try {
        const note = await notesRequest('', {
            method: 'POST',
            body: JSON.stringify({ content, association: valueToAssociation(newNotePicker.value) })
        });
        if (notesState.examId !== examId) return;
        notesState.notes.push(note);
        textarea.value = '';
        newNotePicker.set('general');
        updateNotePlaceholder();
        Object.assign(attemptDraft(examId), { content: '', association: 'general' });
        notesState.busy = false;
        renderAllNotes();
        announceNewNote(note, 'general');
        emitStep('note-saved');
        textarea.focus();
    } catch (error) {
        console.error('Error saving note:', error);
        setNoteStatus(`Note not saved: ${error.message}`, true);
    } finally {
        notesState.busy = false;
        updateAddNoteButton();
    }
}


/** Save a section's inline composer as a new note related to that section. */
async function addInlineNote(anchor) {
    const examId = notesState.examId;
    const draft = attemptDraft(examId).inline[anchor];
    const content = draft ? draft.content.trim() : '';
    if (!content || notesState.busy) return;

    const addBtn = document.querySelector(`[data-note-add="${CSS.escape(anchor)}"]`);
    notesState.busy = true;
    if (addBtn) addBtn.disabled = true;
    try {
        const note = await notesRequest('', {
            method: 'POST',
            body: JSON.stringify({ content, association: valueToAssociation(anchor) })
        });
        if (notesState.examId !== examId) return;
        notesState.notes.push(note);
        attemptDraft(examId).inline[anchor] = { open: false, content: '' };
        notesState.busy = false;
        renderAllNotes(`[data-note-open="${CSS.escape(anchor)}"]`);
        announceNewNote(note, anchor);
        emitStep('note-saved');
    } catch (error) {
        console.error('Error saving note:', error);
        setNoteStatus(`Note not saved: ${error.message}`, true);
        if (addBtn) addBtn.disabled = false;
    } finally {
        notesState.busy = false;
    }
}


/** Save the note being edited (its text) or moved (its association). */
async function saveNoteEdit() {
    const edit = notesState.editing;
    if (!edit || notesState.busy) return;
    const note = notesState.notes.find(n => String(n.note_id) === edit.noteId);
    if (!note) return;

    let changes;
    if (edit.mode === 'move') {
        if (edit.association === associationToValue(note.association)) {
            notesState.editing = null;
            renderAllNotes(noteButtonSelector('move', edit.noteId));
            return;
        }
        changes = { association: valueToAssociation(edit.association) };
    } else {
        const content = edit.content.trim();
        if (!content) {
            setNoteStatus("A note can't be empty. Delete it instead if you no longer need it.", true);
            return;
        }
        changes = { content };
    }

    const examId = notesState.examId;
    const fromAnchor = associationToValue(note.association);
    notesState.busy = true;
    try {
        const updated = await notesRequest(`/${encodeURIComponent(edit.noteId)}`, {
            method: 'PATCH',
            body: JSON.stringify(changes)
        });
        if (notesState.examId !== examId) return;
        notesState.notes = notesState.notes.map(n => (String(n.note_id) === String(updated.note_id) ? updated : n));
        notesState.editing = null;
        notesState.busy = false;
        if (edit.mode === 'move') {
            // The note leaves this spot: keep focus where the student was working
            renderAllNotes(`[data-note-anchor="${CSS.escape(fromAnchor)}"] .note-add-row, `
                + `[data-note-anchor="${CSS.escape(fromAnchor)}"] .note-compose-text, #note-content`);
            const to = associationToValue(updated.association);
            setNoteStatus(`Moved to ${to === 'general' ? 'General' : anchorShortLabel(to)}.`, false, updated.note_id);
        } else {
            renderAllNotes(noteButtonSelector('edit', updated.note_id));
            setNoteStatus('Note updated.');
        }
    } catch (error) {
        console.error('Error updating note:', error);
        setNoteStatus(`Note not ${edit.mode === 'move' ? 'moved' : 'updated'}: ${error.message}`, true);
    } finally {
        notesState.busy = false;
    }
}


/** Delete a note after the inline confirmation. */
async function deleteNote(noteId) {
    const examId = notesState.examId;
    const note = notesState.notes.find(n => String(n.note_id) === noteId);
    const fromAnchor = note ? associationToValue(note.association) : 'general';
    notesState.busy = true;
    try {
        await notesRequest(`/${encodeURIComponent(noteId)}`, { method: 'DELETE' });
        if (notesState.examId !== examId) return;
        notesState.notes = notesState.notes.filter(n => String(n.note_id) !== noteId);
        notesState.confirmingDelete = null;
        notesState.busy = false;
        renderAllNotes(`[data-note-anchor="${CSS.escape(fromAnchor)}"] .note-add-row, `
            + `[data-note-anchor="${CSS.escape(fromAnchor)}"] .note-compose-text, #note-content`);
        setNoteStatus('Note deleted.');
    } catch (error) {
        console.error('Error deleting note:', error);
        setNoteStatus(`Note not deleted: ${error.message}`, true);
    } finally {
        notesState.busy = false;
    }
}


/** escapeHtml plus quotes, for values inside HTML attributes. */
function escapeAttr(text) {
    return escapeHtml(text).replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}


/** Format an ISO timestamp for a note's meta line. */
function formatNoteTime(iso) {
    const date = new Date(iso);
    if (isNaN(date)) return '';
    return date.toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' });
}


/** One saved note, in its read, edit, move or confirm-delete state. */
function noteItemHTML(note, { showChip = false } = {}) {
    const rawId = String(note.note_id);
    const id = escapeAttr(rawId);
    const excerpt = escapeAttr(note.content.slice(0, 40));
    const edited = note.updated_at && note.updated_at !== note.created_at;
    const time = `${formatNoteTime(note.created_at)}${edited ? ' · edited' : ''}`;
    let chip = '';
    if (showChip) {
        const assocType = note.association && note.association.type;
        const chipClass = assocType === 'question' || assocType === 'topic' ? 'note-chip note-chip--question' : 'note-chip';
        const label = associationLabel(note.association);
        chip = `<span class="${chipClass}" title="${escapeAttr(label)}"><span class="visually-hidden">Related to: </span>${escapeHtml(label)}</span>`;
    }
    const meta = `
        <div class="note-meta">
            ${chip}
            <time class="note-time" datetime="${escapeAttr(note.created_at)}">${escapeHtml(time)}</time>
        </div>`;
    const editing = notesState.editing && notesState.editing.noteId === rawId ? notesState.editing : null;

    if (editing && editing.mode === 'edit') {
        return `
            <li class="note-item" id="note-${id}">
                ${meta}
                <label for="note-edit-${id}" class="visually-hidden">Edit note</label>
                <textarea id="note-edit-${id}" class="note-textarea note-edit-text" rows="4" maxlength="5000">${escapeHtml(editing.content)}</textarea>
                <div class="note-actions">
                    <button type="button" class="btn btn-primary" data-action="save-edit" data-note-id="${id}"
                        ${editing.content.trim() ? '' : 'disabled'}>Save</button>
                    <button type="button" class="btn btn-secondary" data-action="cancel-edit" data-note-id="${id}">Cancel</button>
                </div>
            </li>`;
    }

    let controls;
    if (editing && editing.mode === 'move') {
        controls = `
            <div class="note-move">
                <span class="note-field-label" id="note-move-label-${id}">Move to</span>
                <div class="note-move-picker" data-labelled-by="note-move-label-${id}"></div>
            </div>
            <div class="note-actions">
                <button type="button" class="btn btn-primary" data-action="save-edit" data-note-id="${id}">Move</button>
                <button type="button" class="btn btn-secondary" data-action="cancel-edit" data-note-id="${id}">Cancel</button>
            </div>`;
    } else if (notesState.confirmingDelete === rawId) {
        controls = `
            <div class="note-confirm" role="group" aria-label="Confirm delete">
                <p>Delete this note? This can't be undone.</p>
                <button type="button" class="btn btn-danger" data-action="confirm-delete" data-note-id="${id}">Delete</button>
                <button type="button" class="btn btn-secondary" data-action="cancel-delete" data-note-id="${id}">Keep note</button>
            </div>`;
    } else {
        controls = `
            <div class="note-actions">
                <button type="button" class="btn btn-secondary" data-action="edit" data-note-id="${id}" aria-label="Edit note: ${excerpt}">Edit</button>
                <button type="button" class="btn btn-secondary" data-action="move" data-note-id="${id}" aria-label="Move note: ${excerpt}">Move</button>
                <button type="button" class="btn btn-secondary" data-action="delete" data-note-id="${id}" aria-label="Delete note: ${excerpt}">Delete</button>
            </div>`;
    }

    return `
        <li class="note-item" id="note-${id}">
            ${meta}
            <p class="note-content">${escapeHtml(note.content)}</p>
            ${controls}
        </li>`;
}


/** A section's "+ Add a note" row, or its open composer. */
function inlineComposerHTML(anchor, prompt) {
    const draft = attemptDraft().inline[anchor];
    const a = escapeAttr(anchor);
    if (!draft || !draft.open) {
        return `<button type="button" class="note-add-row" data-note-open="${a}">+ ${escapeHtml(prompt)}</button>`;
    }
    const uid = `note-compose-${noteDomId(anchor)}`;
    return `
        <div class="note-composer">
            <label for="${uid}" class="visually-hidden">${escapeHtml(prompt)}</label>
            <textarea id="${uid}" class="note-textarea note-compose-text" data-note-compose="${a}" rows="3" maxlength="5000"
                placeholder="${escapeAttr(noteScopePrompt(anchor))}">${escapeHtml(draft.content)}</textarea>
            <div class="note-actions">
                <span class="note-composer-hint">Pinned to ${escapeHtml(anchorShortLabel(anchor))}</span>
                <button type="button" class="btn btn-primary" data-note-add="${a}"
                    ${draft.content.trim() && !notesState.busy ? '' : 'disabled'}>Add Note</button>
                <button type="button" class="btn btn-secondary" data-note-close="${a}">Cancel</button>
            </div>
        </div>`;
}


/**
 * Render every note on the results page: each section's slot and header button,
 * then the bottom notebook (general notes and the index of pinned notes).
 * `focusSelector` (optional; may list fallbacks) is focused afterwards so
 * keyboard users stay in place when the notes are rebuilt.
 */
function renderAllNotes(focusSelector) {
    const section = document.getElementById('results-section');
    const anchors = pageNoteAnchors();
    const byAnchor = new Map();
    const loose = [];   // general, or about a section that isn't on this page
    notesState.notes.forEach(note => {
        const value = associationToValue(note.association);
        if (value !== 'general' && anchors.includes(value)) {
            if (!byAnchor.has(value)) byAnchor.set(value, []);
            byAnchor.get(value).push(note);
        } else {
            loose.push(note);
        }
    });

    // Each section: its notes (oldest first, in reading order), then the composer
    section.querySelectorAll('[data-note-anchor]').forEach(slot => {
        const anchor = slot.dataset.noteAnchor;
        const notes = byAnchor.get(anchor) || [];
        const label = associationLabel(valueToAssociation(anchor));
        slot.innerHTML = (notes.length
            ? `<ul class="notes-list" aria-label="Notes on ${escapeAttr(label)}">${notes.map(n => noteItemHTML(n)).join('')}</ul>`
            : '') + inlineComposerHTML(anchor, slot.dataset.notePrompt);
    });

    // Header buttons: count (topics include their questions' notes), or "+ Note"
    section.querySelectorAll('[data-note-pin]').forEach(button => {
        const anchor = button.dataset.notePin;
        const count = notesInSection(anchor).length;
        const label = associationLabel(valueToAssociation(anchor));
        const countText = `${count} note${count === 1 ? '' : 's'}`;
        button.hidden = button.hasAttribute('data-count-only') && count === 0;
        button.classList.toggle('has-notes', count > 0);
        if (button.tagName !== 'BUTTON') {
            // Count badge inside a summary: read as part of the row's name
            button.innerHTML = `${NOTE_ICON_SVG}<span>${countText}</span>`;
            return;
        }
        button.innerHTML = `${NOTE_ICON_SVG}<span aria-hidden="true">${count ? countText : '+ Note'}</span>`;
        button.setAttribute('aria-label', count ? `Show ${countText} on ${label}` : `Add a note about ${label}`);
    });

    // Notebook summary
    const count = notesState.notes.length;
    document.getElementById('notes-count').textContent =
        count ? `${count} note${count === 1 ? '' : 's'}` : 'No notes yet';
    const latest = notesState.notes[count - 1];
    document.getElementById('notes-excerpt').textContent = latest
        ? `“${latest.content.replace(/\s+/g, ' ')}”`
        : 'Add a thought about these results…';

    // General notes, newest first like a notebook (the writing box sits above)
    const general = [...loose].reverse();
    document.getElementById('notes-general-heading').hidden = general.length === 0;
    document.getElementById('notes-list').innerHTML = general
        .map(n => noteItemHTML(n, { showChip: associationToValue(n.association) !== 'general' }))
        .join('');

    // Index of pinned notes, in page order
    const pinned = anchors.flatMap(anchor => byAnchor.get(anchor) || []);
    document.getElementById('notes-index').innerHTML = pinned.length
        ? pinned.map(note => {
            const value = associationToValue(note.association);
            const label = associationLabel(note.association);
            const assocType = note.association.type;
            const chipClass = assocType === 'question' || assocType === 'topic' ? 'note-chip note-chip--question' : 'note-chip';
            return `
                <li>
                    <button type="button" class="notes-index-btn" data-note-show="${escapeAttr(note.note_id)}">
                        <span class="${chipClass}" title="${escapeAttr(label)}">${escapeHtml(anchorShortLabel(value))}</span>
                        <span class="notes-index-excerpt">${escapeHtml(note.content.replace(/\s+/g, ' '))}</span>
                        <span class="notes-index-go" aria-hidden="true">Show ↑</span>
                        <span class="visually-hidden">, in ${escapeHtml(label)}</span>
                    </button>
                </li>`;
        }).join('')
        : '<li class="notes-index-empty">No pinned notes yet. Use the note button on any section above to write one there.</li>';

    // "Move to" picker for the note being moved
    const host = section.querySelector('.note-move-picker');
    editNotePicker = host && notesState.editing ? createAssociationPicker(host, {
        value: notesState.editing.association,
        labelledBy: host.dataset.labelledBy,
        onChange: (value) => { if (notesState.editing) notesState.editing.association = value; }
    }) : null;

    if (focusSelector) {
        const target = section.querySelector(focusSelector);
        if (target) {
            target.focus();
            if (target.tagName === 'TEXTAREA') target.setSelectionRange(target.value.length, target.value.length);
        }
    }
}
