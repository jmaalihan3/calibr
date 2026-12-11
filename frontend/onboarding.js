/**
 * Calibr - Onboarding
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
 * Copy rules: say what to do, then why it helps (reasons shared by the tour and
 * the tips live in WHY). Never imply which answer is right, never suggest a
 * confidence value, never promise better grades, and use the app's own wording
 * for the scale and verdicts.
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

    // Why each feature helps. Shared, so students who skip the tour get the same reasons.
    const WHY = {
        topics: 'Focusing on a few topics makes it easier to see what needs work. More questions give you a more reliable picture.',
        topicPredictions: 'This records how well you think you know each topic. Comparing it with your score can reveal topics you overestimate or underestimate.',
        answer: 'Waiting means that feedback on one question can’t affect your confidence on the next.',
        confidence: 'A score can’t tell a lucky guess from an answer you were sure of. Your rating adds that information. An honest rating is more useful than a high one.',
        prediction: 'Your first prediction was about the topics; this one is about how you think the exam went. Comparing both with your score shows whether answering the questions gave you a more accurate sense of how you did.',
        calibration: 'Your score shows how many you got right. Calibration shows how well your confidence matched your results, so you know when to double-check what feels familiar.',
        confidentMiss: 'A confident miss may point to a misunderstanding you hadn’t noticed.',
        explanations: 'Explanations can help you understand a mistake, or confirm why a right answer works.',
        notes: 'Writing down what to revisit gives you something specific to review.',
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
        // The guided practice always includes calibration, so its switch isn't offered
        $('calibration-field').hidden = tourActive();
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
            `Three questions from ${topicText}, about five minutes. We’ll explain each step, and why it helps, as you reach it. ` +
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
        $('calibration-toggle').checked = true; // the guided practice always includes calibration
        if (typeof updateCalibrationHint === 'function') updateCalibrationHint();
        if (typeof updateStartButton === 'function') updateStartButton();

        const topicText = topic ? `Unit ${topic.unit}: ${topic.name}` : 'one topic';
        showCoach('topics', {
            targets: [$('topic-picker'), $('num-questions-field')],
            after: $('num-questions-field'),
            label: 'Topics and length',
            title: 'Choose what to practise',
            body: `Choose your topics and number of questions. We’ve picked ${topicText} and ${GUIDED_QUESTIONS} questions, but you can change them. Then press Start Exam.`,
            why: WHY.topics,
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
     * @param {string} o.label, o.title - copy
     * @param {string|string[]} o.body - what to do or what it shows; an array is
     *        one paragraph per entry
     * @param {string} o.why - why it helps, shown on its own "Why:" line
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

        const paragraphs = [].concat(o.body);

        const el = document.createElement('div');
        el.className = 'onb-coach';
        el.setAttribute('role', 'group');
        el.setAttribute('aria-labelledby', 'onb-coach-title');
        el.innerHTML = `
            <p class="onb-coach-count">Step ${number} of ${TOUR_STEPS} · ${escapeHtml(o.label)}</p>
            <p class="onb-coach-title" id="onb-coach-title">${escapeHtml(o.title)}</p>
            ${paragraphs.map(text => `<p class="onb-coach-body">${escapeHtml(text)}</p>`).join('')}
            <p class="onb-why"><strong>Why:</strong> ${escapeHtml(o.why)}</p>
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

        announce(`Tour, step ${number} of ${TOUR_STEPS}: ${o.title}. ${paragraphs.join(' ')} Why: ${o.why}`);
        if (o.takeFocus) {
            focusElement(el.querySelector('.onb-coach-title'));
        } else if (!isInView(el)) {
            revealCoach(el, o.targets[0]);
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

    /**
     * Scroll towards the coach mark, but never so far that the control it explains
     * (with its panel's heading) leaves the top of the screen, as it could on a phone.
     */
    function revealCoach(el, target) {
        const context = target.closest('.modal-content') || target;
        const toContextTop = context.getBoundingClientRect().top - 16;
        const hiddenBelow = el.getBoundingClientRect().bottom - window.innerHeight;
        window.scrollBy(0, hiddenBelow > 0 ? Math.min(hiddenBelow, toContextTop) : toContextTop);
    }

    function isInView(el) {
        const r = el.getBoundingClientRect();
        return r.top >= 0 && r.bottom <= (window.innerHeight || document.documentElement.clientHeight);
    }

    /** What to look at next, using the same verdict as the Bias label on the page. */
    function biasAdvice(biasPts) {
        if (calibrationVerdict(biasPts).cls === 'is-good') {
            return 'Overall, your confidence was close to your score. Check individual questions too, because highs and lows can cancel out.';
        }
        return biasPts > 0
            ? 'Overall, you were more sure than your results support. Start with the wrong answers you felt most sure about.'
            : 'Overall, your results were better than your confidence suggested. Look at the correct answers you felt least sure about, and use the explanations to check whether you knew them or guessed.';
    }

    /** Paragraphs for the calibration step. The small-sample caution comes before any advice. */
    function calibrationCoachBody(data) {
        const parts = [];
        if (data.total && data.total < 5) {
            parts.push(`With ${data.total} question${data.total === 1 ? '' : 's'} this is a rough first reading, too few to show a pattern.`);
        }
        if (data.bias_score !== null && data.bias_score !== undefined) {
            const points = Math.round(Math.abs(data.bias_score) * 100);
            const sign = data.bias_score >= 0 ? '+' : '−';
            const reading = points === 0
                ? `Bias ${sign}${Math.abs(data.bias_score).toFixed(2)} means your average confidence matched your score.`
                : `Bias ${sign}${Math.abs(data.bias_score).toFixed(2)} is the same ${points}-point gap between your confidence and your score.`;
            parts.push(`Was I too sure, or not sure enough overall? ${reading} ${biasAdvice(data.bias_score * 100)}`);
        }
        if (data.brier_score !== null && data.brier_score !== undefined) {
            parts.push(`How close was my confidence on each answer? Bias can hide misses in opposite directions. Brier ${Number(data.brier_score).toFixed(2)} checks each answer separately, and 0 is perfect.`);
        }
        return parts.length ? parts : ['This section compares your confidence with your score.'];
    }

    function showReviewStep() {
        const topics = document.querySelector('#results-details .results-topics');
        if (!topics) { finishTour(); return; }
        // Only point to the "Confident miss" label when these results have one
        const hasConfidentMiss = Boolean(topics.querySelector('.confident-miss'));
        showCoach('review', {
            targets: [topics],
            after: topics,
            label: 'Review and notes',
            title: 'Review each topic, then keep notes',
            body: 'Open a topic, then a question, to see its explanation. '
                + (hasConfidentMiss
                    ? 'Look first for any marked “Confident miss”: you were quite sure, but the answer was wrong.'
                    : 'Start with any wrong answer, or a correct answer you felt unsure about.')
                + ' Use an “Add a note” button to record what you want to revisit.'
                + (ob.signedIn ? ' History shows your trend from your second practice.' : ''),
            why: `${hasConfidentMiss ? WHY.confidentMiss : WHY.explanations} ${WHY.notes}`,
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
            body: WHY.topicPredictions,
            place: () => ({ after: $('topic-prediction-subtext') }),
            focusAfter: () => document.querySelector('#topic-prediction-list input'),
        },
        confidence: {
            title: 'Why we ask',
            body: WHY.confidence,
            place: () => ({ after: $('confidence-instructions') }),
            focusAfter: () => $('confidence-number'),
        },
        'score-prediction': {
            title: 'Why predict again?',
            body: WHY.prediction,
            place: () => ({ after: $('prediction-subtext') }),
            focusAfter: () => $('prediction-slider'),
        },
        calibration: {
            title: 'New to these numbers?',
            body: `${WHY.calibration} Open “What do these mean?” for a short explanation of each number.`,
            place: () => {
                const grid = document.querySelector('#score-summary .calib-grid');
                return grid ? { after: grid } : null;
            },
            focusAfter: () => document.querySelector('#score-summary .calib-explain summary'),
        },
        notes: {
            title: 'Keep notes as you review',
            body: `${WHY.notes} Use an “Add a note” button to pin a note to the section it’s about.`,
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

    // While the study onboarding is under way (study.js sets body.study-gated),
    // the tour and tips stay silent: they explain calibration, which must not
    // come before the pre-test. Only sign-in changes are followed.
    const studyGated = () => document.body.classList.contains('study-gated');
    const on = (name, fn) => document.addEventListener(`calibr:${name}`, (e) => {
        if (name !== 'auth' && name !== 'study-gate' && studyGated()) return;
        fn(e.detail || {});
    });

    on('auth', ({ user }) => { load(user); });

    // The study onboarding ended (pre-test submitted): offer the tour now
    on('study-gate', ({ gated }) => { if (!gated && ob.ready) render(); });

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
                body: 'Before seeing the questions, predict how many you’ll get right in each topic. Move the slider if its starting position isn’t your prediction.',
                why: WHY.topicPredictions,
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
                body: 'Choose the answer you think is right. You’ll see the correct answers after you submit the exam.',
                why: WHY.answer,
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
                title: 'How sure are you?',
                body: 'Rate how likely your answer is to be correct. There’s no starting value, so the number is entirely yours.',
                why: WHY.confidence,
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
                body: 'Now that you’ve answered everything, predict your total score.',
                why: WHY.prediction,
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
                why: WHY.calibration,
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
