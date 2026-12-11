"""
Onboarding UI tests: guided first practice (A), "How Calibr works" (B),
checklist and first-time tips (C).

Same setup as test_accessibility.py: the real frontend in headless Chromium,
every /api call answered by a fake (no database), axe-core for WCAG 2.2 AA.

Run:
    uv run --with pytest --with playwright --with axe-playwright-python pytest tests/test_onboarding_ui.py
Skipped automatically when those packages are missing.
"""

import json
import re

import pytest

from tests.test_accessibility import (  # noqa: F401  (browser is a fixture)
    ORIGIN, FakeApi, assert_no_horizontal_scroll, axe_violations, browser, focused_id, set_theme,
)


def onboarding_state(**overrides):
    state = {"tour": "new", "primer_seen": False, "checklist_hidden": False, "seen_tips": [], "done": []}
    state.update(overrides)
    return state


class OnboardingApi(FakeApi):
    """FakeApi plus /api/onboarding, an optional signed-out mode and guided-exam history."""

    def __init__(self, state=None, progress=None, signed_in=True, trends=None, history=None):
        super().__init__()
        self.state = state
        self.progress = progress or {"completed_exams": 0, "notes": 0}
        self.signed_in = signed_in
        self.trends = trends
        self.history = history
        self.patches = []
        self.start_body = None

    def handle(self, route):
        req = route.request
        path = req.url[len(ORIGIN):].split("?")[0] if req.url.startswith(ORIGIN) else ""

        def ok(body, status=200):
            route.fulfill(status=status, content_type="application/json", body=json.dumps(body))

        if path == "/api/auth/me" and not self.signed_in:
            return ok({"detail": "Not authenticated"}, 401)
        if path == "/api/onboarding":
            if self.state is None or not self.signed_in:
                return ok({"detail": "not found"}, 404)
            if req.method == "PATCH":
                change = json.loads(req.post_data)
                self.patches.append(change)
                for key in ("tour", "primer_seen", "checklist_hidden"):
                    if key in change:
                        self.state[key] = change[key]
                for key, field in (("add_seen_tips", "seen_tips"), ("add_done", "done")):
                    for value in change.get(key, []):
                        if value not in self.state[field]:
                            self.state[field].append(value)
            return ok({"state": self.state, "progress": self.progress})
        if path == "/api/exams/start":
            self.start_body = json.loads(req.post_data)
        if path == "/api/exams/trends" and self.trends is not None:
            return ok({"trends": self.trends})
        if path == "/api/exams/history" and self.history is not None:
            return ok({"exams": self.history})
        return super().handle(route)

    def patched(self, **match):
        return [p for p in self.patches if all(p.get(k) == v for k, v in match.items())]


def open_page(browser, api, width=1280, height=900):
    context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route(f"{ORIGIN}/**", api.handle)
    page.route("https://cdn.jsdelivr.net/**", api.handle)
    page.goto(f"{ORIGIN}/")
    return context, page, errors


@pytest.fixture
def make_page(browser):
    opened = []

    def _make(api, **viewport):
        context, page, errors = open_page(browser, api, **viewport)
        opened.append((context, errors))
        if api.signed_in:
            page.wait_for_selector("#home-section.active #topic-options input")
        else:
            page.wait_for_selector("#login-section.active")
        return page

    yield _make
    for context, errors in opened:
        assert errors == [], f"JavaScript errors: {errors}"
        context.close()


def coach_count(page):
    return page.text_content(".onb-coach .onb-coach-count")


def coach_body(page):
    return " ".join(page.locator(".onb-coach .onb-coach-body").all_inner_texts())


def coach_why(page):
    text = page.inner_text(".onb-coach .onb-why")
    assert text.startswith("Why: ")
    return text


def answer(page, option, confidence):
    page.check(f"#option-{option}")
    page.fill("#confidence-number", str(confidence))
    page.click("#confirm-confidence-btn")


# ---------------------------------------------------------------------------
# A. Guided first practice
# ---------------------------------------------------------------------------

def test_new_student_takes_the_whole_tour(make_page):
    api = OnboardingApi(state=onboarding_state())
    page = make_page(api)

    page.wait_for_selector("#welcome-card:not([hidden])")
    assert "Unit 3: Summarizing quantitative data" in page.inner_text("#welcome-text")
    assert "Calibr is a statistics practice app" in page.inner_text("#welcome-card")
    assert page.inner_text("#welcome-card .onb-why").startswith("Why it helps:")
    assert page.is_hidden("#onb-checklist")

    page.click("#welcome-start-btn")
    assert api.patched(tour="active")
    # The guided practice always includes calibration: its switch isn't offered
    assert page.is_hidden("#calibration-field")
    # Step 2: one topic and three questions preset; the coach mark takes focus
    # only here, because the button that was pressed is gone
    assert coach_count(page).startswith("Step 2 of 8")
    assert "Focusing on a few topics" in coach_why(page)
    # The reason is announced too, not only shown
    page.wait_for_function("document.getElementById('onboarding-status').textContent.includes('Why: Focusing')")
    assert focused_id(page) == "onb-coach-title"
    assert page.evaluate("[...document.querySelectorAll('#topic-options input')].map(b => b.checked)") == [True, False]
    assert page.input_value("#num-questions") == "3"
    assert page.evaluate("document.getElementById('topic-picker').classList.contains('onb-target')")

    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .onb-coach")
    # The guided practice always asks for calibration
    assert api.start_body == {"num_questions": 3, "units": ["3"], "guided": True, "calibration": True}
    assert coach_count(page).startswith("Step 3 of 8")
    assert "how well you think you know each topic" in coach_why(page)
    # The app's own focus move stands: the first prediction slider
    assert page.evaluate("document.activeElement.classList.contains('topic-prediction-slider')")

    page.click("#confirm-topic-predictions-btn")
    page.wait_for_selector("#question-content .onb-coach")
    assert coach_count(page).startswith("Step 4 of 8")
    assert "feedback on one question" in coach_why(page)
    assert focused_id(page) == "question-text"

    page.check("#option-1")
    assert coach_count(page).startswith("Step 5 of 8")
    assert "lucky guess" in coach_why(page)
    assert page.locator(".onb-coach").count() == 1
    assert page.evaluate("document.activeElement.id") == "option-1"  # not moved by the tour
    coach_text = page.inner_text(".onb-coach")
    assert "There’s no starting value" in coach_text
    assert not re.search(r"\d+%", coach_text), "the tour must never suggest a confidence value"
    page.fill("#confidence-number", "80")
    page.click("#confirm-confidence-btn")
    assert page.locator(".onb-coach").count() == 0
    assert focused_id(page) == "next-btn"

    # Later questions have no coach marks
    page.click("#next-btn")
    assert page.locator(".onb-coach").count() == 0
    answer(page, 2, 65)
    page.click("#next-btn")
    answer(page, 0, 30)
    page.click("#submit-btn")
    assert coach_count(page).startswith("Step 6 of 8")
    assert "Your first prediction was about the topics" in coach_why(page)

    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#score-summary .onb-coach")
    assert coach_count(page).startswith("Step 7 of 8")
    assert focused_id(page) == "results-heading"
    assert "how well your confidence matched your results" in coach_why(page)
    body = coach_body(page)
    # Confidence 80/65/30 on right/right/wrong: average 58.3% vs 66.7% correct
    assert "Bias −0.08 is the same 8-point gap" in body
    assert "your results were better than your confidence suggested" in body
    assert body.startswith("With 3 questions this is a rough first reading")  # before any advice

    page.click(".onb-coach button:has-text('Next')")
    assert coach_count(page).startswith("Step 8 of 8")
    assert "Confident miss" not in coach_body(page)  # the one wrong answer was rated low
    assert "Explanations can help" in coach_why(page)
    assert focused_id(page) == "onb-coach-title"
    page.click(".onb-coach button:has-text('Finish tour')")
    assert page.locator(".onb-coach").count() == 0
    assert api.state["tour"] == "done"
    # Hand-off: the checklist appears; tips the tour already covered won't show again
    assert page.is_visible("#onb-checklist")
    assert set(api.state["seen_tips"]) >= {"topic-predictions", "confidence", "score-prediction", "calibration", "notes"}
    assert page.evaluate("document.activeElement.classList.contains('results-topics-label')")


@pytest.mark.parametrize("answers, advice, verdict, confident_miss", [
    # (option, confidence) per question; the right options are 1, 2, 1
    ([(0, 90), (0, 80), (0, 70)], "more sure than your results support", "Overconfident", True),
    ([(0, 60), (0, 60), (0, 60)], "more sure than your results support", "Overconfident", False),
    ([(1, 80), (2, 70), (1, 60)], "better than your confidence suggested", "Slightly underconfident", False),
    ([(1, 100), (2, 100), (0, 0)], "your average confidence matched your score", "Well calibrated", False),
    ([(1, 70), (2, 60), (0, 70)], "highs and lows can cancel out", "Well calibrated", True),
])
def test_results_steps_match_the_results(make_page, answers, advice, verdict, confident_miss):
    page = make_page(OnboardingApi(state=onboarding_state()))
    page.click("#welcome-start-btn")
    page.click("#start-btn")
    page.click("#confirm-topic-predictions-btn")
    for i, (option, confidence) in enumerate(answers):
        if i:
            page.click("#next-btn")
        answer(page, option, confidence)
    page.click("#submit-btn")
    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#score-summary .onb-coach")

    # The advice agrees with the Bias verdict shown on the page
    assert advice in coach_body(page)
    assert page.locator("#score-summary .calib-item .verdict").last.inner_text() == verdict

    page.click(".onb-coach button:has-text('Next')")
    assert page.locator(".confident-miss").count() == (sum(c >= 70 for o, c in answers if o == 0))
    assert ("Confident miss" in coach_body(page)) is confident_miss
    assert ("confident miss" in coach_why(page)) is confident_miss
    assert axe_violations(page) == []


def test_tour_has_no_sideways_scroll_on_a_small_phone(make_page):
    page = make_page(OnboardingApi(state=onboarding_state()), width=320, height=640)
    page.click("#welcome-start-btn")
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .onb-coach")
    assert_no_horizontal_scroll(page, "step 3")
    page.click("#confirm-topic-predictions-btn")
    page.wait_for_selector("#question-content .onb-coach")
    assert_no_horizontal_scroll(page, "step 4")
    page.check("#option-1")
    assert_no_horizontal_scroll(page, "step 5")
    page.fill("#confidence-number", "80")
    page.click("#confirm-confidence-btn")
    for option in (2, 0):
        page.click("#next-btn")
        answer(page, option, 75)
    page.click("#submit-btn")
    assert_no_horizontal_scroll(page, "step 6")
    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#score-summary .onb-coach")
    assert_no_horizontal_scroll(page, "step 7")
    page.click(".onb-coach button:has-text('Next')")
    assert_no_horizontal_scroll(page, "step 8")


def test_coach_marks_keep_the_question_on_screen_on_a_phone(make_page):
    page = make_page(OnboardingApi(state=onboarding_state()), width=375, height=740)

    def assert_on_screen(selector):
        page.wait_for_timeout(150)  # let focus and scrolling settle
        box = page.locator(selector).bounding_box()
        assert box["y"] >= 0 and box["y"] + box["height"] <= 740, f"{selector} is off screen: {box}"

    page.click("#welcome-start-btn")
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .onb-coach")
    assert_on_screen("#topic-prediction-heading")
    page.click("#confirm-topic-predictions-btn")
    page.wait_for_selector("#question-content .onb-coach")
    assert_on_screen("#question-text")
    page.check("#option-1")
    assert_on_screen("#confidence-heading")
    page.fill("#confidence-number", "80")
    page.click("#confirm-confidence-btn")
    for option in (2, 0):
        page.click("#next-btn")
        answer(page, option, 75)
    page.click("#submit-btn")
    assert_on_screen("#prediction-heading")
    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#score-summary .onb-coach")
    assert_on_screen("#score-summary .calib h3")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_axe_welcome_and_coach_marks(make_page, theme):
    page = make_page(OnboardingApi(state=onboarding_state()))
    set_theme(page, theme)
    page.wait_for_selector("#welcome-card:not([hidden])")
    assert axe_violations(page) == [], "welcome card"
    page.click("#welcome-start-btn")
    assert axe_violations(page) == [], "step 2"
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .onb-coach")
    assert axe_violations(page) == [], "step 3"
    page.click("#confirm-topic-predictions-btn")
    page.check("#option-1")
    assert axe_violations(page) == [], "step 5"
    page.fill("#confidence-number", "70")
    page.click("#confirm-confidence-btn")
    for i, option in ((1, 1), (2, 0)):
        page.click("#next-btn")
        answer(page, option, 50)
    page.click("#submit-btn")
    assert axe_violations(page) == [], "step 6"
    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#score-summary .onb-coach")
    assert axe_violations(page) == [], "step 7"


def test_escape_skips_the_tour(make_page):
    api = OnboardingApi(state=onboarding_state())
    page = make_page(api)
    page.wait_for_selector("#welcome-card:not([hidden])")
    page.click("#welcome-start-btn")
    page.keyboard.press("Escape")  # focus is on the coach mark's title

    assert page.locator(".onb-coach").count() == 0
    assert api.state["tour"] == "skipped"
    assert focused_id(page) == "start-btn"
    # The exam that follows is an ordinary one
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .topic-prediction-slider")
    assert "guided" not in api.start_body
    assert page.locator(".onb-coach").count() == 0


def test_skip_from_welcome_card_shows_checklist_and_replay(make_page):
    api = OnboardingApi(state=onboarding_state())
    page = make_page(api)
    page.wait_for_selector("#welcome-card:not([hidden])")

    page.click("#welcome-skip-btn")

    assert page.is_hidden("#welcome-card")
    assert api.state["tour"] == "skipped"
    assert page.evaluate("document.activeElement.textContent")== "Practice"
    assert page.is_visible("#onb-checklist")
    assert page.inner_text("#onb-checklist-count") == "0 of 6 done"

    page.click("#replay-tour-link")
    assert page.is_visible("#welcome-card")
    assert focused_id(page) == "welcome-heading"
    assert api.state["tour"] == "new"


def test_returning_student_sees_no_welcome(make_page):
    page = make_page(OnboardingApi(state=onboarding_state(tour="skipped"),
                                   progress={"completed_exams": 3, "notes": 1}))
    page.wait_for_function("!document.getElementById('replay-tour-link').hidden")
    assert page.is_hidden("#welcome-card")
    assert page.is_hidden("#onb-checklist")  # every item already done


def test_onboarding_stays_off_when_server_unavailable(make_page):
    page = make_page(OnboardingApi(state=None))  # /api/onboarding -> 404
    page.wait_for_timeout(200)
    assert page.is_hidden("#welcome-card")
    assert page.is_hidden("#onb-checklist")
    assert page.is_hidden("#replay-tour-link")
    assert page.is_visible("#primer-link")


# ---------------------------------------------------------------------------
# C. Checklist and first-time tips
# ---------------------------------------------------------------------------

def test_tips_appear_once_beside_their_feature(make_page):
    api = OnboardingApi(state=onboarding_state(tour="skipped"))
    page = make_page(api)
    page.wait_for_selector("#onb-checklist:not([hidden])")

    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .onb-tip")
    assert page.inner_text("#topic-prediction-panel .onb-tip-title") == "Why predict?"
    assert "how well you think you know each topic" in page.inner_text("#topic-prediction-panel .onb-tip-body")
    page.click("#confirm-topic-predictions-btn")
    page.wait_for_function("document.activeElement.id === 'question-text'")
    assert page.locator(".onb-tip").count() == 0

    page.check("#option-1")
    # The tip follows the panel's own instructions in reading order
    assert page.evaluate("""document.getElementById('confidence-instructions')
        .nextElementSibling.dataset.tip""") == "confidence"
    assert page.evaluate("document.activeElement.id") == "option-1"
    assert "lucky guess" in page.inner_text(".onb-tip[data-tip='confidence']")
    page.click(".onb-tip[data-tip='confidence'] button")  # Got it
    assert page.locator(".onb-tip").count() == 0
    assert focused_id(page) == "confidence-number"
    page.fill("#confidence-number", "60")
    page.click("#confirm-confidence-btn")

    # Next question: already seen, so no tip
    page.click("#next-btn")
    page.check("#option-0")
    assert page.locator(".onb-tip[data-tip='confidence']").count() == 0
    assert "confidence" in api.state["seen_tips"]


def test_checklist_ticks_off_and_hides(make_page):
    api = OnboardingApi(state=onboarding_state(tour="skipped"))
    page = make_page(api)
    page.wait_for_selector("#onb-checklist:not([hidden])")
    assert page.text_content("#onb-checklist-items li.is-next").startswith("Next: Choose topics")

    page.click("#start-btn")
    page.click("#confirm-topic-predictions-btn")
    answer(page, 1, 80)
    assert page.inner_text("#onb-checklist-count") == "2 of 6 done"
    for option in (2, 0):
        page.click("#next-btn")
        answer(page, option, 50)
    page.click("#submit-btn")
    page.click("#confirm-prediction-btn")
    page.wait_for_selector("#results-section.active .question-card", state="attached")
    assert page.inner_text("#onb-checklist-count") == "4 of 6 done"
    assert set(api.state["done"]) == {"start", "confidence", "predict", "calibration"}
    # Calibration and notes tips on the results page
    assert page.locator(".onb-tip[data-tip='calibration']").count() == 1
    assert page.locator(".onb-tip[data-tip='notes']").count() == 1
    assert axe_violations(page) == []

    page.click("#onb-checklist-hide")
    assert page.is_hidden("#onb-checklist")
    assert api.state["checklist_hidden"] is True
    assert focused_id(page) == "primer-link"


def test_history_labels_guided_exam_and_explains_the_trend(make_page):
    api = OnboardingApi(
        state=onboarding_state(tour="done"), progress={"completed_exams": 1, "notes": 0},
        history=[{"id": 501, "completed_at": "2026-11-20T10:00:00Z", "score": 2, "total_questions": 3,
                  "percentage": 66.7, "predicted_score": 2, "is_guided": True}],
        trends=[{"exam_number": 1, "accuracy": 66.7, "average_confidence": 70, "predicted_percentage": 66.7,
                 "brier_score": 0.2, "bias_score": 0.03}],
    )
    page = make_page(api)
    page.wait_for_selector("#onb-checklist:not([hidden])")
    page.evaluate("showHistory()")
    page.wait_for_selector("#history-section .onb-tip")

    assert "Guided practice" in page.inner_text("#history-list .history-item")
    assert page.inner_text("#history-section .onb-tip-title") == "Your trend starts with exam 2"
    assert axe_violations(page) == []
    page.click("#history-section .onb-tip .btn")  # Start another practice
    assert page.is_visible("#home-section")
    assert page.locator(".onb-tip[data-tip='history-trend']").count() == 0


def test_checklist_on_a_phone_shows_next_step_until_expanded(make_page):
    page = make_page(OnboardingApi(state=onboarding_state(tour="skipped")), width=375, height=740)
    page.wait_for_selector("#onb-checklist:not([hidden])")
    visible = page.evaluate("[...document.querySelectorAll('#onb-checklist-items li')].filter(li => li.getClientRects().length).length")
    assert visible == 1
    page.click("#onb-checklist-toggle")
    assert page.get_attribute("#onb-checklist-toggle", "aria-expanded") == "true"
    visible = page.evaluate("[...document.querySelectorAll('#onb-checklist-items li')].filter(li => li.getClientRects().length).length")
    assert visible == 6


def test_reflow_at_320px_with_onboarding(make_page):
    page = make_page(OnboardingApi(state=onboarding_state()), width=320, height=640)
    page.wait_for_selector("#welcome-card:not([hidden])")
    assert_no_horizontal_scroll(page, "welcome card")
    page.click("#welcome-start-btn")
    assert_no_horizontal_scroll(page, "step 2 coach mark")
    page.click("#primer-link")
    for screen in range(1, 5):
        assert_no_horizontal_scroll(page, f"primer screen {screen}")
        if screen < 4:
            page.click("#primer-next-btn")


# ---------------------------------------------------------------------------
# B. How Calibr works
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("theme", ["light", "dark"])
def test_primer_screens_and_warmup(make_page, theme):
    api = OnboardingApi(state=onboarding_state())
    page = make_page(api)
    set_theme(page, theme)
    page.wait_for_selector("#welcome-card:not([hidden])")

    page.click("#welcome-primer-btn")
    assert page.is_visible("#primer-section")
    assert page.evaluate("document.activeElement.textContent").startswith("Knowing the answer")
    assert page.title() == "How Calibr works | Calibr"
    assert api.state["primer_seen"] is True
    assert page.is_hidden("#primer-back-btn")
    assert axe_violations(page) == [], "screen 1"

    page.click("#primer-next-btn")
    assert page.evaluate("document.activeElement.textContent") == "Try one. This doesn’t count."
    assert page.get_attribute("#warmup-slider", "aria-valuetext") == "Not set"
    assert page.input_value("#warmup-number") == ""

    page.click("#warmup-check-btn")  # nothing chosen
    assert "Choose an answer" in page.inner_text("#warmup-error")
    assert focused_id(page) == "warmup-a"
    assert page.get_attribute("#warmup-choices", "aria-describedby") == "warmup-error"
    assert axe_violations(page) == [], "screen 2 with error"

    page.check("#warmup-b")
    assert page.is_hidden("#warmup-error")
    page.click("#warmup-check-btn")  # no confidence
    assert "0 to 100" in page.inner_text("#warmup-error")
    assert focused_id(page) == "warmup-number"
    page.fill("#warmup-number", "7.5")
    page.click("#warmup-check-btn")
    assert "whole number" in page.inner_text("#warmup-error")

    page.fill("#warmup-number", "80")
    assert page.get_attribute("#warmup-slider", "aria-valuetext") == "80 percent"
    page.click("#warmup-check-btn")
    feedback = page.inner_text("#warmup-feedback")
    assert "Not quite. The answer is 1/4." in feedback
    assert "about 8 in 10" in feedback
    assert "leans overconfident" in feedback
    assert focused_id(page) == "warmup-feedback"
    assert axe_violations(page) == [], "screen 2 feedback"

    page.click("#warmup-feedback button")  # Try again
    assert page.is_hidden("#warmup-feedback")
    assert page.input_value("#warmup-number") == ""
    assert focused_id(page) == "warmup-a"

    page.click("#primer-next-btn")
    assert page.locator("#primer-dot-plot .dp-row").count() == 3
    assert axe_violations(page) == [], "screen 3"
    page.click("#primer-next-btn")
    assert page.is_hidden("#primer-next-btn")
    assert axe_violations(page) == [], "screen 4"

    page.click("#primer-practice-btn")
    assert page.is_visible("#home-section")
    assert focused_id(page) == "welcome-heading"  # the welcome card is still on offer


def test_primer_close_returns_to_where_you_were(make_page):
    page = make_page(OnboardingApi(state=onboarding_state(tour="done")))
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .topic-prediction-slider")
    page.click("#primer-link")
    page.click("#primer-close-btn")
    assert page.is_visible("#exam-section")


# ---------------------------------------------------------------------------
# Signed-out visitors: progress stays in this browser
# ---------------------------------------------------------------------------

def test_signed_out_visitor_progress_is_kept_in_the_browser(browser):
    api = OnboardingApi(state=onboarding_state(), signed_in=False)
    context, page, errors = open_page(browser, api)
    page.wait_for_selector("#login-section.active")
    page.click(".studio-practice-link")
    page.wait_for_selector("#welcome-card:not([hidden])")
    assert "aren’t saved because you aren’t signed in" in page.inner_text("#welcome-text")

    page.click("#welcome-skip-btn")
    saved = json.loads(page.evaluate("localStorage.getItem('calibr-onboarding')"))
    assert saved["tour"] == "skipped"
    assert api.patches == []  # nothing sent to the server
    # No History item for signed-out visitors
    assert page.inner_text("#onb-checklist-count") == "0 of 5 done"

    page.reload()
    page.wait_for_selector("#login-section.active")
    page.click(".studio-practice-link")
    page.wait_for_timeout(150)
    assert page.is_hidden("#welcome-card")
    assert errors == []
    context.close()
