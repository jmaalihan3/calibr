"""
Calibration switch UI tests: a practice with calibration off is questions only,
its results have no calibration feedback, and History shows which exams it
covers. Calibration is back on for the next exam.

Same setup as test_accessibility.py: the real frontend in headless Chromium,
every /api call answered by a fake (no database), axe-core for WCAG 2.2 AA.

Run:
    uv run --with pytest --with playwright --with axe-playwright-python pytest tests/test_calibration_toggle_ui.py
Skipped automatically when those packages are missing.
"""

import json

import pytest

from tests.test_accessibility import (  # noqa: F401  (browser is a fixture)
    ORIGIN, QUESTIONS, FakeApi, assert_no_horizontal_scroll, axe_violations, browser,
)

CORRECT = {11: 1, 12: 2, 13: 1}


def accuracy_only_results(submitted):
    """Results for an exam taken with calibration off, as the API returns them."""
    rows = []
    for q in QUESTIONS:
        answer = submitted["answers"][str(q["id"])]
        rows.append({
            "question_id": q["id"], "question_text": q["question_text"], "options": q["options"],
            "user_answer": answer, "correct_answer": CORRECT[q["id"]], "is_correct": answer == CORRECT[q["id"]],
            "confidence": None, "calibrated": None, "unit": q["unit"], "unit_name": q["unit_name"],
        })
    score = sum(r["is_correct"] for r in rows)
    return {
        "exam_id": 502, "score": score, "total": len(rows), "percentage": round(score / len(rows) * 100, 1),
        "calibration_enabled": False, "average_confidence": None, "brier_score": None, "bias_score": None,
        "predicted_score": None, "predicted_percentage": None, "prediction_error": None,
        "topic_predictions": [], "results": rows,
    }


class ToggleApi(FakeApi):
    """FakeApi that honours the calibration choice and records every request."""

    def __init__(self):
        super().__init__()
        self.start_bodies = []
        self.paths = []

    def handle(self, route):
        req = route.request
        path = req.url[len(ORIGIN):].split("?")[0] if req.url.startswith(ORIGIN) else ""
        self.paths.append(path)

        def ok(body, status=200):
            route.fulfill(status=status, content_type="application/json", body=json.dumps(body))

        if path == "/api/onboarding":
            return ok({"detail": "not found"}, 404)
        if path == "/api/exams/start":
            body = json.loads(req.post_data)
            self.start_bodies.append(body)
            return ok({"exam_id": 502, "calibration_enabled": body.get("calibration", True), "questions": QUESTIONS})
        if path.endswith("/submit") and self.start_bodies and self.start_bodies[-1].get("calibration") is False:
            self.submitted = json.loads(req.post_data)
            return ok(accuracy_only_results(self.submitted))
        if path == "/api/exams/statistics":
            return ok({"total_exams": 3, "accuracy": 66.7, "average_confidence": 70.0,
                       "average_brier_score": 0.21, "calibrated_exams": 2})
        if path == "/api/exams/history":
            return ok({"exams": [
                {"id": 502, "completed_at": "2026-11-21T10:00:00Z", "score": 2, "total_questions": 3,
                 "percentage": 66.7, "predicted_score": None, "calibration_enabled": False},
                {"id": 501, "completed_at": "2026-11-20T10:00:00Z", "score": 2, "total_questions": 3,
                 "percentage": 66.7, "predicted_score": 2, "calibration_enabled": True}]})
        if path == "/api/exams/trends":
            return ok({"trends": [
                {"exam_number": 1, "accuracy": 60, "average_confidence": 75, "predicted_percentage": 66.7,
                 "brier_score": 0.25, "bias_score": 0.15, "calibration_enabled": True},
                {"exam_number": 2, "accuracy": 66.7, "average_confidence": None, "predicted_percentage": None,
                 "brier_score": None, "bias_score": None, "calibration_enabled": False},
                {"exam_number": 3, "accuracy": 70, "average_confidence": 72, "predicted_percentage": 70,
                 "brier_score": 0.2, "bias_score": 0.03, "calibration_enabled": True}]})
        return super().handle(route)


@pytest.fixture
def page(browser):
    api = ToggleApi()
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route(f"{ORIGIN}/**", api.handle)
    page.route("https://cdn.jsdelivr.net/**", api.handle)
    page.goto(f"{ORIGIN}/")
    page.wait_for_selector("#home-section.active #topic-options input")
    page.api = api
    yield page
    assert errors == [], f"JavaScript errors: {errors}"
    context.close()


def test_switch_is_on_by_default_and_accessible(page):
    assert page.is_checked("#calibration-toggle")
    assert page.get_attribute("#calibration-toggle", "aria-describedby") == "calibration-hint"
    assert axe_violations(page) == []


def test_hint_follows_the_switch(page):
    assert page.inner_text("#calibration-hint").startswith("Rate how sure you are of each answer")
    page.uncheck("#calibration-toggle")
    assert page.inner_text("#calibration-hint") == (
        "Questions only: no confidence ratings, predictions or calibration results for this exam."
    )
    page.check("#calibration-toggle")
    assert page.inner_text("#calibration-hint").startswith("Rate how sure you are of each answer")


def test_what_changes_explains_on_and_off(page):
    explain = page.locator("#calibration-field details")
    assert explain.get_attribute("open") is None  # closed until asked for
    assert not page.is_visible(".calibration-compare")

    # Keyboard: Tab from the switch reaches the disclosure; Enter opens it
    page.focus("#calibration-toggle")
    page.keyboard.press("Tab")
    assert page.evaluate("document.activeElement.textContent") == "What changes?"
    page.keyboard.press("Enter")
    assert page.is_visible(".calibration-compare")

    rows = page.locator(".calibration-compare tbody tr")
    assert [t.strip() for t in rows.locator("th").all_text_contents()] == [
        "Before the questions", "Each question", "Before submitting", "Results", "History",
    ]
    assert "Answer only" in rows.nth(1).inner_text()
    assert "accuracy only" in rows.nth(4).inner_text()
    assert "Why keep it on:" in explain.inner_text()
    assert "back on for your next exam" in explain.inner_text()
    assert axe_violations(page) == []


def test_what_changes_stacks_on_a_phone(page):
    page.set_viewport_size({"width": 320, "height": 640})
    page.click("#calibration-field summary")
    assert_no_horizontal_scroll(page, "home with 'What changes?' open")
    first_off = page.locator(".calibration-compare tbody tr").nth(1).locator("td").nth(1)
    assert page.evaluate("el => getComputedStyle(el).display", first_off.element_handle()) == "block"
    assert axe_violations(page) == []


def test_practice_with_calibration_off_is_questions_only(page):
    api = page.api
    page.uncheck("#calibration-toggle")
    page.click("#start-btn")

    # No topic predictions: straight to the first question
    page.wait_for_selector("#question-text:has-text('resistant to outliers')")
    assert not page.is_visible("#topic-prediction-panel")
    assert api.start_bodies[-1]["calibration"] is False

    # Answering never asks for confidence; Next works without it
    for option in (1, 2):
        page.check(f"#option-{option}")
        assert not page.is_visible("#confidence-modal")
        page.click("#next-btn")
    page.check("#option-0")
    assert not page.is_visible("#confidence-modal")

    # Submitting skips the score prediction and sends answers only
    page.click("#submit-btn")
    page.wait_for_selector("#results-section.active")
    assert not page.is_visible("#prediction-panel")
    assert api.submitted == {"answers": {"11": 1, "12": 2, "13": 0}}
    assert not any(p.endswith("/topic-predictions") for p in api.paths)

    # Results: score and feedback, no calibration
    summary = page.inner_text("#score-summary")
    assert "Calibration was off for this practice." in summary
    assert "Avg. confidence" not in summary
    assert "You predicted" not in summary
    assert page.locator("#score-summary .calib").count() == 0
    assert page.locator("#score-summary .dot-plot").count() == 0
    assert page.locator("[data-note-anchor='calibration']").count() == 0
    assert all(t == "" for t in page.locator(".question-confidence").all_inner_texts())

    # The notes picker offers no "Confidence & calibration"
    page.click("#notes-dropdown > summary")
    page.click("#assessment-notes .assoc-picker button")
    options = page.locator("#assessment-notes .assoc-col[data-col='root'] [role='option']").all_inner_texts()
    assert any("Overall accuracy" in o for o in options)
    assert not any("calibration" in o.lower() for o in options)
    page.keyboard.press("Escape")
    assert axe_violations(page) == []

    # Calibration is on again for the next exam, and the hint says so
    page.click("#new-exam-btn")
    page.wait_for_selector("#home-section.active")
    assert page.is_checked("#calibration-toggle")
    assert page.inner_text("#calibration-hint").startswith("Rate how sure you are of each answer")


def test_practice_with_calibration_on_is_unchanged(page):
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel", state="visible")
    assert page.api.start_bodies[-1]["calibration"] is True


def test_history_shows_what_calibration_figures_cover(page):
    page.evaluate("showHistory()")
    page.wait_for_selector("#history-list .history-item")

    items = page.locator("#history-list .history-item").all_inner_texts()
    assert "Accuracy only" in items[0]
    assert "Accuracy only" not in items[1]

    stats = page.inner_text("#statistics-summary")
    assert stats.count("From 2 of 3 exams") == 2  # under confidence and Brier

    page.wait_for_selector("#performance-history", state="visible")
    page.click("#show-calibration-chart")
    assert page.inner_text("#calibration-coverage") == (
        "Based on 2 of 3 exams. Exams taken with calibration off have no point here."
    )
    page.click("#chart-data-table >> xpath=..")  # open the table
    rows = [t.strip() for t in page.locator("#chart-data-table tbody th").all_text_contents()]
    assert rows == ["Exam 1", "Exam 2 (calibration off)", "Exam 3"]
    assert axe_violations(page) == []
