"""
Accessibility tests for the Calibr frontend (WCAG 2.2 AA).

Runs the real frontend (index.html, app.js, styles.css) in headless Chromium
with every /api call answered by fixtures below, so no database is touched.
CDN scripts (MathJax, Chart.js) are replaced by small stubs.

- axe-core scans each screen in light and dark themes
- keyboard-only completion of a full exam
- the confidence input: no default, slider/number sync, validation
- focus management, Enter-key scoping, reflow at 320 CSS px
- notes: create and associate with a question using only the keyboard

Requires: playwright + a Chromium build, and axe-playwright-python.
    uv run --with playwright --with axe-playwright-python pytest tests/test_accessibility.py
Skipped automatically when those packages are missing.

Automated checks catch only part of WCAG; see docs/accessibility/ for the
manual checklist (screen readers, zoom, cognitive review).
"""

import json
import mimetypes
import re
from pathlib import Path

import pytest

sync_api = pytest.importorskip("playwright.sync_api")
axe_module = pytest.importorskip("axe_playwright_python.sync_playwright")

FRONTEND = Path(__file__).resolve().parent.parent / "frontend"
ORIGIN = "http://studio.test"
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]

QUESTIONS = [
    {"id": 11, "question_text": "Which measure is resistant to outliers?",
     "options": ["Mean", "Median", "Range", "Standard deviation"], "unit": 3, "unit_name": "Summarizing quantitative data"},
    {"id": 12, "question_text": "What is P(heads) for a fair coin?",
     "options": ["0", "0.25", "0.5", "1"], "unit": 7, "unit_name": "Probability"},
    {"id": 13, "question_text": "Which is a categorical variable?",
     "options": ["Height", "Eye color", "Age", "Weight"], "unit": 7, "unit_name": "Probability"},
]


def results_payload(submitted):
    """Results as the API returns them, computed from what the page sent."""
    correct = {11: 1, 12: 2, 13: 1}
    rows, brier, bias = [], 0.0, 0.0
    for q in QUESTIONS:
        answer = submitted["answers"][str(q["id"])]
        conf = submitted["confidence"][str(q["id"])]
        ok = answer == correct[q["id"]]
        brier += (conf / 100 - ok) ** 2
        bias += conf / 100 - ok
        rows.append({
            "question_id": q["id"], "question_text": q["question_text"], "options": q["options"],
            "user_answer": answer, "correct_answer": correct[q["id"]], "is_correct": ok,
            "confidence": conf, "unit": q["unit"], "unit_name": q["unit_name"],
        })
    n = len(QUESTIONS)
    score = sum(r["is_correct"] for r in rows)
    return {
        "exam_id": 501, "score": score, "total": n, "percentage": round(score / n * 100, 1),
        "average_confidence": sum(r["confidence"] for r in rows) / n,
        "brier_score": brier / n, "bias_score": bias / n,
        "predicted_score": submitted.get("predicted_score"), "results": rows,
        "topic_predictions": [],
    }


class FakeApi:
    """Answers the page's fetches; records what it submits."""

    def __init__(self):
        self.submitted = None
        self.notes = []

    def handle(self, route):
        req = route.request
        path = req.url[len(ORIGIN):].split("?")[0]
        method = req.method

        def ok(body, status=200):
            route.fulfill(status=status, content_type="application/json", body=json.dumps(body))

        if not path.startswith("/api/"):
            if "mathjax" in req.url:
                return route.fulfill(content_type="text/javascript",
                                     body="MathJax.typesetPromise = () => Promise.resolve();")
            if "chart.js" in req.url:
                return route.fulfill(content_type="text/javascript",
                                     body="window.Chart=class{constructor(){}destroy(){}};")
            file = FRONTEND / ("index.html" if path in ("", "/") else path.lstrip("/"))
            return route.fulfill(path=str(file), content_type=mimetypes.guess_type(str(file))[0])

        if path == "/api/auth/me":
            return ok({"id": 1, "email": "student@example.com"})
        if path == "/api/auth/csrf-token":
            return ok({"csrf_token": "t"})
        if path == "/api/exams/topics":
            return ok({"topics": [{"unit": "3", "unit_name": "Summarizing quantitative data", "count": 20},
                                  {"unit": "7", "unit_name": "Probability", "count": 20}]})
        if path == "/api/exams/start":
            return ok({"exam_id": 501, "questions": QUESTIONS})
        if path.endswith("/topic-predictions"):
            return ok({"ok": True})
        if path.endswith("/submit"):
            self.submitted = json.loads(req.post_data)
            return ok(results_payload(self.submitted))
        if re.fullmatch(r"/api/exams/\d+/notes", path):
            if method == "POST":
                body = json.loads(req.post_data)
                note = {"note_id": len(self.notes) + 1, "content": body["content"],
                        "association": body["association"],
                        "created_at": "2026-11-20T10:00:00Z", "updated_at": "2026-11-20T10:00:00Z"}
                self.notes.append(note)
                return ok(note, 201)
            return ok({"notes": self.notes})
        if re.fullmatch(r"/api/exams/\d+/results", path):
            return ok(results_payload({"answers": {"11": 1, "12": 2, "13": 0},
                                       "confidence": {"11": 80, "12": 65, "13": 30}, "predicted_score": 2}))
        if path == "/api/exams/statistics":
            return ok({"total_exams": 2, "accuracy": 66.7, "average_confidence": 70.0, "average_brier_score": 0.21})
        if path == "/api/exams/history":
            return ok({"exams": [{"id": 501, "completed_at": "2026-11-20T10:00:00Z", "score": 2,
                                  "total_questions": 3, "percentage": 66.7, "predicted_score": 2}]})
        if path == "/api/exams/trends":
            return ok({"trends": [
                {"exam_number": 1, "accuracy": 60, "average_confidence": 75, "predicted_percentage": 66.7,
                 "brier_score": 0.25, "bias_score": 0.15},
                {"exam_number": 2, "accuracy": 66.7, "average_confidence": 70, "predicted_percentage": None,
                 "brier_score": 0.2, "bias_score": 0.03}]})
        return ok({"detail": "not found"}, 404)


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def app(browser):
    """A page on the home screen, plus the fake API it talks to."""
    api = FakeApi()
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route(f"{ORIGIN}/**", api.handle)
    page.route("https://cdn.jsdelivr.net/**", api.handle)
    page.goto(f"{ORIGIN}/")
    page.wait_for_selector("#home-section.active #topic-options input")
    yield page, api
    assert errors == [], f"JavaScript errors: {errors}"
    context.close()


def axe_violations(page, context=None):
    results = axe_module.Axe().run(page, context=context, options={"runOnly": {"type": "tag", "values": AXE_TAGS}})
    return [
        f"{v['id']} ({v['impact']}): {v['help']} -> "
        + "; ".join(f"{n['target'][0]} [{n['failureSummary'].splitlines()[-1].strip()}]" for n in v["nodes"][:4])
        for v in results.response["violations"]
    ]


def set_theme(page, theme):
    page.evaluate("t => window.calibrTheme.set(t)", theme)


def start_exam(page):
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .topic-prediction-slider")


def answer_question(page, option_index, confidence):
    page.check(f"#option-{option_index}")
    page.fill("#confidence-number", str(confidence))
    page.click("#confirm-confidence-btn")


def finish_exam(page):
    page.click("#confirm-topic-predictions-btn")
    answer_question(page, 1, 80)
    page.click("#next-btn")
    answer_question(page, 2, 65)
    page.click("#next-btn")
    answer_question(page, 0, 30)
    page.click("#submit-btn")
    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#results-section.active .question-card", state="attached")


# ---------------------------------------------------------------------------
# axe-core scans (WCAG 2.0/2.1/2.2 A and AA rules)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("theme", ["light", "dark"])
def test_axe_home_login_register(app, theme):
    page, _ = app
    set_theme(page, theme)
    assert axe_violations(page) == []
    page.evaluate("showSection('login-section')")
    assert axe_violations(page) == []
    page.evaluate("showSection('register-section')")
    assert axe_violations(page) == []


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_axe_password_reset_and_verification(app, theme):
    page, _ = app
    set_theme(page, theme)
    # Unverified-email banner with a status line
    page.evaluate("state.user.email_verified = false; updateVerifyBanner();"
                  "setNotice('verify-banner-status', 'We sent a new verification link')")
    assert page.is_visible("#verify-banner")
    assert axe_violations(page) == []
    page.evaluate("setNotice('forgot-notice', 'If an account exists for that email, we sent a link.');"
                  "showSection('forgot-password-section')")
    assert axe_violations(page) == []
    page.evaluate("showFormError(document.getElementById('reset-error'), 'This reset link has expired.');"
                  "showSection('reset-password-section')")
    assert axe_violations(page) == []
    page.evaluate("document.getElementById('verify-email-continue').hidden = false;"
                  "showSection('verify-email-section')")
    assert axe_violations(page) == []
    page.evaluate("setNotice('login-notice', 'Your password has been changed.'); showSection('login-section')")
    assert axe_violations(page) == []


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_axe_exam_flow(app, theme):
    page, _ = app
    set_theme(page, theme)
    start_exam(page)
    assert axe_violations(page) == [], "topic prediction panel"
    page.click("#confirm-topic-predictions-btn")
    page.check("#option-1")
    assert axe_violations(page) == [], "question with confidence panel"
    page.click("#confirm-confidence-btn")  # no value -> inline error
    assert axe_violations(page) == [], "confidence error state"


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_axe_results_expanded(app, theme):
    page, _ = app
    set_theme(page, theme)
    start_exam(page)
    finish_exam(page)
    page.evaluate("document.querySelectorAll('#results-section details').forEach(d => d.open = true)")
    assert axe_violations(page) == []


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_axe_history(app, theme):
    page, _ = app
    set_theme(page, theme)
    page.evaluate("showHistory()")
    page.wait_for_selector("#history-list .history-item")
    page.evaluate("document.querySelector('.chart-data').open = true")
    assert axe_violations(page) == []


# ---------------------------------------------------------------------------
# Keyboard-only exam, focus management, payload regression
# ---------------------------------------------------------------------------

def focused_id(page):
    return page.evaluate("document.activeElement && document.activeElement.id")


def test_keyboard_only_full_exam(app):
    page, api = app
    kb = page.keyboard

    page.focus("#start-btn")
    kb.press("Enter")
    page.wait_for_selector("#topic-prediction-panel .topic-prediction-slider")
    assert page.evaluate("document.activeElement.classList.contains('topic-prediction-slider')")
    kb.press("ArrowRight")
    kb.press("Enter")  # Enter inside the panel confirms the predictions
    page.wait_for_function("document.activeElement.id === 'question-text'")

    expected_conf = {}
    for i, q in enumerate(QUESTIONS):
        assert page.inner_text("#question-text") == q["question_text"]
        kb.press("Tab")  # into the radio group
        assert page.evaluate("document.activeElement.name") == "answer"
        kb.press("Space")  # select the first option
        kb.press("ArrowDown")  # move to (and select) the second
        assert page.is_checked("#option-1")
        kb.press("Tab")  # -> slider (the panel follows the answers)
        assert focused_id(page) == "confidence-slider"
        if i == 0:
            kb.press("End")  # slider by keyboard: 100
            kb.press("ArrowLeft")  # 99
            expected_conf[q["id"]] = 99
            assert page.input_value("#confidence-number") == "99"
            kb.press("Enter")
        else:
            kb.press("Tab")  # -> number box
            assert focused_id(page) == "confidence-number"
            value = 40 + i * 7
            kb.type(str(value))
            expected_conf[q["id"]] = value
            kb.press("Enter")
        # Focus continues from the visible Next / Submit button
        expected = "submit-btn" if i == len(QUESTIONS) - 1 else "next-btn"
        assert focused_id(page) == expected
        kb.press("Enter")
        if i < len(QUESTIONS) - 1:
            assert focused_id(page) == "question-text"

    assert focused_id(page) == "prediction-slider"
    kb.press("Home")
    kb.press("ArrowRight")
    kb.press("Enter")
    page.wait_for_selector("#results-section.active .question-card", state="attached")
    assert focused_id(page) == "results-heading"

    # Regression: the page submits exactly what was entered, as integers
    assert api.submitted["confidence"] == {str(k): v for k, v in expected_conf.items()}
    assert api.submitted["answers"] == {"11": 1, "12": 1, "13": 1}
    assert api.submitted["predicted_score"] == 1

    # Results question rows are disclosure buttons reachable by Tab and Enter
    summary = page.locator(".unit-section > summary").first
    summary.focus()
    kb.press("Enter")
    assert page.evaluate("document.querySelector('.unit-section').open")


def test_confidence_has_no_default_and_validates(app):
    page, _ = app
    start_exam(page)
    page.click("#confirm-topic-predictions-btn")
    page.check("#option-0")

    slider = page.locator("#confidence-slider")
    assert page.input_value("#confidence-number") == ""
    assert slider.get_attribute("aria-valuetext") == "Not set"
    assert "is-unset" in slider.get_attribute("class")

    # Missing value
    page.click("#confirm-confidence-btn")
    assert page.is_visible("#confidence-error")
    assert "0 to 100" in page.inner_text("#confidence-error")
    assert page.get_attribute("#confidence-number", "aria-invalid") == "true"
    assert focused_id(page) == "confidence-number"
    assert "confidence-error" in page.get_attribute("#confidence-number", "aria-describedby")

    # Out of range / not a whole number
    for bad in ["150", "7.5"]:
        page.fill("#confidence-number", bad)
        page.click("#confirm-confidence-btn")
        assert "whole number from 0 to 100" in page.inner_text("#confidence-error")
        assert page.is_visible("#confidence-modal")

    # Typing a valid value updates the slider and clears the error
    page.fill("#confidence-number", "73")
    assert page.input_value("#confidence-slider") == "73"
    assert slider.get_attribute("aria-valuetext") == "73 percent"
    assert page.is_hidden("#confidence-error")
    assert page.get_attribute("#confidence-number", "aria-invalid") is None

    # Clearing the box returns to "not set"
    page.fill("#confidence-number", "")
    assert slider.get_attribute("aria-valuetext") == "Not set"

    # Both 0 and 100 are accepted and stored as given
    page.fill("#confidence-number", "0")
    page.click("#confirm-confidence-btn")
    assert page.evaluate("state.userConfidence[11]") == 0


def test_next_without_answer_reports_and_focuses(app):
    page, _ = app
    start_exam(page)
    page.click("#confirm-topic-predictions-btn")
    page.click("#next-btn")
    assert page.get_attribute("#error-message", "role") == "alert"
    assert "select an answer" in page.inner_text("#error-message")
    assert page.evaluate("document.activeElement.name") == "answer"
    assert page.get_attribute("#options-container", "aria-describedby") == "error-message"
    # Answering clears the error; nothing typed so far is lost
    page.check("#option-2")
    assert page.is_hidden("#error-message")
    assert page.evaluate("state.userAnswers[11]") == 2


def test_answer_choices_are_a_labelled_radio_group(app):
    page, _ = app
    start_exam(page)
    page.click("#confirm-topic-predictions-btn")
    page.wait_for_selector("#option-0")
    assert page.evaluate("document.getElementById('options-container').tagName") == "FIELDSET"
    assert page.inner_text("#options-legend") == "Answer choices for question 1 of 3"
    assert page.locator("#options-list input[type=radio][name=answer]").count() == 4
    for i in range(4):
        assert page.locator(f"label[for=option-{i}]").count() == 1


def test_enter_outside_panel_keeps_its_meaning(app):
    page, api = app
    start_exam(page)
    page.focus(".studio-practice-link")
    page.keyboard.press("Enter")  # activates the sidebar button, not "Start questions"
    page.wait_for_selector("#home-section.active")
    assert page.evaluate("state.pendingTopicPrediction") is True


def test_skip_link_is_first_and_moves_to_main(app):
    page, _ = app
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.className") == "skip-link"
    assert page.is_visible(".skip-link")
    page.keyboard.press("Enter")
    assert focused_id(page) == "main-content"


def test_logout_and_history_items_are_buttons(app):
    page, _ = app
    assert page.locator("#auth-status button[data-logout]").count() == 1
    page.evaluate("showHistory()")
    page.wait_for_selector("#history-list button.history-item")
    page.focus("#history-list button.history-item")
    page.keyboard.press("Enter")
    page.wait_for_selector("#results-section.active .question-card", state="attached")
    assert page.title().startswith("Exam results")


def test_chart_toggle_state_and_data_table(app):
    page, _ = app
    page.evaluate("showHistory()")
    page.wait_for_selector("#chart-data-table table", state="attached")
    assert page.get_attribute("#show-performance-chart", "aria-pressed") == "true"
    page.click("#show-calibration-chart")
    assert page.get_attribute("#show-calibration-chart", "aria-pressed") == "true"
    assert page.get_attribute("#show-performance-chart", "aria-pressed") == "false"
    rows = page.locator("#chart-data-table tbody tr")
    assert rows.count() == 2
    first = rows.nth(0).text_content()
    assert "0.250" in first and "+0.150" in first


def test_results_have_plain_language_summary(app):
    page, _ = app
    start_exam(page)
    finish_exam(page)
    text = page.inner_text(".results-plain")
    assert text.startswith("You answered 2 of 3 questions correctly (66.7%)")
    assert "average confidence was 58.3%, 8 percentage points lower than your accuracy" in text
    assert "Brier score" in text
    headings = page.locator("#results-section h3").all_inner_texts()
    assert "Calibration" in [h.strip().title() for h in headings]


# ---------------------------------------------------------------------------
# Reflow (1.4.10): no horizontal scrolling at 320 CSS px
# ---------------------------------------------------------------------------

def assert_no_horizontal_scroll(page, where):
    overflow = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert overflow <= 1, f"{where}: page scrolls sideways by {overflow}px at 320px"


def test_reflow_at_320px(app):
    page, _ = app
    page.set_viewport_size({"width": 320, "height": 640})
    assert_no_horizontal_scroll(page, "home")
    start_exam(page)
    assert_no_horizontal_scroll(page, "topic predictions")
    page.click("#confirm-topic-predictions-btn")
    page.check("#option-1")
    assert_no_horizontal_scroll(page, "question + confidence")
    page.click("#confirm-confidence-btn")
    page.fill("#confidence-number", "50")
    page.click("#confirm-confidence-btn")
    page.click("#next-btn")
    answer_question(page, 2, 65)
    page.click("#next-btn")
    answer_question(page, 0, 30)
    page.click("#submit-btn")
    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#results-section.active .question-card", state="attached")
    page.evaluate("document.querySelectorAll('#results-section details').forEach(d => d.open = true)")
    assert_no_horizontal_scroll(page, "results")


# ---------------------------------------------------------------------------
# Notes: keyboard creation and association
# ---------------------------------------------------------------------------

def test_note_created_and_pinned_with_keyboard(app):
    page, api = app
    start_exam(page)
    finish_exam(page)
    kb = page.keyboard
    page.focus("#notes-dropdown > summary")
    kb.press("Enter")  # open the notebook; empty -> focus goes to the textarea
    page.wait_for_function("document.activeElement.id === 'note-content'")
    kb.type("Revisit medians")

    trigger = page.locator("#note-association .assoc-trigger")
    trigger.focus()
    kb.press("ArrowDown")  # open the picker
    assert trigger.get_attribute("aria-expanded") == "true"
    # Move to the first topic, open it with ->, pick its first question
    for _ in range(3):
        kb.press("ArrowDown")
    assert page.evaluate("document.activeElement.dataset.key").startswith("t:")
    kb.press("ArrowRight")
    kb.press("ArrowDown")  # past "Whole topic" to Q1
    kb.press("Enter")
    assert "Q1" in trigger.inner_text()

    page.focus("#note-content")
    kb.press("Control+Enter")
    page.wait_for_function("document.getElementById('note-status').textContent.length > 0")
    assert api.notes[-1]["association"] == {"type": "question", "id": "11"}
    assert "pinned to Q1" in page.inner_text("#note-status")

    # With a note pinned, the topic/question rows show a count badge (not a nested button)
    page.evaluate("document.querySelectorAll('#results-section details').forEach(d => d.open = true)")
    badge = page.locator(".question-card summary [data-note-pin]").first
    assert badge.evaluate("el => el.tagName") == "SPAN"
    assert "1 note" in badge.inner_text()
    assert axe_violations(page) == []
