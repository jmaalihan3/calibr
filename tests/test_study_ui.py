"""
Study onboarding UI: Stage 1 (introduction), Stage 2 (participant
information and consent), Stage 3 (background survey) and Stage 4 (pre-test
instructions and the pre-test). The real frontend in headless Chromium,
every /api call answered by a fake (same setup as test_onboarding_ui.py).

Run:
    uv run --with pytest --with playwright --with axe-playwright-python pytest tests/test_study_ui.py
Skipped automatically when those packages are missing.
"""

import json
from pathlib import Path

import pytest

from app import study

from tests.test_accessibility import (  # noqa: F401  (browser is a fixture)
    ORIGIN, QUESTIONS, FakeApi, assert_no_horizontal_scroll, axe_violations, browser, focused_id, set_theme,
)

SURVEY_FILE = Path(__file__).resolve().parent.parent / "study" / "statcal_educational_background.json"


def survey_definition():
    """The real survey file, shaped as GET /api/study/survey returns it."""
    data = json.loads(SURVEY_FILE.read_text(encoding="utf-8"))
    return {
        "id": "statcal_educational_background", "title": data["title"], "version": "abc123def456",
        "questions": [{**q, "required": q.get("required", True)} for q in data["questions"]],
    }


UNSET_INTRO = {"daily_time_commitment": None, "total_time_commitment": None,
               "minimum_participation": None, "recommendations": [],
               "unresolved": ["daily_time_commitment", "total_time_commitment", "minimum_participation"]}


CONSENT_RECORD_TIME = "2026-12-01T10:00:00Z"


class StudyApi(FakeApi):
    """FakeApi plus /api/study, /api/study/consent and /api/study/survey.

    The consent document is the real one from study/study_config.json.
    """

    def __init__(self, enabled=True, saved=None, fail_put=False, introduction=None,
                 consent="none", document=None, stale_once=False, signed_in=True, register_error=None,
                 pretest=None, pretest_settings=None, onboarding=False, pretest_fail=False):
        super().__init__()
        # onboarding=True answers /api/onboarding (guided tour on offer); otherwise it is off
        self.onboarding = onboarding
        self.pretest_fail = pretest_fail
        # Pre-test attempt: None (not begun), "in_progress" or "completed"
        self.pretest = pretest
        self.pretest_settings = pretest_settings or {
            "calculator": None, "scratch_paper": None, "time_limit": None, "breaks": None, "resumption": None,
            "unresolved": ["calculator", "scratch_paper", "time_limit", "breaks", "resumption"]}
        self.pretest_starts = 0
        self.signed_in = signed_in
        self.register_error = register_error
        self.registered = []
        self.logins = []
        self.enabled = enabled
        self.introduction = introduction or UNSET_INTRO
        self.saved = saved
        self.fail_put = fail_put
        self.puts = []
        self.document = document or study.get_consent_document()
        self.decision = {"agreed": "agree", "declined": "decline", "outdated": "agree"}.get(consent)
        self.outdated = consent == "outdated"
        self.stale_once = stale_once   # answer the first decision with 409 (version changed)
        self.decisions = []

    def consent_body(self):
        status = {"agree": "agreed", "decline": "declined", None: "none"}[self.decision]
        if self.outdated:
            status = "outdated"
        record = None if self.decision is None else {
            "consent_version": self.document["version"], "decision": self.decision,
            "optional": {}, "created_at": CONSENT_RECORD_TIME}
        return {"document": self.document, "status": status, "record": record}

    def handle(self, route):
        req = route.request
        path = req.url[len(ORIGIN):].split("?")[0] if req.url.startswith(ORIGIN) else ""

        def ok(body, status=200):
            route.fulfill(status=status, content_type="application/json", body=json.dumps(body))

        if path == "/api/study":
            return ok({"enabled": True, "introduction": self.introduction} if self.enabled else {"enabled": False})
        if path == "/api/auth/me" and not self.signed_in:
            return ok({"detail": "Not authenticated"}, 401)
        if path == "/api/auth/register":
            self.registered.append(json.loads(req.post_data))
            if self.register_error:
                return ok({"detail": self.register_error}, 400)
            return ok({"message": "Registration successful"}, 201)
        if path == "/api/auth/login":
            self.logins.append(json.loads(req.post_data))
            self.signed_in = True
            return ok({"user": {"id": 1, "email": "student@example.com"}, "csrf_token": "t"})
        if path == "/api/study/consent":
            if req.method == "POST" and not self.signed_in:
                return ok({"detail": "Not authenticated"}, 401)
            if req.method == "POST":
                body = json.loads(req.post_data)
                self.decisions.append(body)
                if self.stale_once:
                    self.stale_once = False
                    self.document = {**self.document, "version": "updated"}
                    return ok({"detail": "The participant information has changed."}, 409)
                self.decision = body["decision"]
                self.outdated = False
            return ok(self.consent_body())
        if path == "/api/onboarding" and self.onboarding and self.signed_in:
            return ok({"state": {"tour": "new", "primer_seen": False, "checklist_hidden": False,
                                 "seen_tips": [], "done": []},
                       "progress": {"completed_exams": 0, "notes": 0}})
        if path == "/api/study/pretest":
            if req.method == "POST" and self.pretest_fail:
                return ok({"detail": "Server unavailable"}, 503)
            if req.method == "POST":
                if self.pretest == "completed":
                    return ok({"detail": "You have already submitted the pre-test"}, 409)
                self.pretest_starts += 1
                resumed = self.pretest == "in_progress"
                self.pretest = "in_progress"
                return ok({"exam_id": 900, "assessment": "pretest", "resumed": resumed, "questions": QUESTIONS})
            attempt = None if self.pretest is None else {
                "exam_id": 900, "started_at": "2026-12-01T10:00:00Z",
                "completed_at": "2026-12-01T10:30:00Z" if self.pretest == "completed" else None}
            return ok({"total_questions": len(QUESTIONS), "settings": self.pretest_settings, "attempt": attempt})
        if path == "/api/exams/900/submit":
            self.pretest = "completed"
        if path == "/api/study/survey" and not self.signed_in:
            return ok({"detail": "Not authenticated"}, 401)
        if path == "/api/study/survey":
            if req.method == "PUT":
                body = json.loads(req.post_data)
                self.puts.append(body)
                if self.fail_put:
                    return ok({"detail": "Server unavailable"}, 503)
                self.saved = {"survey_version": "abc123def456", "responses": body["responses"],
                              "submitted_at": "2026-12-01T10:00:00Z", "updated_at": "2026-12-01T10:00:00Z"}
            return ok({"survey": survey_definition(), "response": self.saved})
        return super().handle(route)


@pytest.fixture
def make_page(browser):
    opened = []

    def _make(api, width=1280, height=900, context=None):
        context = context or browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route(f"{ORIGIN}/**", api.handle)
        page.route("https://cdn.jsdelivr.net/**", api.handle)
        page.goto(f"{ORIGIN}/")
        opened.append((context, errors))
        return page

    yield _make
    for context, errors in opened:
        assert errors == [], f"JavaScript errors: {errors}"
        context.close()


def to_consent(page):
    """Pass the introduction to reach the participant information."""
    page.wait_for_selector("#study-intro-section.active")
    page.click("#study-intro-continue")
    page.wait_for_selector("#study-consent-section.active #study-consent-form:not([hidden])")


def to_survey(page):
    """Pass the introduction and agree, to reach the survey."""
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#study-survey-section.active .study-question")


def answer_all(page, indexes=(3, 2, 1, 5)):
    for q, i in zip(survey_definition()["questions"], indexes):
        page.check(f"#survey-{q['id']}-{i}")


def test_survey_is_rendered_from_the_survey_file(make_page):
    page = make_page(StudyApi())
    to_survey(page)
    survey = survey_definition()

    legends = page.locator(".study-question legend").all_inner_texts()
    assert len(legends) == len(survey["questions"])
    for legend, q in zip(legends, survey["questions"]):
        assert q["question"] in legend
        assert "(required)" in legend
    labels = page.locator("#survey-math_education .study-option").all_inner_texts()
    assert [label.strip() for label in labels] == [o["label"] for o in survey["questions"][0]["options"]]

    # Nothing preselected, the intro text as specified, and practice is out of reach
    assert page.locator("#study-survey-form input:checked").count() == 0
    assert "There are no correct or incorrect responses" in page.inner_text("#study-survey-section")
    assert page.is_hidden(".studio-nav")
    assert page.title() == "Background survey | Calibr"


def test_missing_answers_are_explained_and_nothing_is_sent(make_page):
    api = StudyApi()
    page = make_page(api)
    to_survey(page)
    page.check("#survey-math_education-0")
    page.click("#study-survey-submit")

    assert api.puts == []
    assert focused_id(page) == "study-survey-summary"
    summary = page.inner_text("#study-survey-summary")
    assert "Question 2" in summary and "Question 3" in summary and "Question 4" in summary
    assert "Question 1" not in summary
    assert page.get_attribute("#survey-statistics_education", "aria-describedby") == "survey-statistics_education-error"
    assert page.is_visible("#survey-statistics_education-error")

    # A summary link leads to the question; answering it clears its message
    page.click("#study-survey-summary a >> nth=0")
    assert focused_id(page) == "survey-statistics_education-0"
    page.check("#survey-statistics_education-1")
    assert page.is_hidden("#survey-statistics_education-error")
    assert page.get_attribute("#survey-statistics_education", "aria-describedby") is None


def test_submit_sends_option_values_then_allows_changes(make_page):
    api = StudyApi()
    page = make_page(api)
    to_survey(page)
    answer_all(page)
    page.click("#study-survey-submit")
    page.wait_for_selector("#study-survey-done:not([hidden])")

    assert api.puts == [{"responses": {
        "math_education": 4, "statistics_education": 3, "statistics_recency": 2,
        "informal_statistics_education": 6}}]
    assert focused_id(page) == "study-survey-done"
    assert page.is_hidden("#study-survey-form")
    # No score, judgment or recommendation is shown
    assert page.inner_text("#study-survey-done").strip().startswith("Your responses have been saved.")

    # Going back shows the saved answers, and resubmitting sends the change
    page.click("#study-survey-edit")
    assert page.is_checked("#survey-math_education-3")
    page.check("#survey-math_education-1")
    page.click("#study-survey-submit")
    page.wait_for_selector("#study-survey-done:not([hidden])")
    assert api.puts[-1]["responses"]["math_education"] == 2


def test_continue_leads_to_the_pretest_instructions(make_page):
    page = make_page(StudyApi())
    to_survey(page)
    answer_all(page)
    page.click("#study-survey-submit")
    page.click("#study-survey-continue")
    page.wait_for_selector("#study-pretest-section.active")
    assert focused_id(page) == "study-pretest-heading"
    assert page.is_hidden(".studio-nav")


def test_answers_survive_a_reload(make_page, browser):
    api = StudyApi()
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = make_page(api, context=context)
    to_survey(page)
    page.check("#survey-math_education-2")
    page.check("#survey-statistics_recency-4")

    page.reload()
    page.wait_for_selector("#study-survey-section.active .study-question")
    assert page.is_checked("#survey-math_education-2")
    assert page.is_checked("#survey-statistics_recency-4")
    assert page.locator("#study-survey-form input:checked").count() == 2


def test_failed_save_keeps_answers_and_says_so(make_page):
    api = StudyApi(fail_put=True)
    page = make_page(api)
    to_survey(page)
    answer_all(page)
    page.click("#study-survey-submit")
    page.wait_for_selector("#study-survey-load-error:not([hidden])")

    assert "couldn’t be saved" in page.inner_text("#study-survey-load-error")
    assert page.is_hidden("#study-survey-done")
    assert page.locator("#study-survey-form input:checked").count() == 4
    assert page.is_enabled("#study-survey-submit")


def test_participant_who_submitted_goes_straight_to_practice(make_page):
    saved = {"survey_version": "abc123def456", "responses": {"math_education": 1},
             "submitted_at": "x", "updated_at": "x"}
    page = make_page(StudyApi(saved=saved, consent="agreed", pretest="completed"))
    page.wait_for_selector("#home-section.active #topic-options input")
    page.wait_for_timeout(200)
    assert page.is_hidden("#study-survey-section")
    assert page.is_visible(".studio-nav")


def test_no_survey_while_study_is_off(make_page):
    page = make_page(StudyApi(enabled=False))
    page.wait_for_selector("#home-section.active #topic-options input")
    page.wait_for_timeout(200)
    assert page.is_hidden("#study-survey-section")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_survey_is_accessible(make_page, theme):
    page = make_page(StudyApi())
    to_survey(page)
    set_theme(page, theme)
    assert axe_violations(page) == []
    page.click("#study-survey-submit")  # with error messages showing
    assert axe_violations(page) == []


def test_survey_fits_a_phone(make_page):
    page = make_page(StudyApi(), width=320, height=640)
    to_survey(page)
    assert_no_horizontal_scroll(page, "background survey")


def test_survey_works_with_keyboard_only(make_page):
    api = StudyApi()
    page = make_page(api)
    to_survey(page)
    page.focus("#survey-math_education-0")
    kb = page.keyboard
    for _ in survey_definition()["questions"]:
        kb.press("Space")   # select the focused option
        kb.press("Tab")     # on to the next question (radio groups are one tab stop)
    assert focused_id(page) == "study-survey-submit"
    kb.press("Enter")
    page.wait_for_selector("#study-survey-done:not([hidden])")
    assert len(api.puts) == 1


# ---------------------------------------------------------------------------
# Stage 1: study introduction
# ---------------------------------------------------------------------------

CONFIGURED_INTRO = {
    "daily_time_commitment": "About 20 minutes", "total_time_commitment": "About 2 hours",
    "minimum_participation": ["Complete the pre-test and the post-test."],
    "recommendations": ["Practise on at least three of the five practice days."],
    "unresolved": [],
}


def test_new_participant_starts_at_the_introduction(make_page):
    page = make_page(StudyApi())
    page.wait_for_selector("#study-intro-section.active")

    assert page.inner_text("#study-intro-heading") == "Welcome to Calibr: The Calibration Lab"
    headings = page.locator("#study-intro-section h3").all_inner_texts()
    assert [" ".join(h.split()) for h in headings] == [
        "Purpose of the study", "What you will do", "Study schedule",
        "Required Minimum participation", "Recommended Suggestions", "Participation expectations"]
    assert page.locator("#study-intro-section .study-list li").count() == 7
    phases = page.locator(".study-timeline .study-phase").all_inner_texts()
    assert [" ".join(p.split()) for p in phases] == [
        "Day 1 Initial survey and pre-test.",
        "Days 2–6 Practice assessments and independent learning.",
        "Day 7 Post-test and exit survey."]
    assert page.is_hidden(".studio-nav")
    assert page.title() == "Study introduction | Calibr"


def test_values_the_researcher_has_not_set_are_marked_not_invented(make_page):
    page = make_page(StudyApi())
    page.wait_for_selector("#study-intro-section.active")
    assert page.inner_text("#study-intro-daily") == "To be confirmed by the researcher"
    assert page.inner_text("#study-intro-total") == "To be confirmed by the researcher"
    assert page.inner_text("#study-intro-requirements") == "To be confirmed by the researcher"
    assert page.is_hidden("#study-intro-recommendations")  # none given, none shown


def test_configured_values_are_shown_with_requirements_apart_from_recommendations(make_page):
    page = make_page(StudyApi(introduction=CONFIGURED_INTRO))
    page.wait_for_selector("#study-intro-section.active")
    assert page.inner_text("#study-intro-daily") == "About 20 minutes"
    assert page.inner_text("#study-intro-total") == "About 2 hours"
    assert page.inner_text("#study-intro-requirements") == "Complete the pre-test and the post-test."
    assert page.locator("#study-intro-section .study-unresolved").count() == 0

    recommendations = page.inner_text("#study-intro-recommendations")
    assert "Practise on at least three" in recommendations
    assert "suggestions, not requirements" in recommendations
    assert "Practise" not in page.inner_text("#study-intro-requirements")


def test_researcher_text_is_escaped(make_page):
    intro = {**CONFIGURED_INTRO, "daily_time_commitment": "<img src=x onerror=alert(1)>"}
    page = make_page(StudyApi(introduction=intro))
    page.wait_for_selector("#study-intro-section.active")
    assert page.inner_text("#study-intro-daily") == "<img src=x onerror=alert(1)>"
    assert page.locator("#study-intro-daily img").count() == 0


def test_introduction_stays_neutral():
    """No promises of improvement and no calibration concepts before the pre-test."""
    html = (Path(__file__).resolve().parent.parent / "frontend" / "index.html").read_text(encoding="utf-8")
    start = html.index('id="study-intro-section"')
    intro = html[start:html.index("</section>\n\n        <!-- Study: background survey", start)].lower()
    for term in ("brier", "bias", "overconfiden", "underconfiden", "improve", "strateg"):
        assert term not in intro, term


def test_continue_leads_to_the_participant_information(make_page):
    page = make_page(StudyApi())
    to_consent(page)
    assert focused_id(page) == "study-consent-heading"


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize("intro", [UNSET_INTRO, CONFIGURED_INTRO], ids=["unset", "configured"])
def test_introduction_is_accessible(make_page, theme, intro):
    page = make_page(StudyApi(introduction=intro))
    page.wait_for_selector("#study-intro-section.active")
    set_theme(page, theme)
    assert axe_violations(page) == []


def test_introduction_fits_a_phone(make_page):
    page = make_page(StudyApi(introduction=CONFIGURED_INTRO), width=320, height=640)
    page.wait_for_selector("#study-intro-section.active")
    assert_no_horizontal_scroll(page, "study introduction")


# ---------------------------------------------------------------------------
# Stage 2: participant information and consent
# ---------------------------------------------------------------------------

def test_information_is_shown_before_consent_is_asked(make_page):
    page = make_page(StudyApi())
    to_consent(page)
    doc = study.get_consent_document()

    headings = [h.strip() for h in page.locator("#study-consent-doc h3").all_inner_texts()]
    assert headings == [s["heading"] for s in doc["sections"]]
    # The decision comes after all of the information
    order = page.evaluate("""() => {
        const doc = document.getElementById('study-consent-doc');
        const form = document.getElementById('study-consent-form');
        return Boolean(doc.compareDocumentPosition(form) & Node.DOCUMENT_POSITION_FOLLOWING);
    }""")
    assert order
    assert page.is_checked("#study-consent-agree") is False
    assert page.title() == "Participant information and consent | Calibr"
    assert page.is_hidden(".studio-nav")


def test_draft_and_missing_researcher_details_are_visible(make_page):
    page = make_page(StudyApi())
    to_consent(page)
    assert page.is_visible("#study-consent-draft")
    unresolved = page.locator("#study-consent-doc .study-unresolved")
    assert unresolved.count() == len(study.get_consent_document()["unresolved"])
    assert "Researcher contact" in page.inner_text("#study-consent-doc")


def test_approved_document_has_no_draft_notice(make_page):
    doc = {**study.get_consent_document(), "approved": True}
    page = make_page(StudyApi(document=doc))
    to_consent(page)
    assert page.is_hidden("#study-consent-draft")


def test_continue_without_ticking_explains_and_sends_nothing(make_page):
    api = StudyApi()
    page = make_page(api)
    to_consent(page)
    page.click("#study-consent-submit")

    assert api.decisions == []
    assert focused_id(page) == "study-consent-agree"
    assert page.get_attribute("#study-consent-agree", "aria-invalid") == "true"
    assert "tick the box" in page.inner_text("#study-consent-agree-error")
    page.check("#study-consent-agree")
    assert page.is_hidden("#study-consent-agree-error")


def test_agreeing_records_the_version_and_opens_the_survey(make_page):
    api = StudyApi()
    page = make_page(api)
    to_survey(page)
    assert api.decisions == [{"decision": "agree", "version": api.document["version"], "optional": {}}]
    assert focused_id(page) == "study-survey-heading"


def test_declining_is_recorded_and_reversible(make_page):
    api = StudyApi()
    page = make_page(api)
    to_consent(page)
    page.click("#study-consent-decline")
    page.wait_for_selector("#study-consent-declined:not([hidden])")

    assert api.decisions[-1]["decision"] == "decline"
    assert focused_id(page) == "study-consent-declined"
    assert page.is_hidden("#study-consent-form")
    assert page.is_hidden(".studio-nav")  # no practice for someone not taking part

    page.click("#study-consent-reconsider")
    assert page.is_visible("#study-consent-form")
    assert page.is_checked("#study-consent-agree") is False
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#study-survey-section.active .study-question")


def test_buttons_do_not_steer_the_decision(make_page):
    """Declining is a plain, visible button beside Continue, and neither is preselected."""
    page = make_page(StudyApi())
    to_consent(page)
    assert page.is_visible("#study-consent-decline")
    assert page.inner_text("#study-consent-decline") == "I do not want to take part"
    assert page.inner_text("#study-consent-submit") == "Continue"


@pytest.mark.parametrize("consent, section", [
    ("declined", "#study-consent-section.active #study-consent-declined:not([hidden])"),
    ("agreed", "#study-survey-section.active .study-question"),
    ("outdated", "#study-intro-section.active"),
])
def test_returning_participant_resumes_where_they_left_off(make_page, consent, section):
    page = make_page(StudyApi(consent=consent))
    page.wait_for_selector(section)


def test_optional_consents_are_separate_and_unticked(make_page):
    doc = {**study.get_consent_document(),
           "optional_consents": [{"id": "notes", "label": "Include my notes in the research data."}]}
    api = StudyApi(document=doc)
    page = make_page(api)
    to_consent(page)
    assert page.is_visible("#study-consent-optional")
    assert page.is_checked("#consent-optional-notes") is False

    # Ticking only the optional box is not consent
    page.check("#consent-optional-notes")
    page.click("#study-consent-submit")
    assert api.decisions == []

    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#study-survey-section.active .study-question")
    assert api.decisions[-1]["optional"] == {"notes": True}


def test_no_optional_section_without_optional_consents(make_page):
    page = make_page(StudyApi())
    to_consent(page)
    assert page.is_hidden("#study-consent-optional")


def test_changed_information_must_be_read_again(make_page):
    api = StudyApi(stale_once=True)
    page = make_page(api)
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#study-consent-error:not([hidden])")

    assert "has been updated" in page.inner_text("#study-consent-error")
    assert page.is_checked("#study-consent-agree") is False
    assert page.is_visible("#study-consent-section")
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#study-survey-section.active .study-question")
    assert api.decisions[-1]["version"] == "updated"


def test_information_can_be_reopened_after_onboarding(make_page):
    saved = {"survey_version": "abc123def456", "responses": {"math_education": 1},
             "submitted_at": "x", "updated_at": "x"}
    page = make_page(StudyApi(saved=saved, consent="agreed", pretest="completed"))
    page.wait_for_selector("#home-section.active #topic-options input")
    page.wait_for_selector("#study-info-link:not([hidden])")

    page.click("#study-info-link")
    page.wait_for_selector("#study-consent-section.active")
    assert page.is_visible("#study-consent-review")
    assert page.is_hidden("#study-consent-form")
    assert "You agreed to take part on" in page.inner_text("#study-consent-review-status")
    page.click("#study-consent-back")
    page.wait_for_selector("#home-section.active")


def test_no_study_information_link_while_study_is_off(make_page):
    page = make_page(StudyApi(enabled=False))
    page.wait_for_selector("#home-section.active #topic-options input")
    page.wait_for_timeout(200)
    assert page.is_hidden("#study-info-link")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_consent_is_accessible(make_page, theme):
    page = make_page(StudyApi())
    to_consent(page)
    set_theme(page, theme)
    assert axe_violations(page) == []
    page.click("#study-consent-submit")  # with the error showing
    assert axe_violations(page) == []
    page.click("#study-consent-decline")
    page.wait_for_selector("#study-consent-declined:not([hidden])")
    assert axe_violations(page) == []


def test_consent_fits_a_phone(make_page):
    page = make_page(StudyApi(), width=320, height=640)
    to_consent(page)
    assert_no_horizontal_scroll(page, "participant information")


# ---------------------------------------------------------------------------
# Registration: introduction → consent → registration → survey
# ---------------------------------------------------------------------------

def register(page, email="new@example.com", password="NewPass123!"):
    page.fill("#register-email", email)
    page.fill("#register-password", password)
    page.fill("#register-password-confirm", password)
    page.click("#register-form button[type=submit]")


def pending_decision(page):
    return page.evaluate("JSON.parse(localStorage.getItem('calibr-study-consent-pending'))")


def test_signed_out_visitor_starts_at_the_introduction(make_page):
    page = make_page(StudyApi(signed_in=False))
    page.wait_for_selector("#study-intro-section.active")
    assert page.is_hidden(".studio-nav")
    assert page.is_visible("#study-intro-signin")
    assert page.is_hidden("#study-info-link")


def test_agreeing_while_signed_out_leads_to_registration(make_page):
    api = StudyApi(signed_in=False)
    page = make_page(api)
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#register-section.active")

    assert api.decisions == []  # no account yet: nothing sent
    assert pending_decision(page) == {"version": api.document["version"], "decision": "agree", "optional": {}}
    context = page.inner_text("#study-register-context")
    assert "saves your progress and results" in context
    assert "calibration" not in context.lower()  # nothing about calibration before the pre-test
    assert page.evaluate("document.activeElement.textContent") == "Register"


def test_registering_signs_in_records_consent_and_opens_the_survey(make_page):
    api = StudyApi(signed_in=False)
    page = make_page(api)
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#register-section.active")
    register(page)
    page.wait_for_selector("#study-survey-section.active .study-question")

    assert api.registered == [{"email": "new@example.com", "password": "NewPass123!"}]  # nothing extra asked
    assert api.logins == [{"email": "new@example.com", "password": "NewPass123!"}]
    assert api.decisions == [{"decision": "agree", "version": api.document["version"], "optional": {}}]
    assert pending_decision(page) is None


def test_existing_participant_can_sign_in_instead(make_page):
    api = StudyApi(signed_in=False)
    page = make_page(api)
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#register-section.active")
    page.click("#show-login")
    page.wait_for_selector("#login-section.active")
    assert page.is_visible("#study-login-context")

    page.fill("#login-email", "student@example.com")
    page.fill("#login-password", "Secret123!")
    page.click("#login-form button[type=submit]")
    page.wait_for_selector("#study-survey-section.active .study-question")
    assert api.decisions[-1]["decision"] == "agree"


def test_returning_participant_signs_in_from_the_introduction(make_page):
    saved = {"survey_version": "abc123def456", "responses": {"math_education": 1},
             "submitted_at": "x", "updated_at": "x"}
    api = StudyApi(signed_in=False, consent="agreed", saved=saved, pretest="completed")
    page = make_page(api)
    page.wait_for_selector("#study-intro-section.active")
    page.click("#study-intro-signin-link")
    page.wait_for_selector("#login-section.active")
    page.fill("#login-email", "student@example.com")
    page.fill("#login-password", "Secret123!")
    page.click("#login-form button[type=submit]")
    # Onboarding finished earlier: straight to Practice, nothing re-recorded
    page.wait_for_selector("#home-section.active")
    assert page.is_visible(".studio-nav")
    assert api.decisions == []


def test_returning_participant_resumes_at_the_survey_after_signing_in(make_page):
    api = StudyApi(signed_in=False, consent="agreed")
    page = make_page(api)
    page.wait_for_selector("#study-intro-section.active")
    page.click("#study-intro-signin-link")
    page.fill("#login-email", "student@example.com")
    page.fill("#login-password", "Secret123!")
    page.click("#login-form button[type=submit]")
    page.wait_for_selector("#study-survey-section.active .study-question")


def test_registration_is_not_offered_before_consent(make_page):
    page = make_page(StudyApi(signed_in=False))
    page.wait_for_selector("#study-intro-section.active")
    page.click("#study-intro-signin-link")
    page.wait_for_selector("#login-section.active")
    assert page.is_hidden("#login-register-switch")
    assert page.is_visible("#study-login-start")

    # Reaching the Register page some other way leads back to the introduction
    page.evaluate("showSection('register-section')")
    page.wait_for_selector("#study-intro-section.active")

    page.click("#study-intro-signin-link")
    page.click("#study-login-start-link")
    page.wait_for_selector("#study-intro-section.active")
    assert focused_id(page) == "study-intro-heading"


def test_signed_out_decision_survives_a_reload(make_page, browser):
    api = StudyApi(signed_in=False)
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = make_page(api, context=context)
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#register-section.active")
    page.reload()
    page.wait_for_selector("#register-section.active")
    assert page.is_visible("#study-register-context")


def test_declining_while_signed_out(make_page, browser):
    api = StudyApi(signed_in=False)
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = make_page(api, context=context)
    to_consent(page)
    page.click("#study-consent-decline")
    page.wait_for_selector("#study-consent-declined:not([hidden])")
    assert api.decisions == [] and api.registered == []

    page.reload()
    page.wait_for_selector("#study-consent-section.active #study-consent-declined:not([hidden])")
    page.click("#study-consent-reconsider")
    assert pending_decision(page) is None
    assert page.is_visible("#study-consent-form")


def test_decision_on_old_information_is_not_carried_over(make_page, browser):
    api = StudyApi(signed_in=False)
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = make_page(api, context=context)
    page.wait_for_selector("#study-intro-section.active")
    page.evaluate("""localStorage.setItem('calibr-study-consent-pending',
        JSON.stringify({version: 'old', decision: 'agree', optional: {}}))""")
    page.click("#study-intro-signin-link")
    page.fill("#login-email", "student@example.com")
    page.fill("#login-password", "Secret123!")
    page.click("#login-form button[type=submit]")
    page.wait_for_selector("#study-intro-section.active")
    assert api.decisions == []
    assert pending_decision(page) is None


def test_registration_error_keeps_the_participant_on_the_page(make_page):
    api = StudyApi(signed_in=False, register_error="Email already registered")
    page = make_page(api)
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#register-section.active")
    register(page)
    page.wait_for_selector("#register-error:visible")
    assert "Email already registered" in page.inner_text("#register-error")
    assert api.logins == []
    assert page.is_visible("#register-section")


def test_login_page_is_unchanged_while_study_is_off(make_page):
    page = make_page(StudyApi(enabled=False, signed_in=False))
    page.wait_for_selector("#login-section.active")
    page.wait_for_timeout(200)
    assert page.is_visible("#login-register-switch")
    assert page.is_hidden("#study-login-start")
    assert page.is_hidden("#study-login-context")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_registration_step_is_accessible(make_page, theme):
    page = make_page(StudyApi(signed_in=False))
    to_consent(page)
    page.check("#study-consent-agree")
    page.click("#study-consent-submit")
    page.wait_for_selector("#register-section.active")
    set_theme(page, theme)
    assert axe_violations(page) == []


# ---------------------------------------------------------------------------
# Stage 4: pre-test instructions and the pre-test
# ---------------------------------------------------------------------------

SAVED_SURVEY = {"survey_version": "abc123def456", "responses": {"math_education": 1},
                "submitted_at": "x", "updated_at": "x"}


def at_instructions(make_page, **api_options):
    api = StudyApi(consent="agreed", saved=SAVED_SURVEY, **api_options)
    page = make_page(api)
    page.wait_for_selector("#study-pretest-section.active")
    return page, api


def answer_question(page, option, confidence, last=False):
    page.check(f"#option-{option}")
    page.fill("#confidence-number", str(confidence))
    page.click("#confirm-confidence-btn")
    page.click("#submit-btn" if last else "#next-btn")


def test_instructions_follow_the_survey_for_returning_participants(make_page):
    page, _ = at_instructions(make_page)
    assert page.title() == "Pre-test instructions | Calibr"
    assert page.is_hidden(".studio-nav")
    assert page.inner_text("#study-pretest-begin") == "Begin Pre-Test"


def test_instructions_content(make_page):
    page, _ = at_instructions(make_page)
    headings = [" ".join(h.split()) for h in page.locator("#study-pretest-section h3").all_inner_texts()]
    assert headings == ["Assessment format", "Assessment guidelines", "Reporting your confidence",
                        "Optional Try the confidence scale"]
    text = page.inner_text("#study-pretest-section")
    # The question count comes from the server (the fake pre-test has 3)
    assert "The assessment consists of 3 multiple-choice questions." in text
    assert "Do not consult textbooks, websites, AI assistants or other people while answering questions." in text
    assert "There is no preferred confidence rating." in text
    scale = page.locator(".study-scale > div").all_inner_texts()
    assert [" ".join(x.split()) for x in scale] == [
        "0% You believe your selected answer has no chance of being correct.",
        "50% You believe your selected answer is equally likely to be correct or incorrect.",
        "100% You are certain that your selected answer is correct."]


def test_unset_researcher_settings_are_marked_not_assumed(make_page):
    page, _ = at_instructions(make_page)
    for name in ("calculator", "scratch_paper", "time_limit", "breaks", "resumption"):
        assert page.inner_text(f'[data-assessment-setting="{name}"]') == "To be confirmed by the researcher"


def test_researcher_settings_are_shown(make_page):
    settings = {"calculator": "A basic calculator is allowed.", "scratch_paper": "Allowed.",
                "time_limit": "No time limit.", "breaks": "Short breaks are fine.",
                "resumption": "You can continue later.", "unresolved": []}
    page, _ = at_instructions(make_page, pretest_settings=settings)
    assert page.inner_text('[data-assessment-setting="calculator"]') == "A basic calculator is allowed."
    assert page.inner_text('[data-assessment-setting="time_limit"]') == "No time limit."
    assert page.locator("#study-pretest-section .study-unresolved").count() == 0


def test_instructions_stay_neutral():
    """No calibration concepts, strategies or recommendations before the pre-test."""
    html = (Path(__file__).resolve().parent.parent / "frontend" / "index.html").read_text(encoding="utf-8")
    start = html.index('<section id="study-pretest-section"')
    section = html[start:html.index("<!-- Home Section", start)]
    visible = " ".join(part.split("-->")[-1] for part in section.split("<!--")).lower()
    for term in ("brier", "bias", "overconfiden", "underconfiden", "calibration", "strateg",
                 "misconception", "reflection", "recommend"):
        assert term not in visible, term


def test_confidence_demonstration(make_page):
    page, api = at_instructions(make_page)
    assert page.get_attribute("#study-demo-slider", "aria-valuetext") == "Not set"
    assert page.input_value("#study-demo-number") == ""
    assert page.inner_text("#study-demo-reading") == "Choose a rating to see what it means."

    page.fill("#study-demo-number", "70")
    assert page.inner_text("#study-demo-reading") == "You estimate a 70% probability that your selected answer is correct."
    assert page.get_attribute("#study-demo-slider", "aria-valuetext") == "70 percent"
    assert page.input_value("#study-demo-slider") == "70"
    assert page.get_attribute("#study-demo-reading", "aria-live") == "polite"

    # Keyboard: the slider moves with the arrow keys and the number follows
    page.focus("#study-demo-slider")
    page.keyboard.press("ArrowRight")
    assert page.input_value("#study-demo-number") == "71"
    assert page.inner_text("#study-demo-reading") == "You estimate a 71% probability that your selected answer is correct."

    # Nothing is scored, sent or required: Begin works whatever was chosen
    assert api.submitted is None
    page.fill("#study-demo-number", "")
    page.click("#study-pretest-begin")
    page.wait_for_selector("#exam-section.active")


def test_demonstration_uses_the_exam_confidence_component():
    """Same component and same styles as the exam's confidence input."""
    root = Path(__file__).resolve().parent.parent / "frontend"
    study_js = (root / "study.js").read_text(encoding="utf-8")
    assert "createConfidenceInput({" in study_js
    css = (root / "styles.css").read_text(encoding="utf-8")
    for line in css.splitlines():
        if line.lstrip().startswith("#confidence-slider") or line.lstrip().startswith("#confidence-number"):
            assert "#study-demo-" in line, line


def test_pretest_runs_without_predictions_and_shows_only_a_confirmation(make_page):
    page, api = at_instructions(make_page, onboarding=True)
    page.click("#study-pretest-begin")
    page.wait_for_selector("#exam-section.active")
    assert page.is_hidden("#topic-prediction-panel")
    assert focused_id(page) == "question-text"
    assert page.is_hidden(".studio-nav")

    answer_question(page, 1, 80)
    # The guided tour's tips stay silent during the pre-test
    assert page.locator(".onb-tip, .onb-coach").count() == 0
    answer_question(page, 2, 65)
    answer_question(page, 0, 30, last=True)
    page.wait_for_selector("#study-pretest-done-section.active")

    assert page.is_hidden("#prediction-panel")
    assert api.submitted == {"answers": {"11": 1, "12": 2, "13": 0},
                             "confidence": {"11": 80, "12": 65, "13": 30}, "predicted_score": None}
    # Confirmation only: no score, answers or feedback anywhere on the page
    assert focused_id(page) == "study-pretest-done-heading"
    assert page.title() == "Pre-test submitted | Calibr"
    assert page.is_hidden("#results-section")
    assert page.inner_text("#score-summary").strip() == ""
    assert "Your answers and confidence ratings have been submitted." in page.inner_text("#study-pretest-done-section")

    # The rest of Calibr opens up, and the guided tour is offered afterwards
    assert page.is_visible(".studio-nav")
    page.click("#study-pretest-done-continue")
    page.wait_for_selector("#home-section.active #welcome-card:not([hidden])")


def test_begin_creates_one_attempt_even_if_pressed_twice(make_page):
    page, api = at_instructions(make_page)
    page.evaluate("() => { const b = document.getElementById('study-pretest-begin'); b.click(); b.click(); }")
    page.wait_for_selector("#exam-section.active")
    assert api.pretest_starts == 1


def test_interrupted_pretest_resumes_where_it_stopped(make_page, browser):
    api = StudyApi(consent="agreed", saved=SAVED_SURVEY)
    context = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = make_page(api, context=context)
    page.wait_for_selector("#study-pretest-section.active")
    page.click("#study-pretest-begin")
    page.wait_for_selector("#exam-section.active")
    answer_question(page, 3, 55)

    page.reload()  # interrupted session
    page.wait_for_selector("#study-pretest-section.active")
    assert page.inner_text("#study-pretest-begin") == "Continue Pre-Test"
    page.click("#study-pretest-begin")
    page.wait_for_selector("#exam-section.active")
    assert "Question 2 of 3" in page.inner_text("#question-counter")

    answer_question(page, 2, 65)
    answer_question(page, 0, 30, last=True)
    page.wait_for_selector("#study-pretest-done-section.active")
    assert api.submitted["answers"] == {"11": 3, "12": 2, "13": 0}
    assert api.submitted["confidence"]["11"] == 55
    assert api.pretest_starts == 2  # the same attempt, resumed
    assert page.evaluate("localStorage.getItem('calibr-assessment-draft:900')") is None


def test_participant_who_finished_the_pretest_goes_to_practice(make_page):
    page = make_page(StudyApi(consent="agreed", saved=SAVED_SURVEY, pretest="completed"))
    page.wait_for_selector("#home-section.active #topic-options input")
    page.wait_for_timeout(200)
    assert page.is_visible(".studio-nav")


def test_pretest_submitted_elsewhere_ends_the_onboarding(make_page):
    page, api = at_instructions(make_page)
    api.pretest = "completed"  # finished in another tab meanwhile
    page.click("#study-pretest-begin")
    page.wait_for_selector("#home-section.active")
    assert page.is_visible(".studio-nav")


def test_failure_to_start_is_explained(make_page):
    page, _ = at_instructions(make_page, pretest_fail=True)
    page.click("#study-pretest-begin")
    page.wait_for_selector("#study-pretest-error:not([hidden])")
    assert "couldn’t be started" in page.inner_text("#study-pretest-error")
    assert page.is_enabled("#study-pretest-begin")
    assert page.is_visible("#study-pretest-section")


def test_practice_is_unchanged_while_study_is_off(make_page):
    """Practice still asks for topic and score predictions."""
    page = make_page(StudyApi(enabled=False))
    page.wait_for_selector("#home-section.active #topic-options input")
    page.click("#start-btn")
    page.wait_for_selector("#topic-prediction-panel .topic-prediction-slider")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_instructions_are_accessible(make_page, theme):
    page, _ = at_instructions(make_page)
    set_theme(page, theme)
    page.fill("#study-demo-number", "40")
    assert axe_violations(page) == []


def test_instructions_fit_a_phone(make_page):
    page = make_page(StudyApi(consent="agreed", saved=SAVED_SURVEY), width=320, height=640)
    page.wait_for_selector("#study-pretest-section.active")
    assert_no_horizontal_scroll(page, "pre-test instructions")


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_confirmation_is_accessible(make_page, theme):
    page, _ = at_instructions(make_page)
    page.click("#study-pretest-begin")
    page.wait_for_selector("#exam-section.active")
    answer_question(page, 1, 80)
    answer_question(page, 2, 65)
    answer_question(page, 0, 30, last=True)
    page.wait_for_selector("#study-pretest-done-section.active")
    set_theme(page, theme)
    assert axe_violations(page) == []
