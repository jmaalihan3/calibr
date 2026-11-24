/**
 * Calibr Study Studio - Onboarding
 *
 * Three parts, all driven by `calibr:*` events that app.js fires (emitStep):
 *
 *  A. Guided first practice: a welcome card offers a real 3-question exam, then
 *     coach marks explain each step as the student reaches it (8 steps).
 *     A coach mark is a ring on the control plus one short explanation placed
 *     right after it in the page. Nothing is dimmed, and a coach mark never
 *     moves focus on its own: app.js already moves focus at every step.
 *  B. "How Calibr works": a four-screen primer with a warm-up question that
 *     doesn't count. Opened from the sidebar or the welcome card.
 *  C. Getting-started checklist (sidebar) and one-time tips shown beside a
 *     feature the first time it appears.
 *
 * Progress is saved per account (GET/PATCH /api/onboarding). Signed-out
 * visitors keep it in this browser (localStorage). If the server can't be
 * reached, onboarding stays off rather than greeting a returning student
 * as new.
 *
 * Copy rules: never imply which answer is right, never suggest a confidence
 * value, and use the app's own wording for the scale and verdicts.
 */
(function () {
    'use strict';

    const STORAGE_KEY = 'calibr-onboarding';
    const TOUR_STEPS = 8;
    const GUIDED_QUESTIONS = 3;

    // Checklist items, in the order a student meets them.
    const ITEMS = [
        { key: 'start', label: 'Choose topics and start a practice', hint: 'On the Practice page' },
        { key: 'confidence', label: 'Rate your confidence', hint: 'After you choose an answer' },
        { key: 'predict', label: 'Predict your score', hint: 'At the end of an exam' },
        { key: 'calibration', label: 'Read your calibration', hint: 'On the Results page' },
        { key: 'note', label: 'Add a note', hint: 'On the Results page' },
        { key: 'trend', label: 'See your trend in History', hint: 'After 2 exams', signedInOnly: true },
    ];

    // Tour steps that already explain what a tip would; seeing the step marks the tip seen.
    const STEP_COVERS_TIP = {
        'topic-predictions': 'topic-predictions',
        confidence: 'confidence',
        prediction: 'score-prediction',
        calibration: 'calibration',
        review: 'notes',
    };

    const ob = {
        ready: false,          // state loaded (or deliberately off)
        enabled: false,        // false when the server couldn't be reached
        userKey: undefined,    // id of the signed-in user, null when signed out
        signedIn: false,
        state: null,           // {tour, primer_seen, checklist_hidden, seen_tips, done}
        progress: { completed_exams: 0, notes: 0 },
        step: null,            // current tour step while the tour is active
        coach: null,           // {el, targets, focusAfter}
        primerScreen: 1,
        primerReturn: 'home-section',
    };

    const $ = (id) => document.getElementById(id);


    // ------------------------------------------------------------------
    // State: load and save
    // ------------------------------------------------------------------

    function defaultState(tour) {
        return { tour, primer_seen: false, checklist_hidden: false, seen_tips: [], done: [] };
    }

    function readLocal() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            const saved = raw ? JSON.parse(raw) : null;
            return saved && typeof saved === 'object' ? saved : null;
        } catch (e) {
            return null;
        }
    }

    function writeLocal(state) {
        try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (e) { /* storage blocked */ }
    }

    function normalise(saved, fallbackTour) {
        const state = defaultState(fallbackTour);
        if (!saved) return state;
        if (['new', 'active', 'done', 'skipped'].includes(saved.tour)) state.tour = saved.tour;
        if (typeof saved.primer_seen === 'boolean') state.primer_seen = saved.primer_seen;
        if (typeof saved.checklist_hidden === 'boolean') state.checklist_hidden = saved.checklist_hidden;
        state.seen_tips = Array.isArray(saved.seen_tips) ? saved.seen_tips.slice() : [];
        state.done = Array.isArray(saved.done) ? saved.done.slice() : [];
        return state;
    }

    async function load(user) {
        const key = user ? String(user.id) : null;
        if (key === ob.userKey) return; // same person (loaded or loading); nothing to reload
        ob.userKey = key;
        ob.signedIn = Boolean(user);
        ob.ready = false;
        endTourUI();
        // Nothing from the previous person stays on screen while this one loads
        $('welcome-card').hidden = true;
        $('onb-checklist').hidden = true;
        $('replay-tour-link').hidden = true;

        if (user) {
            try {
                const response = await fetch(`${API_BASE}/onboarding`, { credentials: 'include' });
                if (!response.ok) throw new Error(response.statusText);
                const body = await response.json();
                if (ob.userKey !== key) return; // signed out or switched while loading
                ob.state = normalise(body.state, 'new');
                ob.progress = body.progress || { completed_exams: 0, notes: 0 };
                ob.enabled = true;
            } catch (error) {
                if (ob.userKey !== key) return;
                console.warn('Onboarding unavailable:', error);
                ob.state = null;
                ob.enabled = false;
            }
        } else {
            ob.state = normalise(readLocal(), 'new');
            ob.progress = { completed_exams: 0, notes: 0 };
            ob.enabled = true;
        }

        // A tour interrupted by a reload starts again from the welcome card
        if (ob.enabled && ob.state.tour === 'active') save({ tour: 'new' });
        ob.ready = true;
        render({ fromLoad: true });
    }

    /**
     * Apply a change locally at once, then persist it. Same merge rules as the
     * server: tips and checklist items are only ever added.
     */
    function save(changes) {
        if (!ob.enabled || !ob.state) return;
        const s = ob.state;
        if (changes.tour) s.tour = changes.tour;
        if (typeof changes.primer_seen === 'boolean') s.primer_seen = changes.primer_seen;
        if (typeof changes.checklist_hidden === 'boolean') s.checklist_hidden = changes.checklist_hidden;
        (changes.add_seen_tips || []).forEach(t => { if (!s.seen_tips.includes(t)) s.seen_tips.push(t); });
        (changes.add_done || []).forEach(i => { if (!s.done.includes(i)) s.done.push(i); });

        if (!ob.signedIn) {
            writeLocal(s);
            return;
        }
        fetch(`${API_BASE}/onboarding`, {
            method: 'PATCH',
            credentials: 'include',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(changes),
        }).then(response => {
            if (!response.ok) throw new Error(response.statusText);
            return response.json();
        }).then(body => {
            if (body && body.progress) ob.progress = body.progress;
        }).catch(error => console.warn('Onboarding progress not saved:', error));
    }

    const tourActive = () => Boolean(ob.enabled && ob.state && ob.state.tour === 'active');
    const tipSeen = (key) => !ob.state || ob.state.seen_tips.includes(key);


    // ------------------------------------------------------------------
    // Rendering: sidebar, welcome card, checklist
    // ------------------------------------------------------------------

    function render({ fromLoad = false } = {}) {
        renderSidebarLinks();
        renderWelcome(fromLoad);
        renderChecklist();
    }

    function renderSidebarLinks() {
        $('replay-tour-link').hidden = !(ob.ready && ob.enabled) || tourActive();
    }

    function renderWelcome(fromLoad) {
        const card = $('welcome-card');
        const show = Boolean(ob.ready && ob.enabled && ob.state.tour === 'new');
        const wasHidden = card.hidden;
        card.hidden = !show;
        if (!show) return;

        const topic = guidedTopic();
        const topicText = topic ? `Unit ${topic.unit}: ${topic.name}` : 'one topic';
        $('welcome-text').textContent =
            `Three questions from ${topicText}, about four minutes. We’ll explain each step as you reach it. ` +
            (ob.signedIn
                ? 'Your results are real and will appear in History.'
                : 'Your results are real, but they aren’t saved because you aren’t signed in.');

        // Just signed in and still on the Practice heading: the welcome card comes first now
        const homeHeading = document.querySelector('#home-section > .card h2');
        if (fromLoad && wasHidden && document.activeElement === homeHeading) {
            focusElement($('welcome-heading'));
        }
    }

    function itemsForUser() {
        return ITEMS.filter(item => ob.signedIn || !item.signedInOnly);
    }

    function itemDone(key) {
        if (ob.state.done.includes(key)) return true;
        const p = ob.progress;
        if (['start', 'confidence', 'predict', 'calibration'].includes(key)) return p.completed_exams >= 1;
        if (key === 'note') return p.notes >= 1;
        if (key === 'trend') return p.completed_exams >= 2;
        return false;
    }

    function renderChecklist() {
        const box = $('onb-checklist');
        if (!ob.ready || !ob.enabled || ob.state.checklist_hidden
            || ob.state.tour === 'new' || ob.state.tour === 'active') {
            box.hidden = true;
            return;
        }
        const items = itemsForUser();
        const doneCount = items.filter(i => itemDone(i.key)).length;
        if (doneCount === items.length) {
            box.hidden = true;
            return;
        }
        const next = items.find(i => !itemDone(i.key));
        $('onb-checklist-count').textContent = `${doneCount} of ${items.length} done`;
        $('onb-checklist-fill').style.width = `${Math.round(doneCount / items.length * 100)}%`;
        const list = $('onb-checklist-items');
        list.innerHTML = '';
        items.forEach(item => {
            const li = document.createElement('li');
            const done = itemDone(item.key);
            const isNext = item === next;
            li.className = done ? 'is-done' : (isNext ? 'is-next' : '');
            const status = document.createElement('span');
            status.className = 'visually-hidden';
            status.textContent = done ? 'Done: ' : (isNext ? 'Next: ' : 'To do: ');
            const label = document.createElement('span');
            label.className = 'onb-item-label';
            label.textContent = item.label;
            const text = document.createElement('span');
            text.append(status, label);
            if (isNext) {
                const hint = document.createElement('small');
                hint.textContent = item.hint;
                text.appendChild(hint);
            }
            li.appendChild(text);
            list.appendChild(li);
        });
        box.hidden = false;
    }

    function markDone(...keys) {
        if (!ob.enabled || !ob.state) return;
        const fresh = keys.filter(k => !ob.state.done.includes(k));
        if (fresh.length === 0) return;
        save({ add_done: fresh });
        renderChecklist();
    }


    // ------------------------------------------------------------------
    // Announcements
    // ------------------------------------------------------------------

    function announce(message) {
        const live = $('onboarding-status');
        live.textContent = '';
        // After app.js's own announcement for the same step, and as a fresh node
        setTimeout(() => { live.textContent = message; }, 400);
    }


    // ------------------------------------------------------------------
    // A. Guided first practice
    // ------------------------------------------------------------------

    /** The topic the guided practice uses: Unit 1 if it exists, else the first one. */
    function guidedTopic() {
        const boxes = [...document.querySelectorAll('#topic-options input[type="checkbox"]')];
        if (boxes.length === 0) return null;
        const box = boxes.find(b => b.value === '1') || boxes[0];
        const name = box.closest('label').querySelector('.topic-name');
        const unitName = name ? name.textContent.replace(/^Unit [^:]+:\s*/, '') : '';
        return { unit: box.value, name: unitName, box };
    }

    function startTour() {
        save({ tour: 'active' });
        $('welcome-card').hidden = true;
        renderSidebarLinks();
        renderChecklist();

        // Preset one topic and three questions; the student can still change them
        const topic = guidedTopic();
        if (topic) {
            document.querySelectorAll('#topic-options input[type="checkbox"]').forEach(box => {
                box.checked = box === topic.box;
            });
        }
        $('num-questions').value = String(GUIDED_QUESTIONS);
        if (typeof updateStartButton === 'function') updateStartButton();

        const topicText = topic ? `Unit ${topic.unit}: ${topic.name}` : 'one topic';
        showCoach('topics', {
            targets: [$('topic-picker'), $('num-questions-field')],
            after: $('num-questions-field'),
            label: 'Topics and length',
            title: 'Choose what to practise',
            body: `Pick the units to practise and how many questions you want. For this first run we chose ${topicText} and ${GUIDED_QUESTIONS} questions. Press Start Exam when you’re ready.`,
            focusAfter: $('start-btn'),
            takeFocus: true, // the welcome button that was pressed is gone
        });
    }

    function skipTour({ focus } = {}) {
        save({ tour: 'skipped' });
        endTourUI();
        render();
        announce('Tour skipped. You can replay it from the sidebar.');
        if (focus) focus.focus();
    }

    function finishTour() {
        save({ tour: 'done' });
        endTourUI();
        render();
        announce('Tour finished. The getting-started checklist in the sidebar shows what to try next.');
    }

    function endTourUI() {
        removeCoach();
        ob.step = null;
    }

    function replayTour() {
        if (!ob.enabled) return;
        endTourUI();
        save({ tour: 'new' });
        render();
        showSection('home-section'); // focuses the welcome card's heading
    }

    /**
     * Show a coach mark for one tour step.
     *
     * @param {string} step - step key
     * @param {Object} o
     * @param {Element[]} o.targets - controls that get the ring
     * @param {Element} o.after - the coach mark is inserted right after this element
     * @param {string} o.label, o.title, o.body - copy
     * @param {Element} [o.focusAfter] - where focus goes when the coach mark closes
     * @param {boolean} [o.takeFocus] - move focus to the coach mark (only when the
     *        control the student used has just disappeared)
     * @param {Array} [o.actions] - [{text, onClick}] replacing "Got it"
     */
    function showCoach(step, o) {
        removeCoach();
        ob.step = step;
        if (STEP_COVERS_TIP[step]) save({ add_seen_tips: [STEP_COVERS_TIP[step]] });
        const number = ['topics', 'topic-predictions', 'answer', 'confidence', 'prediction', 'calibration', 'review'].indexOf(step) + 2;

        const el = document.createElement('div');
        el.className = 'onb-coach';
        el.setAttribute('role', 'group');
        el.setAttribute('aria-labelledby', 'onb-coach-title');
        el.innerHTML = `
            <p class="onb-coach-count">Step ${number} of ${TOUR_STEPS} · ${escapeHtml(o.label)}</p>
            <p class="onb-coach-title" id="onb-coach-title">${escapeHtml(o.title)}</p>
            <p class="onb-coach-body">${escapeHtml(o.body)}</p>
            <div class="onb-coach-actions">
                <button type="button" class="onb-link" data-onb="skip">Skip tour</button>
                <span class="onb-coach-primary"></span>
            </div>`;
        const primary = el.querySelector('.onb-coach-primary');
        const actions = o.actions || [{ text: 'Got it', onClick: () => closeCoach() }];
        actions.forEach(action => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'btn btn-primary';
            btn.textContent = action.text;
            btn.addEventListener('click', action.onClick);
            primary.appendChild(btn);
        });
        el.querySelector('[data-onb="skip"]').addEventListener('click', () => skipTour({ focus: o.focusAfter }));

        o.after.after(el);
        o.targets.forEach(t => t && t.classList.add('onb-target'));
        ob.coach = { el, targets: o.targets, focusAfter: o.focusAfter || null };

        announce(`Tour, step ${number} of ${TOUR_STEPS}: ${o.title}. ${o.body}`);
        if (o.takeFocus) {
            focusElement(el.querySelector('.onb-coach-title'));
        } else if (!isInView(el)) {
            el.scrollIntoView({ block: 'nearest' });
        }
    }

    /** Close the coach mark ("Got it"); the tour carries on at the next step. */
    function closeCoach() {
        const focusAfter = ob.coach && ob.coach.focusAfter;
        const hadFocus = ob.coach && ob.coach.el.contains(document.activeElement);
        removeCoach();
        if (hadFocus && focusAfter && focusAfter.getClientRects().length) focusAfter.focus();
    }

    function removeCoach() {
        if (!ob.coach) return;
        ob.coach.targets.forEach(t => t && t.classList.remove('onb-target'));
        ob.coach.el.remove();
        ob.coach = null;
    }

    function isInView(el) {
        const r = el.getBoundingClientRect();
        return r.top >= 0 && r.bottom <= (window.innerHeight || document.documentElement.clientHeight);
    }

    function calibrationCoachBody(data) {
        const parts = [];
        if (data.bias_score !== null && data.bias_score !== undefined) {
            const points = Math.round(Math.abs(data.bias_score) * 100);
            const sign = data.bias_score >= 0 ? '+' : '−';
            parts.push(points === 0
                ? `Bias ${sign}${Math.abs(data.bias_score).toFixed(2)} means your confidence matched your score.`
                : `Bias ${sign}${Math.abs(data.bias_score).toFixed(2)} is the same ${points}-point gap between your confidence and your score.`);
        }
        if (data.brier_score !== null && data.brier_score !== undefined) {
            parts.push(`Brier ${Number(data.brier_score).toFixed(2)} scores every answer’s confidence, and 0 is perfect.`);
        }
        if (data.total && data.total < 5) {
            parts.push(`With ${data.total} question${data.total === 1 ? '' : 's'} this is a rough first reading; it steadies as you practise.`);
        }
        return parts.join(' ') || 'This section compares your confidence with your score.';
    }

    function showReviewStep() {
        const topics = document.querySelector('#results-details .results-topics');
        if (!topics) { finishTour(); return; }
        showCoach('review', {
            targets: [topics],
            after: topics,
            label: 'Review and notes',
            title: 'Review each topic, then keep notes',
            body: 'Open a topic to see each question, its explanation and the misconception behind a wrong answer. Use an “Add a note” button in any section to write down what to revisit.'
                + (ob.signedIn ? ' History shows your trend from your second practice.' : ''),
            actions: [{
                text: 'Finish tour',
                onClick: () => {
                    const hadFocus = ob.coach && ob.coach.el.contains(document.activeElement);
                    finishTour();
                    if (hadFocus) focusElement(document.querySelector('#results-details .results-topics-label'));
                },
            }],
            takeFocus: ob.coach && ob.coach.el.contains(document.activeElement), // came from "Next"
        });
    }


    // ------------------------------------------------------------------
    // C. One-time tips
    // ------------------------------------------------------------------

    const TIPS = {
        'topic-predictions': {
            title: 'Why predict?',
            body: 'Comparing each guess with your topic score shows which topics you overestimate or underestimate.',
            place: () => ({ after: $('topic-prediction-subtext') }),
            focusAfter: () => document.querySelector('#topic-prediction-list input'),
        },
        confidence: {
            title: 'Why we ask',
            body: 'After the exam, Calibr compares these numbers with your score. Many students find they are more sure, or less sure, than their results support.',
            place: () => ({ after: $('confidence-instructions') }),
            focusAfter: () => $('confidence-number'),
        },
        'score-prediction': {
            title: 'Why predict again?',
            body: 'Your guess appears beside your real score on the results page.',
            place: () => ({ after: $('prediction-subtext') }),
            focusAfter: () => $('prediction-slider'),
        },
        calibration: {
            title: 'New to these numbers?',
            body: 'The sentence at the top of this page says the same thing in words. Open “What do these mean?” for a short explanation.',
            place: () => {
                const grid = document.querySelector('#score-summary .calib-grid');
                return grid ? { after: grid } : null;
            },
            focusAfter: () => document.querySelector('#score-summary .calib-explain summary'),
        },
        notes: {
            title: 'Keep notes as you review',
            body: 'Each section has an “Add a note” button. A note stays pinned to its section, so you’ll find it when you come back to these results.',
            place: () => {
                const label = document.querySelector('#results-details .results-topics-label');
                return label ? { after: label } : null;
            },
            focusAfter: () => document.querySelector('#results-details .unit-section > summary'),
        },
        'history-trend': {
            title: 'Your trend starts with exam 2',
            body: 'One exam is a snapshot. After your next practice, History shows whether your Brier score is falling and your bias is moving toward zero.',
            place: () => ({ after: $('statistics-summary') }),
            focusAfter: () => $('back-to-home-btn'),
            action: { text: 'Start another practice', onClick: () => resetToHome() },
        },
    };

    function showTip(key) {
        if (!ob.ready || !ob.enabled || tourActive() || tipSeen(key)) return;
        if (document.querySelector(`.onb-tip[data-tip="${key}"]`)) return;
        const tip = TIPS[key];
        const where = tip.place();
        if (!where || !where.after) return;

        const id = `onb-tip-${key}`;
        const el = document.createElement('div');
        el.className = 'onb-tip';
        el.dataset.tip = key;
        el.setAttribute('role', 'note');
        el.setAttribute('aria-labelledby', `${id}-title`);
        el.innerHTML = `
            <div class="onb-tip-head">
                <p class="onb-tip-title" id="${id}-title">${escapeHtml(tip.title)}</p>
                <button type="button" class="onb-link" aria-label="Got it: dismiss the tip “${escapeAttr(tip.title)}”">Got it</button>
            </div>
            <p class="onb-tip-body">${escapeHtml(tip.body)}</p>`;
        if (tip.action) {
            const row = document.createElement('div');
            row.className = 'onb-tip-actions';
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'btn btn-primary';
            btn.textContent = tip.action.text;
            btn.addEventListener('click', tip.action.onClick);
            row.appendChild(btn);
            el.appendChild(row);
        }
        el.querySelector('.onb-tip-head button').addEventListener('click', () => {
            el.remove();
            const next = tip.focusAfter && tip.focusAfter();
            if (next && next.getClientRects().length) next.focus();
        });
        where.after.after(el);
        // Shown once: the first encounter is the one that counts
        save({ add_seen_tips: [key] });
    }

    function removeTips(...keys) {
        keys.forEach(key => document.querySelectorAll(`.onb-tip[data-tip="${key}"]`).forEach(el => el.remove()));
    }


    // ------------------------------------------------------------------
    // B. How Calibr works (primer)
    // ------------------------------------------------------------------

    const PRIMER_SCREENS = 4;

    function openPrimer() {
        const current = document.querySelector('.section.active');
        if (current && current.id !== 'primer-section') ob.primerReturn = current.id;
        if (ob.enabled && ob.state && !ob.state.primer_seen) save({ primer_seen: true });
        setPrimerScreen(1, { focus: false });
        showSection('primer-section');
    }

    function setPrimerScreen(n, { focus = true } = {}) {
        ob.primerScreen = n;
        document.querySelectorAll('#primer-section .primer-screen').forEach(screen => {
            screen.hidden = Number(screen.dataset.screen) !== n;
        });
        document.querySelectorAll('#primer-section .primer-dots li').forEach((dot, i) => {
            dot.classList.toggle('is-current', i === n - 1);
        });
        $('primer-progress').textContent = `How Calibr works · ${n} of ${PRIMER_SCREENS}`;
        $('primer-back-btn').hidden = n === 1;
        $('primer-next-btn').hidden = n === PRIMER_SCREENS;
        if (n === 3) renderPrimerDotPlot();
        if (focus) {
            const heading = document.querySelector(`#primer-section .primer-screen[data-screen="${n}"] h2`);
            focusElement(heading);
        }
    }

    function renderPrimerDotPlot() {
        const host = $('primer-dot-plot');
        if (host.childElementCount || typeof dotPlotHTML !== 'function') return;
        host.innerHTML = dotPlotHTML([
            { label: 'Predicted', value: 80 },
            { label: 'Confidence', value: 75 },
        ], 60);
    }

    function closePrimer() {
        showSection(ob.primerReturn || 'home-section');
    }

    // Warm-up question: same confidence rules as the exam (no starting value,
    // slider and number box in sync, errors name the fix and move focus).
    let warmupConfidence = null;

    function setWarmupConfidence(value, { from = null } = {}) {
        const slider = $('warmup-slider');
        const number = $('warmup-number');
        warmupConfidence = value;
        if (value === null) {
            slider.classList.add('is-unset');
            slider.value = 50;
            slider.setAttribute('aria-valuetext', 'Not set');
            if (from !== 'number') number.value = '';
        } else {
            slider.classList.remove('is-unset');
            if (from !== 'slider') slider.value = value;
            slider.setAttribute('aria-valuetext', `${value} percent`);
            if (from !== 'number') number.value = value;
        }
    }

    function warmupError(message, field) {
        const error = $('warmup-error');
        const number = $('warmup-number');
        const choices = $('warmup-choices');
        number.removeAttribute('aria-invalid');
        choices.removeAttribute('aria-describedby');
        if (!message) {
            error.hidden = true;
            error.textContent = '';
            return;
        }
        error.textContent = message;
        error.hidden = false;
        if (field === 'choices') {
            choices.setAttribute('aria-describedby', 'warmup-error');
            $('warmup-a').focus();
        } else {
            number.setAttribute('aria-invalid', 'true');
            number.focus();
        }
    }

    function checkWarmup(event) {
        event.preventDefault();
        const choice = document.querySelector('#warmup-form input[name="warmup"]:checked');
        if (!choice) {
            warmupError('Choose an answer first, then check it.', 'choices');
            return;
        }
        const typed = typeof parseConfidenceInput === 'function'
            ? parseConfidenceInput($('warmup-number').value) : null;
        if (Number.isNaN(typed)) {
            warmupError('Confidence must be a whole number from 0 to 100.', 'number');
            return;
        }
        if (warmupConfidence === null) {
            warmupError('Enter your confidence from 0 to 100, or use the slider, then check.', 'number');
            return;
        }
        warmupError('');

        const c = warmupConfidence;
        const right = choice.value === 'a';
        const feedback = $('warmup-feedback');
        feedback.innerHTML = '';
        const head = document.createElement('strong');
        head.textContent = right ? 'Correct: 1/4.' : 'Not quite. The answer is 1/4.';
        const why = document.createElement('p');
        why.textContent = 'Two flips have four equally likely outcomes (HH, HT, TH, TT), and only HH is two heads.';
        const meaning = document.createElement('p');
        let text = c === 50
            ? 'You said 50%, a coin flip. That fits when you’re torn between two options.'
            : `You said ${c}%. If you rate many answers at ${c}%, about ${Math.round(c / 10)} in 10 of them should be right. When that holds, you’re well calibrated.`;
        if (right && c < 50) text += ' You were right but unsure, so this answer leans underconfident.';
        if (!right && c > 50) text += ' You were fairly sure but wrong, so this answer leans overconfident. Noticing that is what Calibr is for.';
        if (!right && c < 50) text += ' You held back confidence on a wrong answer, which is good calibration.';
        meaning.textContent = text;
        const again = document.createElement('button');
        again.type = 'button';
        again.className = 'btn btn-secondary';
        again.textContent = 'Try again';
        again.addEventListener('click', resetWarmup);
        feedback.append(head, why, meaning, again);
        feedback.hidden = false;
        document.querySelectorAll('#warmup-form input, #warmup-form button').forEach(el => { el.disabled = true; });
        focusElement(feedback);
    }

    function resetWarmup() {
        const form = $('warmup-form');
        form.querySelectorAll('input, button').forEach(el => { el.disabled = false; });
        form.reset();
        setWarmupConfidence(null);
        warmupError('');
        $('warmup-feedback').hidden = true;
        $('warmup-a').focus();
    }

    function setupPrimer() {
        $('primer-link').addEventListener('click', openPrimer);
        $('welcome-primer-btn').addEventListener('click', openPrimer);
        $('primer-next-btn').addEventListener('click', () => setPrimerScreen(Math.min(PRIMER_SCREENS, ob.primerScreen + 1)));
        $('primer-back-btn').addEventListener('click', () => setPrimerScreen(Math.max(1, ob.primerScreen - 1)));
        $('primer-close-btn').addEventListener('click', closePrimer);
        $('primer-practice-btn').addEventListener('click', () => showSection('home-section'));

        const slider = $('warmup-slider');
        const number = $('warmup-number');
        slider.addEventListener('input', () => {
            setWarmupConfidence(parseInt(slider.value, 10), { from: 'slider' });
            warmupError('');
        });
        number.addEventListener('input', () => {
            const value = typeof parseConfidenceInput === 'function' ? parseConfidenceInput(number.value) : Number(number.value);
            if (Number.isNaN(value)) return; // Check explains
            setWarmupConfidence(value, { from: 'number' });
            warmupError('');
        });
        document.querySelectorAll('#warmup-form input[name="warmup"]').forEach(radio => {
            radio.addEventListener('change', () => { if (!$('warmup-error').hidden) warmupError(''); });
        });
        $('warmup-form').addEventListener('submit', checkWarmup);
    }


    // ------------------------------------------------------------------
    // Workflow events from app.js
    // ------------------------------------------------------------------

    const on = (name, fn) => document.addEventListener(`calibr:${name}`, (e) => fn(e.detail || {}));

    on('auth', ({ user }) => { load(user); });

    // The welcome card names the guided topic once the topic list has loaded
    on('topics-loaded', () => { if (ob.ready) renderWelcome(false); });

    on('section', ({ id }) => {
        // Leaving the results page part-way through the last two steps ends the tour
        if (tourActive() && (ob.step === 'calibration' || ob.step === 'review') && id !== 'results-section') {
            finishTour();
        }
        if (id !== 'history-section') removeTips('history-trend');
        if (id === 'home-section') renderWelcome(false);
    });

    on('exam-started', () => {
        markDone('start');
        if (tourActive() && ob.step === 'topics') removeCoach();
    });

    on('topic-predictions-shown', () => {
        if (tourActive()) {
            showCoach('topic-predictions', {
                targets: [$('topic-prediction-list')],
                after: $('topic-prediction-list'),
                label: 'Topic predictions',
                title: 'Predict before you start',
                body: 'Guess how many you’ll get right in each topic. At the end you’ll see each guess next to your real score.',
                focusAfter: document.querySelector('#topic-prediction-list input'),
            });
        } else {
            showTip('topic-predictions');
        }
    });

    on('question-shown', ({ index }) => {
        removeTips('topic-predictions');
        if (tourActive() && index === 0 && (ob.step === 'topic-predictions' || ob.step === 'topics' || ob.step === null)) {
            showCoach('answer', {
                targets: [$('options-container')],
                after: $('options-container'),
                label: 'Answer',
                title: 'Choose an answer',
                body: 'Pick the answer you think is right. You won’t find out whether it is until you’ve finished.',
                focusAfter: document.querySelector('#options-list input'),
            });
        } else if (ob.step === 'answer') {
            removeCoach();
        }
    });

    on('confidence-shown', () => {
        if (tourActive() && ob.step === 'answer') {
            showCoach('confidence', {
                targets: [document.querySelector('#confidence-modal .modal-content')],
                after: $('confidence-modal'),
                label: 'Confidence',
                title: 'This step is what makes Calibr different',
                body: 'There’s no starting value, so the number is entirely yours. After the exam you’ll see how it compares with your score.',
                focusAfter: $('confidence-number'),
            });
        } else if (!tourActive()) {
            showTip('confidence');
        }
    });

    on('confidence-saved', () => {
        markDone('confidence');
        removeTips('confidence');
        if (ob.step === 'confidence') {
            removeCoach();
            ob.step = 'confidence-done';
        }
    });

    on('prediction-shown', () => {
        if (tourActive()) {
            showCoach('prediction', {
                targets: [document.querySelector('#prediction-panel .modal-content')],
                after: $('prediction-panel'),
                label: 'Score prediction',
                title: 'One last prediction',
                body: 'How many did you get right overall? Once you submit, your guess appears beside your real score.',
                focusAfter: $('prediction-slider'),
            });
        } else {
            showTip('score-prediction');
        }
    });

    on('results', ({ data, fresh }) => {
        removeTips('score-prediction');
        if (ob.step === 'prediction') removeCoach();
        if (!data) return;
        if (fresh) {
            const keys = ['calibration'];
            if (data.predicted_score !== null && data.predicted_score !== undefined) keys.push('predict');
            if (ob.signedIn) ob.progress.completed_exams += 1;
            markDone(...keys);
            if (ob.progress.completed_exams >= 2) markDone('trend');
        } else {
            markDone('calibration');
        }

        const calib = document.querySelector('#score-summary .calib');
        if (tourActive() && fresh && calib) {
            showCoach('calibration', {
                targets: [calib],
                after: calib,
                label: 'Calibration',
                title: 'The sentence at the top, as numbers',
                body: calibrationCoachBody(data),
                actions: [{ text: 'Next', onClick: showReviewStep }],
            });
        } else if (tourActive() && fresh) {
            showReviewStep();
        } else {
            showTip('calibration');
            showTip('notes');
        }
    });

    on('note-saved', () => {
        if (ob.signedIn) ob.progress.notes += 1;
        markDone('note');
    });

    on('history', ({ trendCount }) => {
        if (trendCount >= 2) {
            markDone('trend');
        } else if (trendCount === 1) {
            showTip('history-trend');
        }
    });

    // Esc skips the tour while focus is on the coach mark or the control it explains
    document.addEventListener('keydown', (event) => {
        if (event.key !== 'Escape' || event.defaultPrevented || !ob.coach || !tourActive()) return;
        const inCoach = ob.coach.el.contains(event.target);
        const inTarget = ob.coach.targets.some(t => t && t.contains(event.target));
        if (!inCoach && !inTarget) return;
        event.preventDefault();
        const focusAfter = inCoach ? ob.coach.focusAfter : null;
        skipTour({ focus: focusAfter && focusAfter.getClientRects().length ? focusAfter : null });
    });


    // ------------------------------------------------------------------
    // Setup
    // ------------------------------------------------------------------

    function setup() {
        $('welcome-start-btn').addEventListener('click', startTour);
        $('welcome-skip-btn').addEventListener('click', () => {
            skipTour();
            // The welcome card is gone; the Practice heading is next
            focusElement(document.querySelector('#home-section > .card h2'));
        });
        $('replay-tour-link').addEventListener('click', replayTour);
        $('onb-checklist-hide').addEventListener('click', () => {
            save({ checklist_hidden: true });
            renderChecklist();
            announce('Checklist hidden.');
            focusElement($('primer-link'));
        });
        const toggle = $('onb-checklist-toggle');
        toggle.addEventListener('click', () => {
            const expanded = toggle.getAttribute('aria-expanded') !== 'true';
            toggle.setAttribute('aria-expanded', String(expanded));
            toggle.textContent = expanded ? 'Show next step only' : 'Show all steps';
            $('onb-checklist').classList.toggle('is-expanded', expanded);
        });
        setupPrimer();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', setup);
    } else {
        setup();
    }

    // Read by app.js when an exam starts (guided exams are labelled in History)
    window.calibrOnboarding = {
        isTourActive: tourActive,
    };
})();
