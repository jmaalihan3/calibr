/**
 * Calibr - Evaluation study onboarding
 *
 * Stages: 1 introduction, 2 participant information and consent, 3 background
 * survey, 4 pre-test instructions.
 *
 * Order: introduction → consent → registration → survey → pre-test
 * instructions → pre-test → confirmation. The pre-test shows no score,
 * answers or feedback, only a confirmation. Submitting it ends the
 * onboarding; the guided tour (onboarding.js), which explains calibration,
 * comes after it.
 *
 * While the study is running (study/study_config.json "enabled"):
 * - Signed-out visitors can read the introduction and participant
 *   information. Their decision is kept in this browser until they have an
 *   account; agreeing leads to the existing Register page (with a short note on
 *   why), and an existing participant can sign in instead. After registering
 *   they are signed in straight away (app.js), the decision is recorded
 *   against their account, and they continue to the survey.
 * - A signed-in participant who hasn't finished these stages sees them instead
 *   of Practice, starting where they left off: the introduction if they haven't
 *   decided (or the information has changed since), the declined screen if
 *   they declined, and the survey if they agreed.
 * - The server enforces the same order: no survey without consent, no
 *   pre-test without the survey, and no practice before the pre-test.
 *
 * Pre-test instructions: the text is fixed in index.html. The block
 * #study-assessment-instructions (format, guidelines, confidence scale,
 * demonstration) is filled in by renderAssessmentInstructions(), which is
 * written so the post-test can reuse it unchanged. The demonstration uses the
 * exam's own confidence input (createConfidenceInput in app.js); nothing from
 * it is sent or saved. "Begin Pre-Test" starts the one attempt, or resumes it
 * after an interruption ("Continue Pre-Test"), and runs it in the exam view
 * (startAssessment in app.js).
 *
 * Introduction: the text is fixed in index.html; the time commitment and
 * participation requirements come from the config (GET /api/study). A value
 * the researcher hasn't supplied is shown as "To be confirmed by the
 * researcher", never filled in with a guess.
 *
 * Consent: the participant information comes from the config (GET
 * /api/study/consent). The consent box starts unticked, optional consents are
 * separate boxes, and declining is a plain button beside Continue. Once
 * decided, "Study information" in the sidebar opens the information again.
 *
 * Survey: the questions come from the survey file through GET
 * /api/study/survey, so the researcher can change them without touching this
 * script.
 *
 * - Nothing is preselected, and required questions are labelled.
 * - Answers are kept as a draft in this browser while the participant works,
 *   so a reload or an interrupted session doesn't lose them.
 * - After submitting, the participant can change their responses. The server
 *   keeps one submission per participant and replaces it.
 * - No score, judgment or recommendation is shown for any response.
 *
 * While a stage is pending, body.study-gated hides the main navigation so
 * the participant can't open practice or study material first.
 */
(function () {
    'use strict';

    const API = '/api/study';
    const DRAFT_PREFIX = 'calibr-study-survey-draft';
    // A decision made before signing in: {version, decision, optional}
    const PENDING_KEY = 'calibr-study-consent-pending';
    const $ = (id) => document.getElementById(id);

    const st = {
        userKey: undefined,  // id of the signed-in user, null when signed out
        running: false,      // the study is switched on
        stage: null,         // pending stage: intro | consent | declined | register | survey
        intro: null,         // researcher settings for the introduction
        consent: null,       // {document, status, record} from GET /api/study/consent
        returnTo: null,      // section to go back to after reviewing the information
        survey: null,        // {id, title, version, questions}
        saved: null,         // saved submission {responses, ...} or null
        pretest: null,       // {total_questions, settings, attempt} from GET /api/study/pretest
    };

    function draftKey() {
        return `${DRAFT_PREFIX}:${st.userKey}:${st.survey.version}`;
    }

    function readDraft() {
        try {
            const saved = JSON.parse(localStorage.getItem(draftKey()) || 'null');
            return saved && typeof saved === 'object' ? saved : null;
        } catch (e) {
            return null;
        }
    }

    function writeDraft(responses) {
        try { localStorage.setItem(draftKey(), JSON.stringify(responses)); } catch (e) { /* storage blocked */ }
    }

    function clearDraft() {
        try { localStorage.removeItem(draftKey()); } catch (e) { /* storage blocked */ }
    }

    function readPending() {
        try {
            const saved = JSON.parse(localStorage.getItem(PENDING_KEY) || 'null');
            return saved && typeof saved === 'object' && saved.version ? saved : null;
        } catch (e) {
            return null;
        }
    }

    function writePending(decision, optional) {
        const pending = { version: st.consent.document.version, decision, optional };
        try { localStorage.setItem(PENDING_KEY, JSON.stringify(pending)); } catch (e) { /* storage blocked */ }
    }

    function clearPending() {
        try { localStorage.removeItem(PENDING_KEY); } catch (e) { /* storage blocked */ }
    }

    /** A signed-out visitor's decision on the current version, or null. */
    function currentPending() {
        const pending = readPending();
        return pending && st.consent && pending.version === st.consent.document.version ? pending : null;
    }

    /**
     * Study notes on the Login and Register pages for signed-out visitors.
     * Registration is offered only after agreeing; before that, Login points
     * new participants to the introduction instead of to Register.
     */
    function renderAuthContext() {
        const signedOut = st.running && !st.userKey;
        const pending = signedOut ? currentPending() : null;
        const agreed = Boolean(pending && pending.decision === 'agree');
        $('study-login-context').hidden = !signedOut;
        $('study-intro-signin').hidden = !signedOut;
        $('study-register-context').hidden = !agreed;
        $('login-register-switch').hidden = signedOut && !agreed;
        $('study-login-start').hidden = !(signedOut && !agreed);
    }

    function setGated(gated) {
        document.body.classList.toggle('study-gated', gated);
        // Reopening the information is for participants who have already decided
        $('study-info-link').hidden = gated || !st.consent || !st.userKey;
        document.dispatchEvent(new CustomEvent('calibr:study-gate', { detail: { gated } }));
    }

    function announce(message, liveId = 'study-survey-status') {
        const live = $(liveId);
        live.textContent = '';
        setTimeout(() => { live.textContent = message; }, 50);
    }


    // ------------------------------------------------------------------
    // Loading
    // ------------------------------------------------------------------

    // Sections the app lands on by itself (after loading, signing in or
    // registering). Anything else, such as a password reset link, is left alone;
    // the participant is sent on to their stage when they next reach Practice.
    const LANDING_SECTIONS = ['login-section', 'home-section', 'register-section'];

    async function load(user) {
        const key = user ? String(user.id) : null;
        if (key === st.userKey) return;
        st.userKey = key;
        st.intro = null;
        st.consent = null;
        st.survey = null;
        st.saved = null;
        st.pretest = null;
        st.stage = null;
        setGated(false);
        renderAuthContext();

        try {
            const status = await getJSON(API);
            if (st.userKey !== key) return;
            st.running = Boolean(status.enabled);
            if (!st.running) { renderAuthContext(); return; }
            st.intro = status.introduction;
            st.consent = await getJSON(`${API}/consent`);
            if (st.userKey !== key) return;
            if (user) {
                await applyPendingDecision();
                if (st.userKey !== key) return;
                if (st.consent.status === 'agreed') {
                    await loadSurvey();
                    if (st.userKey !== key) return;
                    if (st.saved) {
                        st.pretest = await getJSON(`${API}/pretest`);
                        if (st.userKey !== key) return;
                    }
                }
            }
        } catch (error) {
            if (st.userKey !== key) return;
            console.warn('Study unavailable:', error);
            st.consent = null;
            renderAuthContext();
            // Don't leave a participant on the login page they just used
            if (user && isActive('login-section', 'register-section')) showSection('home-section');
            return;
        }

        st.stage = nextStage();
        renderAuthContext();
        setGated(st.stage !== null);
        if (st.stage && isActive(...LANDING_SECTIONS)) {
            route();
        } else if (!st.stage && user && isActive('login-section', 'register-section')) {
            // Onboarding already finished: app.js left the landing to us
            showSection('home-section');
        }
    }

    /** Where this person is in the onboarding, or null when there's nothing left to do. */
    function nextStage() {
        if (!st.userKey) {
            const pending = currentPending();
            if (pending && pending.decision === 'agree') return 'register';
            if (pending && pending.decision === 'decline') return 'declined';
            return 'intro';
        }
        const status = st.consent.status;
        if (status === 'agreed') {
            if (!st.saved) return 'survey';
            const attempt = st.pretest && st.pretest.attempt;
            return attempt && attempt.completed_at ? null : 'pretest';
        }
        if (status === 'declined') return 'declined';
        return 'intro';
    }

    /** Show the page for the current stage. */
    function route() {
        switch (st.stage) {
            case 'intro':
                renderIntro();
                showSection('study-intro-section', false);
                break;
            case 'consent':
                showConsent('decide');
                showSection('study-consent-section', false);
                break;
            case 'declined':
                showConsent('declined');
                showSection('study-consent-section', false);
                break;
            case 'register':
                showSection('register-section', false);
                break;
            case 'survey':
                showForm(readDraft() || {});
                showSection('study-survey-section', false);
                break;
            case 'pretest':
                renderPretest();
                showSection('study-pretest-section', false);
                break;
            default:
                break;
        }
    }

    function isActive(...ids) {
        const active = document.querySelector('.section.active');
        return Boolean(active && ids.includes(active.id));
    }

    /**
     * After signing in or registering: record the decision made while signed
     * out against the account (it becomes the latest decision), unless the
     * information has changed since, in which case they read it again.
     */
    async function applyPendingDecision() {
        const pending = readPending();
        if (!pending) return;
        clearPending();
        if (pending.version !== st.consent.document.version) return;
        const { response, body } = await postDecision(pending.decision, pending.optional || {});
        if (response.ok) st.consent = body;
    }

    async function postDecision(decision, optional) {
        const response = await fetch(`${API}/consent`, {
            method: 'POST',
            credentials: 'include',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ decision, version: st.consent.document.version, optional }),
        });
        const body = await response.json().catch(() => ({}));
        return { response, body };
    }

    async function getJSON(url) {
        const response = await fetch(url, { credentials: 'include' });
        if (!response.ok) throw new Error(response.statusText);
        return response.json();
    }

    async function loadSurvey() {
        const body = await getJSON(`${API}/survey`);
        st.survey = body.survey;
        st.saved = body.response;
    }


    // ------------------------------------------------------------------
    // Stage 1: introduction
    // ------------------------------------------------------------------

    const UNRESOLVED = '<span class="study-unresolved">To be confirmed by the researcher</span>';

    function textOrUnresolved(value) {
        return value ? escapeHtml(value) : UNRESOLVED;
    }

    function listHTML(items) {
        return `<ul class="study-list">${items.map(item => `<li>${escapeHtml(item)}</li>`).join('')}</ul>`;
    }

    function renderIntro() {
        const intro = st.intro || {};
        $('study-intro-daily').innerHTML = textOrUnresolved(intro.daily_time_commitment);
        $('study-intro-total').innerHTML = textOrUnresolved(intro.total_time_commitment);
        $('study-intro-requirements').innerHTML = intro.minimum_participation
            ? listHTML(intro.minimum_participation)
            : `<p>${UNRESOLVED}</p>`;
        const recommendations = intro.recommendations || [];
        $('study-intro-recommendations').hidden = recommendations.length === 0;
        $('study-intro-recommendation-list').innerHTML =
            recommendations.map(item => `<li>${escapeHtml(item)}</li>`).join('');
    }

    function leaveIntro() {
        st.stage = 'consent';
        showConsent('decide');
        window.scrollTo(0, 0);
        showSection('study-consent-section');
    }


    // ------------------------------------------------------------------
    // Stage 2: participant information and consent
    // ------------------------------------------------------------------

    function consentDocHTML(doc) {
        return doc.sections.map(section => {
            const headingId = `consent-heading-${section.id}`;
            const paragraphs = section.paragraphs.map(p => `<p>${escapeHtml(p)}</p>`).join('');
            const items = section.items.length ? listHTML(section.items) : '';
            const fields = section.fields.length
                ? `<dl class="study-fields">${section.fields.map(f =>
                    `<div><dt>${escapeHtml(f.label)}</dt><dd>${textOrUnresolved(f.value)}</dd></div>`).join('')}</dl>`
                : '';
            return `<section class="study-block" aria-labelledby="${headingId}">
                <h3 id="${headingId}">${escapeHtml(section.heading)}</h3>${paragraphs}${items}${fields}</section>`;
        }).join('');
    }

    function formatDate(iso) {
        const date = new Date(iso);
        return Number.isNaN(date.getTime()) ? iso
            : date.toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' });
    }

    /**
     * Show the participant information in one of three modes:
     * "decide" (onboarding), "declined" (after refusing), "review" (reopened later).
     */
    function showConsent(mode) {
        const doc = st.consent.document;
        $('study-consent-doc').innerHTML = consentDocHTML(doc);
        $('study-consent-draft').hidden = doc.approved;
        $('study-consent-form').hidden = mode !== 'decide';
        $('study-consent-declined').hidden = mode !== 'declined';
        $('study-consent-review').hidden = mode !== 'review';

        if (mode === 'decide') {
            $('study-consent-agree').checked = false;
            const optional = doc.optional_consents;
            $('study-consent-optional').hidden = optional.length === 0;
            $('study-consent-optional-list').innerHTML = optional.map(o => `
                <div class="study-check">
                    <input type="checkbox" id="consent-optional-${escapeHtml(o.id)}" data-optional="${escapeHtml(o.id)}">
                    <label for="consent-optional-${escapeHtml(o.id)}">${escapeHtml(o.label)}</label>
                </div>`).join('');
            consentError(null);
            $('study-consent-error').hidden = true;
        }
        if (mode === 'review') {
            const record = st.consent.record;
            $('study-consent-review-status').textContent = record && record.decision === 'agree'
                ? `You agreed to take part on ${formatDate(record.created_at)}.`
                : '';
        }
    }

    function consentError(message) {
        const error = $('study-consent-agree-error');
        const box = $('study-consent-agree');
        error.textContent = message || '';
        error.hidden = !message;
        if (message) box.setAttribute('aria-invalid', 'true');
        else box.removeAttribute('aria-invalid');
    }

    async function sendDecision(decision) {
        const optional = {};
        if (decision === 'agree') {
            document.querySelectorAll('#study-consent-optional-list [data-optional]').forEach(box => {
                optional[box.dataset.optional] = box.checked;
            });
        }
        if (!st.userKey) {
            // No account yet: keep the decision here until they register or sign in
            writePending(decision, optional);
            return st.consent;
        }
        const { response, body } = await postDecision(decision, optional);
        if (response.status === 409) {
            // The information changed while it was open: show the new version
            st.consent = await getJSON(`${API}/consent`);
            showConsent('decide');
            const message = $('study-consent-error');
            message.textContent = 'The participant information has been updated. Please read it again before deciding.';
            message.hidden = false;
            focusElement($('study-consent-heading'));
            return null;
        }
        if (!response.ok) throw new Error(errorDetailText(body, response.statusText));
        st.consent = body;
        return body;
    }

    async function agree(event) {
        event.preventDefault();
        if (!$('study-consent-agree').checked) {
            consentError('To take part, tick the box to confirm that you agree. If you don’t want to take part, choose “I do not want to take part”.');
            $('study-consent-agree').focus();
            return;
        }
        consentError(null);
        await withButtons(async () => {
            if (!await sendDecision('agree')) return;
            if (!st.userKey) {
                st.stage = 'register';
                renderAuthContext();
                window.scrollTo(0, 0); // the information page is long
                showSection('register-section');
                return;
            }
            await loadSurvey();
            st.stage = 'survey';
            showForm(readDraft() || {});
            window.scrollTo(0, 0);
            showSection('study-survey-section');
        });
    }

    async function decline() {
        await withButtons(async () => {
            if (!await sendDecision('decline')) return;
            st.stage = 'declined';
            renderAuthContext();
            showConsent('declined');
            focusElement($('study-consent-declined'));
            announce('Your decision not to take part has been recorded.', 'study-consent-status');
        });
    }

    /** Disable both decision buttons while a decision is being sent, and report failures. */
    async function withButtons(fn) {
        const buttons = [$('study-consent-submit'), $('study-consent-decline')];
        if (buttons[0].disabled) return;
        buttons.forEach(b => { b.disabled = true; });
        $('study-consent-error').hidden = true;
        try {
            await fn();
        } catch (error) {
            const message = $('study-consent-error');
            message.textContent = `Your decision couldn’t be saved (${error.message}). Please try again.`;
            message.hidden = false;
        } finally {
            buttons.forEach(b => { b.disabled = false; });
        }
    }

    function reconsider() {
        if (!st.userKey) clearPending();
        st.stage = 'consent';
        renderAuthContext();
        showConsent('decide');
        focusElement($('study-consent-heading'));
    }

    /** Sidebar "Study information": reopen the information after deciding. */
    function openInformation() {
        const active = document.querySelector('.section.active');
        st.returnTo = active && active.id !== 'study-consent-section' ? active.id : 'home-section';
        showConsent('review');
        showSection('study-consent-section');
    }


    // ------------------------------------------------------------------
    // Stage 3: survey rendering
    // ------------------------------------------------------------------

    const fieldName = (q) => `survey-${q.id}`;
    const optionId = (q, index) => `survey-${q.id}-${index}`;
    const errorId = (q) => `survey-${q.id}-error`;

    function questionHTML(q, number) {
        const options = q.options.map((o, i) => `
            <label class="study-option" for="${optionId(q, i)}">
                <input type="radio" id="${optionId(q, i)}" name="${fieldName(q)}" value="${i}">
                <span>${escapeHtml(o.label)}</span>
            </label>`).join('');
        return `
            <fieldset class="study-question" id="survey-${q.id}" data-question="${escapeHtml(q.id)}">
                <legend><span class="study-question-number">${number}.</span> ${escapeHtml(q.question)}
                    <span class="study-required">${q.required ? '(required)' : '(optional)'}</span></legend>
                <p class="field-error" id="${errorId(q)}" hidden></p>
                <div class="study-options">${options}</div>
            </fieldset>`;
    }

    /** Show the form, with the given responses (question id -> option value) selected. */
    function showForm(responses) {
        const container = $('study-survey-questions');
        container.innerHTML = st.survey.questions.map((q, i) => questionHTML(q, i + 1)).join('');
        st.survey.questions.forEach(q => {
            const index = q.options.findIndex(o => o.value === responses[q.id]);
            if (index !== -1) $(optionId(q, index)).checked = true;
        });
        $('study-survey-required-note').hidden = !st.survey.questions.some(q => q.required);
        clearErrors();
        $('study-survey-form').hidden = false;
        $('study-survey-done').hidden = true;
    }

    /** The current selections: question id -> option value (unanswered questions left out). */
    function collect() {
        const responses = {};
        st.survey.questions.forEach(q => {
            const checked = document.querySelector(`input[name="${fieldName(q)}"]:checked`);
            if (checked) responses[q.id] = q.options[Number(checked.value)].value;
        });
        return responses;
    }


    // ------------------------------------------------------------------
    // Validation
    // ------------------------------------------------------------------

    function clearErrors() {
        st.survey.questions.forEach(q => {
            const error = $(errorId(q));
            error.hidden = true;
            error.textContent = '';
            $(`survey-${q.id}`).removeAttribute('aria-describedby');
        });
        $('study-survey-summary').hidden = true;
        $('study-survey-summary').innerHTML = '';
        $('study-survey-load-error').hidden = true;
    }

    /**
     * Show one message per question and a summary that links to each, then move
     * focus to the summary so screen reader users hear what to fix.
     *
     * @param {Object} errors - question id -> message
     */
    function showErrors(errors) {
        clearErrors();
        const items = [];
        st.survey.questions.forEach((q, i) => {
            if (!errors[q.id]) return;
            const message = errors[q.id] === 'Select a response'
                ? 'Select a response to this question.'
                : errors[q.id];
            const error = $(errorId(q));
            error.textContent = message;
            error.hidden = false;
            $(`survey-${q.id}`).setAttribute('aria-describedby', errorId(q));
            items.push(`<li><a href="#${optionId(q, 0)}">Question ${i + 1}: ${escapeHtml(message)}</a></li>`);
        });
        const summary = $('study-survey-summary');
        summary.innerHTML = `<p><strong>Please answer ${items.length === 1 ? 'this question' : 'these questions'}:</strong></p><ul>${items.join('')}</ul>`;
        summary.hidden = false;
        summary.focus();
    }

    function missingRequired(responses) {
        const errors = {};
        st.survey.questions.forEach(q => {
            if (q.required && !(q.id in responses)) errors[q.id] = 'Select a response';
        });
        return errors;
    }


    // ------------------------------------------------------------------
    // Submission
    // ------------------------------------------------------------------

    async function submit(event) {
        event.preventDefault();
        const responses = collect();
        const missing = missingRequired(responses);
        if (Object.keys(missing).length) {
            showErrors(missing);
            return;
        }

        const button = $('study-survey-submit');
        if (button.disabled) return; // a submission is already on its way
        button.disabled = true;
        button.textContent = 'Saving…';
        try {
            const response = await fetch(`${API}/survey`, {
                method: 'PUT',
                credentials: 'include',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ responses }),
            });
            const body = await response.json().catch(() => ({}));
            if (response.status === 400 && body.detail && body.detail.errors) {
                showErrors(body.detail.errors);
                return;
            }
            if (!response.ok) throw new Error(errorDetailText(body, response.statusText));
            st.saved = body.response;
            clearDraft();
            $('study-survey-form').hidden = true;
            $('study-survey-done').hidden = false;
            focusElement($('study-survey-done'));
            announce('Your responses have been saved.');
        } catch (error) {
            clearErrors();
            const message = $('study-survey-load-error');
            message.textContent = `Your responses couldn’t be saved (${error.message}). They are still selected here. Please try again.`;
            message.hidden = false;
        } finally {
            button.disabled = false;
            button.textContent = 'Submit responses';
        }
    }

    function editResponses() {
        showForm(st.saved ? st.saved.responses : {});
        focusElement($('study-survey-heading'));
    }

    /** From the saved survey on to the pre-test instructions. */
    async function continueOn() {
        try {
            st.pretest = await getJSON(`${API}/pretest`);
        } catch (error) {
            announce(`The next step couldn’t be loaded (${error.message}). Please try again.`);
            return;
        }
        st.stage = 'pretest';
        renderPretest();
        window.scrollTo(0, 0);
        showSection('study-pretest-section');
    }


    // ------------------------------------------------------------------
    // Stage 4: pre-test instructions
    // ------------------------------------------------------------------

    const SETTING_NAMES = ['calculator', 'scratch_paper', 'time_limit', 'breaks', 'resumption'];

    /**
     * Fill in the neutral assessment instructions: question count and the
     * researcher's settings. Shared by the pre-test and (later) the post-test,
     * so both are introduced in exactly the same words.
     *
     * @param {Element} container - holds [data-assessment-count] and [data-assessment-setting]
     * @param {{totalQuestions: number, settings: Object}} o
     */
    function renderAssessmentInstructions(container, { totalQuestions, settings }) {
        container.querySelectorAll('[data-assessment-count]').forEach(el => {
            el.textContent = String(totalQuestions);
        });
        SETTING_NAMES.forEach(name => {
            const el = container.querySelector(`[data-assessment-setting="${name}"]`);
            if (el) el.innerHTML = textOrUnresolved(settings && settings[name]);
        });
    }

    let demoConfidence = null;

    function renderPretest() {
        const pretest = st.pretest || { total_questions: 0, settings: {}, attempt: null };
        renderAssessmentInstructions($('study-assessment-instructions'), {
            totalQuestions: pretest.total_questions,
            settings: pretest.settings,
        });
        const inProgress = Boolean(pretest.attempt && !pretest.attempt.completed_at);
        $('study-pretest-begin').textContent = inProgress ? 'Continue Pre-Test' : 'Begin Pre-Test';
        $('study-pretest-error').hidden = true;
        // The demonstration starts empty every time, like the real input
        if (demoConfidence) {
            demoConfidence.set(null);
            showDemoReading(null);
        }
    }

    /** A neutral reading of the demonstration value: what it means, never whether it is good. */
    function showDemoReading(value) {
        $('study-demo-reading').textContent = value === null
            ? 'Choose a rating to see what it means.'
            : `You estimate a ${value}% probability that your selected answer is correct.`;
    }

    /**
     * Begin (or resume) the pre-test. The server checks the earlier stages,
     * returns the existing attempt rather than creating a second one, and the
     * exam view takes over.
     */
    async function beginPretest() {
        const button = $('study-pretest-begin');
        if (button.disabled) return;
        button.disabled = true;
        $('study-pretest-error').hidden = true;
        try {
            const response = await fetch(`${API}/pretest`, { method: 'POST', credentials: 'include' });
            const body = await response.json().catch(() => ({}));
            if (response.status === 409) {
                // Already submitted (for example in another tab): onboarding is done
                st.pretest = await getJSON(`${API}/pretest`);
                finishOnboarding();
                showSection('home-section');
                return;
            }
            if (!response.ok) throw new Error(errorDetailText(body, response.statusText));
            st.pretest = { ...st.pretest, attempt: { exam_id: body.exam_id, completed_at: null } };
            startAssessment(body);
        } catch (error) {
            const message = $('study-pretest-error');
            message.textContent = `The pre-test couldn’t be started (${error.message}). Please try again, or contact the researcher if this keeps happening.`;
            message.hidden = false;
        } finally {
            button.disabled = false;
        }
    }

    /** The pre-test has been submitted: the rest of Calibr opens up. */
    function finishOnboarding() {
        st.stage = null;
        setGated(false);
    }


    // ------------------------------------------------------------------
    // Setup
    // ------------------------------------------------------------------

    function setup() {
        $('study-intro-continue').addEventListener('click', leaveIntro);
        $('study-pretest-begin').addEventListener('click', beginPretest);
        $('study-pretest-done-continue').addEventListener('click', () => showSection('home-section'));
        demoConfidence = createConfidenceInput({
            slider: $('study-demo-slider'),
            number: $('study-demo-number'),
            onChange: showDemoReading,
        });
        $('study-consent-form').addEventListener('submit', agree);
        $('study-consent-agree').addEventListener('change', () => {
            if ($('study-consent-agree').checked) consentError(null);
        });
        $('study-consent-decline').addEventListener('click', decline);
        $('study-consent-reconsider').addEventListener('click', reconsider);
        $('study-info-link').addEventListener('click', openInformation);
        $('study-consent-back').addEventListener('click', () => showSection(st.returnTo || 'home-section'));
        $('study-intro-signin-link').addEventListener('click', (event) => {
            event.preventDefault();
            showSection('login-section');
        });
        $('study-login-start-link').addEventListener('click', (event) => {
            event.preventDefault();
            st.stage = 'intro';
            route();
            focusElement($('study-intro-heading'));
        });
        $('study-survey-form').addEventListener('submit', submit);
        $('study-survey-form').addEventListener('change', (event) => {
            if (!st.survey || !event.target.matches('input[type="radio"]')) return;
            writeDraft(collect());
            // Answering a question clears its message
            const fieldset = event.target.closest('.study-question');
            const error = fieldset && fieldset.querySelector('.field-error');
            if (error && !error.hidden) {
                error.hidden = true;
                fieldset.removeAttribute('aria-describedby');
            }
        });
        $('study-survey-edit').addEventListener('click', editResponses);
        $('study-survey-continue').addEventListener('click', continueOn);
    }

    document.addEventListener('calibr:auth', (e) => { load((e.detail || {}).user); });

    // Keep people on their stage: Practice (for example after an email link) and
    // Register (before agreeing) lead back to it.
    document.addEventListener('calibr:section', (e) => {
        const id = (e.detail || {}).id;
        if (!st.running || !st.stage) return;
        if (id === 'home-section' || (id === 'register-section' && st.stage !== 'register')) route();
    });

    // Submitting the pre-test ends the onboarding: confirmation only, no results
    document.addEventListener('calibr:assessment-submitted', (e) => {
        if ((e.detail || {}).assessment !== 'pretest') return;
        if (st.pretest && st.pretest.attempt) st.pretest.attempt.completed_at = new Date().toISOString();
        finishOnboarding();
        window.scrollTo(0, 0);
        showSection('study-pretest-done-section');
    });

    // Read by app.js: during the study, study.js decides where people land after signing in
    window.calibrStudy = {
        isRunning: () => st.running,
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', setup);
    } else {
        setup();
    }
})();
