# StatCal / Study Studio — WCAG 2.2 AA Accessibility Report

Date: 2026-11-20 · Scope: `frontend/index.html`, `frontend/app.js`, `frontend/styles.css` · Backend, scoring, Brier/bias formulas and API: **unchanged**.

**Status key:** ✅ Met (verified by automated test) · ☑️ Met (by implementation/inspection, needs manual confirmation) · ⚠️ Partial · ❌ Not met · — Not applicable

> Automated tests passing does **not** mean the app is fully WCAG compliant. Items marked ☑️/⚠️ need the manual checks at the end, especially the screen reader runs.

---

## 1. Audit: what was found, and what was done

| # | Issue found | Component | WCAG | Severity | Fix |
|---|---|---|---|---|---|
| 1 | Logout was a `<span onclick>`, so keyboard users could not reach it | Header | 2.1.1, 4.1.2 | Critical | Changed to a `<button>` |
| 2 | History attempts were `<div onclick>`, so keyboard users could not reach them | History | 2.1.1, 4.1.2 | Critical | Changed to `<button>`s with a spoken score and "View results" |
| 3 | Note buttons sat inside `<summary>` (a button inside a button), so screen readers could not reach them | Results topic/question rows | 4.1.2 | High | Changed to a non-interactive note-count badge. The "+ Add a note" control inside each row stays. |
| 4 | Confidence started at 50%. This anchors the estimate, and pressing Enter at once silently stored 50 | Confidence panel | 3.3.2 (validity) | High | Starts with no value. The slider thumb is hidden and the slider reads "Not set". The student must set a value. |
| 5 | Confidence could only be set with the slider (step 5) | Confidence panel | 2.5.7, 2.1.1 | High | Added a 0–100 number box kept in sync with the slider (both use step 1) |
| 6 | Exam errors were not announced, not linked to a field, and did not move focus | Exam | 3.3.1, 4.1.3 | High | `role="alert"`; the fieldset's `aria-describedby` points to the error; focus moves to the field that fixes it; the message says how to fix it |
| 7 | Focus was lost after Confirm, Next and Submit (the focused button disappeared or the page section changed) | Exam, results | 2.4.3 | High | Focus moves to the next question's heading, to Next/Submit, or to the results heading |
| 8 | A global Enter handler confirmed panels even when focus was elsewhere (e.g. on a sidebar link) | Exam | 3.2.2, 2.1.1 | Medium | Enter only acts inside the open panel, and never on buttons or links |
| 9 | Answer radios had no group or label | Exam | 1.3.1 | Medium | `<fieldset>` with the legend "Answer choices for question N of M"; selection uses the `change` event |
| 10 | No skip link; changing section kept the same page title and left focus where it was | Global | 2.4.1, 2.4.2, 2.4.3 | Medium | Skip link added; title is updated per section; focus moves to the section heading |
| 11 | History charts were canvases with no text alternative | History | 1.1.1, 1.3.1 | Medium | `role="img"` labels plus a "Show chart data as a table" disclosure with every plotted value |
| 12 | Chart toggle did not expose its state | History | 4.1.2 | Low | `aria-pressed` and `aria-controls` |
| 13 | Pressed theme button text was 3.6:1 (needs 4.5:1) | Sidebar | 1.4.3 | Medium | Pressed button now uses inverted colors |
| 14 | `--studio-subtle` text was 3.8–4.4:1 on light surfaces | Notes, picker | 1.4.3 | Medium | Darkened to `#5b685d` (now ≥4.79:1) |
| 15 | Input, option and slider-track edges were 1.6–2.3:1 | Forms, exam | 1.4.11 | Medium | New `--studio-input-edge` token (≥3:1 in both themes) |
| 16 | Amber focus ring was 1.5:1 on the green sidebar | Sidebar | 1.4.11, 2.4.7 | Medium | The ring uses the sidebar ink color there |
| 17 | Login/register links were told apart by color only | Auth | 1.4.1 | Medium | Underlined |
| 18 | No `autocomplete` on email/password; password rules were not linked to the field | Auth | 1.3.5, 3.3.2 | Medium | `autocomplete` values added; rules linked with `aria-describedby`; errors use `role="alert"` |
| 19 | The note toast disappeared after 6 s even while hovered or focused | Notes | 2.2.1 | Low | The timer pauses while the pointer or focus is on the toast |
| 20 | Prediction sliders had duplicate `aria-live` readouts (noisy) | Predictions | 4.1.3 | Low | Replaced with `aria-valuetext` ("3 of 5 correct") |
| 21 | "Calibration" and "By topic" were styled `<p>`s, not headings; there was no plain-language summary of the results | Results | 1.3.1, 2.4.6 | Low | Changed to `<h3>`s; added one sentence relating confidence to accuracy and the Brier score (built from the existing values and verdicts) |
| 22 | The user's email was inserted into the header without escaping | Header | (robustness) | Low | Escaped |

---

## 2. Results by WCAG 2.2 success criterion (A and AA)

**Perceivable**
- **1.1.1 Non-text content**: ✅ Charts have labels and a data table. Icons are `aria-hidden` and have text equivalents. The dot plot is `role="img"` with a summary.
- **1.3.1 Info and relationships**: ✅ Fieldsets and legends, labelled inputs, real headings, a data table with `scope`. ⚠️ Topic headings (`h3`) sit inside `<summary>`, and some screen readers drop heading semantics there (not changed; needs a manual check).
- **1.3.2 Meaningful sequence**: ☑️ DOM order matches visual order (answers → confidence → Next).
- **1.3.3 Sensory characteristics**: ☑️ Instructions do not rely on shape or position.
- **1.3.4 Orientation**: ☑️ No orientation lock.
- **1.3.5 Identify input purpose**: ✅ `autocomplete` on email and password fields.
- **1.4.1 Use of color**: ✅ Correct/incorrect uses an icon plus hidden text; verdicts are words ("Slightly overconfident"); links are underlined; errors have a ⚠ prefix and a thicker border.
- **1.4.2 Audio control**: — No audio.
- **1.4.3 Contrast (minimum)**: ✅ axe passes in light and dark themes on every screen.
- **1.4.4 Resize text**: ☑️ Text is sized in rem/em and nothing is fixed-height. Check at 200% zoom manually.
- **1.4.5 Images of text**: — None.
- **1.4.10 Reflow**: ✅ No horizontal scroll at 320 CSS px on home, predictions, question, confidence and expanded results (tested). ⚠️ The history data table scrolls horizontally inside its own box. Data tables are allowed to do this.
- **1.4.11 Non-text contrast**: ✅ Control edges, slider tracks and focus rings are ≥3:1. ⚠️ The decorative progress-bar track is 1.4:1. It is backed up by the "Question N of M" text.
- **1.4.12 Text spacing**: ☑️ No fixed-height text containers (manual bookmarklet check recommended).
- **1.4.13 Content on hover/focus**: ☑️ The association picker can be dismissed with Esc and stays open while hovered. The toast now persists while hovered or focused.

**Operable**
- **2.1.1 Keyboard**: ✅ A whole exam (predictions → answers → confidence by slider *and* by typing → exam prediction → results → expand rows) is completed with the keyboard only in a test. Notes can be created and pinned to a question by keyboard (tested).
- **2.1.2 No keyboard trap**: ✅ No traps. Panels are inline, not modal.
- **2.1.4 Character key shortcuts**: ✅ The only shortcuts are Enter (inside panels) and Ctrl/⌘+Enter (in note boxes). There are no single-character shortcuts.
- **2.2.1 Timing adjustable**: ✅ No exam time limit. The toast pauses on hover and focus.
- **2.2.2 Pause, stop, hide**: ✅ Only short transitions. `prefers-reduced-motion` turns them all off.
- **2.3.1 Three flashes**: ✅ None.
- **2.4.1 Bypass blocks**: ✅ Skip link (tested) plus landmarks.
- **2.4.2 Page titled**: ✅ The title changes per section ("Exam results | Calibr Study Studio").
- **2.4.3 Focus order**: ✅ Focus is managed on every step change (tested).
- **2.4.4 Link purpose**: ☑️ Links are clear from their text.
- **2.4.5 Multiple ways**: — A single-page app with a few task screens. The sidebar nav reaches each one.
- **2.4.6 Headings and labels**: ✅ Descriptive headings and labels; icon buttons have accessible names.
- **2.4.7 Focus visible**: ✅ A 2–3 px focus ring everywhere, with a contrasting color on the sidebar.
- **2.4.11 Focus not obscured (minimum)**: ⚠️ Nothing is sticky. The bottom note toast can briefly cover a focused element. Mitigated with `scroll-padding-bottom`, a dismiss button, and auto-hide. Check manually.
- **2.5.1 Pointer gestures**: ✅ No multipoint or path gestures.
- **2.5.2 Pointer cancellation**: ☑️ Native click (up-event) activation.
- **2.5.3 Label in name**: ✅ Visible labels are part of the accessible names (e.g. "Edit" → "Edit note: …").
- **2.5.4 Motion actuation**: — None.
- **2.5.7 Dragging movements**: ✅ There is no drag-and-drop anywhere. Notes are associated with a click/keyboard picker. Confidence has a typed number box. ⚠️ The topic and exam *prediction* sliders have no number box, but clicking a point on the track or using arrow keys works without dragging.
- **2.5.8 Target size (minimum)**: ✅ Every control is ≥24×24 px (smallest: the note badge at 24 px and the toast close at 28 px).

**Understandable**
- **3.1.1 Language of page**: ✅ `lang="en"`.
- **3.1.2 Language of parts**: — None.
- **3.2.1 On focus / 3.2.2 On input**: ✅ Choosing an answer reveals the confidence panel *below* it without moving focus (announced politely). Enter no longer confirms panels from outside them.
- **3.2.3 Consistent navigation / 3.2.4 Consistent identification**: ☑️ The sidebar is the same on every screen.
- **3.2.6 Consistent help**: ✅ “How Calibr works” and “Replay tour” sit in the sidebar navigation, in the same place on every screen (added with onboarding, 23 Nov).
- **3.3.1 Error identification**: ✅ Errors are announced, name the field, and focus moves to it (tested).
- **3.3.2 Labels or instructions**: ✅ The confidence instructions explain that confidence is the probability that the selected answer is correct. Password rules are linked to the field.
- **3.3.3 Error suggestion**: ✅ Messages say how to fix the problem ("a whole number from 0 to 100").
- **3.3.4 Error prevention**: ☑️ The exam prediction step comes before submission. Deleting a note asks for confirmation.
- **3.3.7 Redundant entry**: ✅ Answers and confidence are kept when an error occurs; the email is pre-filled after registering.
- **3.3.8 Accessible authentication (minimum)**: ✅ Email/password with `autocomplete` (password managers and paste work). No cognitive test.

**Robust**
- **4.1.2 Name, role, value**: ✅ No nested interactive controls. `aria-pressed`, `aria-expanded` and `aria-valuetext` are set. All interactive elements are native or follow the listbox pattern (picker).
- **4.1.3 Status messages**: ✅ `role="status"` for "Confidence of 70% saved", note saved/moved/deleted and the topic hint; `role="alert"` for errors.

---

## 3. Results by feature

**Confidence rating**
- ✅ Keeps the 0–100% scale. The slider and number box always agree, and both store the same integer through `handleConfidence()` (tested: the submitted payload matches what was entered).
- ✅ No default value. Confirming without a value gives an error and moves focus to the number box. 150 and 7.5 are rejected with a clear message.
- ✅ Instructions explain that confidence is a probability. The value is read out as "73 percent" or "Not set".
- ⚠️ **Behavior change:** the slider step changed from 5 to 1, so typed and slider values can't disagree. Keyboard users who start on the slider begin from its midpoint, because a native range input has no empty state. The thumb stays hidden until the value is set, and the number box avoids this entirely.

**Assessment workflow**
- ✅ "Question N of M (Unit X)" is shown as text, in the legend and in a progress bar. Focus goes to each new question.
- ✅ Errors name the problem and the fix. Answers are kept.
- ✅ Nothing reveals the correct answer before submission. The accessibility text says nothing about correctness during the exam.
- ⚠️ There is still no "Previous question" button, and confidence can't be revised once confirmed (existing design, not changed).

**Results and calibration feedback**
- ✅ A plain-language sentence: "You answered 2 of 3 correctly (66.7%). Your average confidence was 58.3%, 8 percentage points lower than your accuracy: slightly underconfident. Your Brier score was 0.08 (excellent; 0 is perfect, lower is better)."
- ✅ Every chart or plot also has text (dot plot `aria-label`, history data table).
- ✅ Topic and question rows are native `<details>`, so the expanded/collapsed state is exposed.
- ⚠️ When a topic or question row has notes, its header shows a count badge instead of a button. Mouse users can still click the badge to jump to the notes.

**Reflection notes**
- ✅ Labelled text boxes. Notes are pinned to a question or metric with a keyboard picker (arrows, →/←, Enter, Esc). Edit, Move and Delete buttons are named per note. Results are announced through `role="status"`. There is no drag-and-drop.

**Predictions (topic and exam)**
- ✅ Keyboard-operable, with `aria-valuetext`. Enter only works inside the panel.
- ❌ **Not changed:** these sliders still start at ⌈n/2⌉, which may anchor predictions the same way the old 50% confidence default did. Changing this alters the prediction measurement, so it is left for a product decision.

---

## 4. Tests

`tests/test_accessibility.py` (19 tests) uses Playwright with headless Chromium and axe-core 4.x. The API is mocked, so no database is touched. Run:

```
uv run --with pytest --with playwright --with axe-playwright-python pytest tests/test_accessibility.py
```

- axe (WCAG 2.0/2.1/2.2 A and AA tags) on login, register, home, topic predictions, question + confidence, confidence error, expanded results (with and without notes) and history (with the data table open), each in **light and dark**: **0 violations**
- Keyboard-only full exam, plus a payload regression check (confidence and answers submitted exactly as entered)
- No confidence default; validation; slider/number sync; 0 and 100 accepted
- Missing-answer error: alert, `aria-describedby`, focus
- Fieldset and legend; skip link; Enter scoping; logout and history buttons; chart `aria-pressed` and data table; plain-language summary; reflow at 320 px; keyboard note creation and pinning

**Onboarding** (`tests/test_onboarding_ui.py`, 16 tests, same setup): axe on the welcome card, coach marks (steps 2–7), tips, checklist, History tip and all four primer screens in light and dark; the full guided tour; coach marks never move focus except after their own buttons; Esc skips; one-time tips; checklist progress and the phone layout; warm-up validation; reflow at 320 px; signed-out progress kept in the browser. Coach marks are a ring plus an explanation in the page flow; nothing is dimmed or covered (1.4.3, 2.4.11).

**Full suite:** 186 passed, 1 failed. The failure, `test_db.py::test_init_db_loads_all_exam_question_files`, is **pre-existing**: it fails the same way with these changes stashed, probably because of the two untracked files in `exam-questions/`. The backend scoring tests (`test_services.py`) pass, and no scoring code was touched.

---

## 5. Manual testing checklist (not automatable)

**Keyboard**
- [ ] Tab from page load: the skip link appears first, and Enter jumps to main.
- [ ] Complete an exam without a mouse. Check that the focus ring is always visible and never hidden behind the toast.

**Screen readers** (NVDA + Firefox/Chrome, VoiceOver + Safari, VoiceOver iOS, TalkBack)
- [ ] The answer group is announced as "Answer choices for question 1 of 5, radio group".
- [ ] After choosing an answer, "rate your confidence below" is announced politely, without stealing focus.
- [ ] The slider reads "Not set", then "73 percent"; the number box reads "Confidence, %"; an error is read out on Confirm.
- [ ] "Confidence of 70% saved" is announced, and focus lands on Next.
- [ ] Results: the summary sentence, the headings list (H2 Exam results → H3 Summary / Calibration / By topic), and whether topic headings inside `<summary>` are announced ⚠️.
- [ ] Notes: the picker is announced as a listbox, and "Saved and pinned to Q1" is announced.
- [ ] MathJax formulas in questions are read correctly (MathJax assistive MathML).

**Visual**
- [ ] 200% browser zoom and 200% text-only zoom (Firefox): nothing is clipped or overlapping.
- [ ] 400% zoom (≈320 px): no sideways scrolling except inside the data table.
- [ ] Text-spacing bookmarklet (1.4.12).
- [ ] Windows High Contrast / forced-colors: the slider thumb, radio selection and focus rings stay visible.
- [ ] The Chart.js lines are told apart by more than color (the predicted line is dashed; accuracy and confidence are solid — consider adding point styles).

**Cognitive**
- [ ] A student reads the confidence instructions and the plain-language summary and can explain what over/underconfidence means.
- [ ] Error messages are understood without help.

---

## 6. Outstanding concerns
1. ❌ Prediction sliders still have a midpoint default (product decision needed).
2. ⚠️ Topic headings inside `<summary>` may lose heading semantics in some screen readers.
3. ⚠️ The note toast can briefly overlap focus (2.4.11). It is mitigated, but not structurally impossible.
4. ⚠️ Chart.js series in the performance chart rely partly on color. The data table is the full text alternative.
5. ⚠️ No real screen reader testing has been done yet (section 5).
6. Pre-existing `test_db.py` failure, unrelated to this work.
