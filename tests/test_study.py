"""
Tests for the study onboarding API: introduction settings (Stage 1),
participant information and consent (Stage 2), background survey (Stage 3),
pre-test instructions and the pre-test attempt (Stage 4).

Covers:
- Consent: versioned, append-only decisions; agree/decline/outdated states;
  optional consents recorded separately; research data refused without consent
- The survey definition is read from study/statcal_educational_background.json unchanged
- Validation: required questions, unknown questions and options, unsupported types
- Persistence: one submission per participant, replaced on resubmission, version recorded
- Authentication, per-user isolation, and 404 while the study is switched off
"""

import json
import os

import pytest
from fastapi.testclient import TestClient

from app import study

TEST_DB = "test_study.db"

ANSWERS = {
    "math_education": 4,
    "statistics_education": 3,
    "statistics_recency": 2,
    "informal_statistics_education": 6,
}


@pytest.fixture
def client(monkeypatch):
    """FastAPI test client backed by a fresh SQLite database, with the study switched on."""
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

    from app import db
    original_path, original_url = db.DATABASE_PATH, db.DATABASE_URL
    db.DATABASE_PATH = TEST_DB
    db.DATABASE_URL = None

    from app.main import app
    db.init_db()

    from app.auth import _rate_limit_store
    _rate_limit_store.clear()

    monkeypatch.setattr(study, "is_enabled", lambda: True)
    yield TestClient(app)

    db.DATABASE_PATH, db.DATABASE_URL = original_path, original_url
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


def _login(client, email="participant@example.com", consent=True):
    """Register and sign in; by default also agree to the current participant information."""
    client.post("/api/auth/register", json={"email": email, "password": "TestPass123!"})
    response = client.post("/api/auth/login", json={"email": email, "password": "TestPass123!"})
    assert response.status_code == 200
    if consent:
        _decide(client, "agree")


def _pretest_answers(questions, confidence=60):
    return {
        "answers": {str(q["id"]): 0 for q in questions},
        "confidence": {str(q["id"]): confidence for q in questions},
    }


def _complete_pretest(client):
    """Begin and submit the pre-test (consent and survey must be done)."""
    attempt = client.post("/api/study/pretest")
    assert attempt.status_code == 200, attempt.text
    body = attempt.json()
    response = client.post(f"/api/exams/{body['exam_id']}/submit", json=_pretest_answers(body["questions"]))
    assert response.status_code == 200, response.text
    return body


def _decide(client, decision, **extra):
    version = study.get_consent_document()["version"]
    response = client.post("/api/study/consent", json={"decision": decision, "version": version, **extra})
    assert response.status_code == 200, response.text
    return response.json()


# ---------------------------------------------------------------------------
# Survey definition
# ---------------------------------------------------------------------------

def test_survey_matches_the_survey_file():
    with open(study.SURVEY_PATH, encoding="utf-8") as f:
        source = json.load(f)
    survey = study.load_survey()

    assert survey["id"] == "statcal_educational_background"
    assert survey["title"] == source["title"]
    assert [q["id"] for q in survey["questions"]] == [q["id"] for q in source["questions"]]
    for loaded, original in zip(survey["questions"], source["questions"]):
        assert loaded["question"] == original["question"]
        assert loaded["options"] == original["options"]
        assert loaded["required"] is True  # nothing in the file marks a question optional


def test_survey_version_follows_file_contents(tmp_path):
    path = tmp_path / "survey.json"
    data = {"title": "S", "questions": [
        {"id": "q1", "question": "Q?", "type": "single_choice", "options": [{"value": 1, "label": "A"}]}]}
    path.write_text(json.dumps(data))
    first = study.load_survey(str(path))["version"]
    assert study.load_survey(str(path))["version"] == first

    data["questions"][0]["question"] = "Changed?"
    path.write_text(json.dumps(data))
    assert study.load_survey(str(path))["version"] != first


def test_optional_flag_in_file_is_honoured(tmp_path):
    path = tmp_path / "survey.json"
    path.write_text(json.dumps({"questions": [
        {"id": "q1", "question": "Q?", "type": "single_choice", "required": False,
         "options": [{"value": 1, "label": "A"}]}]}))
    survey = study.load_survey(str(path))
    assert survey["questions"][0]["required"] is False
    assert study.validate_responses(survey, {}) == {}


@pytest.mark.parametrize("questions, message", [
    ([{"id": "q1", "question": "Q?", "type": "free_text", "options": [{"value": 1, "label": "A"}]}], "unsupported type"),
    ([{"id": "q1", "question": "Q?", "type": "single_choice", "options": [{"value": 1, "label": "A"}]},
      {"id": "q1", "question": "Q2?", "type": "single_choice", "options": [{"value": 1, "label": "A"}]}], "repeated"),
    ([{"id": "q1", "question": "Q?", "type": "single_choice",
       "options": [{"value": 1, "label": "A"}, {"value": 1, "label": "B"}]}], "values repeated"),
])
def test_bad_survey_files_are_rejected(tmp_path, questions, message):
    path = tmp_path / "survey.json"
    path.write_text(json.dumps({"questions": questions}))
    with pytest.raises(ValueError, match=message):
        study.load_survey(str(path))


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------

def test_status_endpoint_is_public(client):
    assert client.get("/api/study").json()["enabled"] is True


def test_new_participant_has_no_response(client):
    _login(client)
    body = client.get("/api/study/survey").json()
    assert body["response"] is None
    assert len(body["survey"]["questions"]) == 4


def test_submit_saves_responses_and_version(client):
    _login(client)
    response = client.put("/api/study/survey", json={"responses": ANSWERS})
    assert response.status_code == 200
    saved = response.json()["response"]
    assert saved["responses"] == ANSWERS
    assert saved["survey_version"] == study.load_survey()["version"]
    assert saved["submitted_at"]

    # Retrievable afterwards (resuming, and later analysis)
    assert client.get("/api/study/survey").json()["response"]["responses"] == ANSWERS


def test_resubmitting_replaces_and_keeps_first_submission_time(client):
    _login(client)
    first = client.put("/api/study/survey", json={"responses": ANSWERS}).json()["response"]
    changed = {**ANSWERS, "math_education": 2}
    second = client.put("/api/study/survey", json={"responses": changed}).json()["response"]

    assert second["responses"] == changed
    assert second["submitted_at"] == first["submitted_at"]

    from app import db
    with db.get_db() as conn:
        count = conn.execute("SELECT COUNT(*) FROM study_survey_responses").fetchone()[0]
    assert count == 1


def test_missing_required_answer_is_rejected(client):
    _login(client)
    partial = {k: v for k, v in ANSWERS.items() if k != "statistics_recency"}
    response = client.put("/api/study/survey", json={"responses": partial})
    assert response.status_code == 400
    assert response.json()["detail"]["errors"] == {"statistics_recency": "Select a response"}
    assert client.get("/api/study/survey").json()["response"] is None


@pytest.mark.parametrize("change, error_key", [
    ({"math_education": 99}, "math_education"),          # not a listed option
    ({"math_education": "4"}, "math_education"),         # option values keep their type
    ({"favourite_colour": 1}, "favourite_colour"),       # unknown question
])
def test_invalid_answers_are_rejected(client, change, error_key):
    _login(client)
    response = client.put("/api/study/survey", json={"responses": {**ANSWERS, **change}})
    assert response.status_code == 400
    assert error_key in response.json()["detail"]["errors"]


def test_boolean_is_not_read_as_option_one(client):
    _login(client)
    response = client.put("/api/study/survey", json={"responses": {**ANSWERS, "statistics_education": True}})
    assert response.status_code == 422


def test_survey_requires_sign_in(client):
    assert client.get("/api/study/survey").status_code == 401
    assert client.put("/api/study/survey", json={"responses": ANSWERS}).status_code == 401


def test_responses_are_per_participant(client):
    _login(client, "a@example.com")
    client.put("/api/study/survey", json={"responses": ANSWERS})
    client.post("/api/auth/logout")
    _login(client, "b@example.com")
    assert client.get("/api/study/survey").json()["response"] is None


def test_survey_is_off_when_study_disabled(client, monkeypatch):
    monkeypatch.setattr(study, "is_enabled", lambda: False)
    _login(client, consent=False)
    assert client.get("/api/study").json() == {"enabled": False}
    assert client.get("/api/study/survey").status_code == 404
    assert client.put("/api/study/survey", json={"responses": ANSWERS}).status_code == 404


def test_config_file_ships_with_study_off():
    with open(study.CONFIG_PATH, encoding="utf-8") as f:
        assert json.load(f)["enabled"] is False


# ---------------------------------------------------------------------------
# Stage 1: introduction settings
# ---------------------------------------------------------------------------

def _config(tmp_path, monkeypatch, introduction):
    path = tmp_path / "study_config.json"
    path.write_text(json.dumps({"enabled": True, "introduction": introduction}))
    monkeypatch.setattr(study, "CONFIG_PATH", str(path))


def test_introduction_unset_values_are_reported_not_invented(tmp_path, monkeypatch):
    _config(tmp_path, monkeypatch, {"daily_time_commitment": None, "total_time_commitment": "  ",
                                    "minimum_participation": [], "recommendations": []})
    intro = study.get_introduction()
    assert intro["daily_time_commitment"] is None
    assert intro["total_time_commitment"] is None
    assert intro["minimum_participation"] is None
    assert intro["recommendations"] == []
    assert intro["unresolved"] == ["daily_time_commitment", "total_time_commitment", "minimum_participation"]


def test_introduction_values_from_config(tmp_path, monkeypatch):
    _config(tmp_path, monkeypatch, {"daily_time_commitment": "About 20 minutes",
                                    "total_time_commitment": "About 2 hours",
                                    "minimum_participation": "Complete both tests.",
                                    "recommendations": ["Practise daily.", ""]})
    intro = study.get_introduction()
    assert intro["minimum_participation"] == ["Complete both tests."]  # a single string is accepted
    assert intro["recommendations"] == ["Practise daily."]
    assert intro["unresolved"] == []


def test_status_includes_introduction_only_while_running(client, monkeypatch):
    body = client.get("/api/study").json()
    assert body["enabled"] is True
    assert set(body["introduction"]) >= {"daily_time_commitment", "unresolved"}

    monkeypatch.setattr(study, "is_enabled", lambda: False)
    assert client.get("/api/study").json() == {"enabled": False}


# ---------------------------------------------------------------------------
# Stage 2: participant information and consent
# ---------------------------------------------------------------------------

def _consent_config(tmp_path, monkeypatch, **consent):
    base = {"version": "v1", "approved": False, "sections": [
        {"id": "usage", "heading": "Data usage", "paragraphs": ["Used to evaluate Calibr."],
         "fields": [{"id": "contact", "label": "Researcher contact", "value": None},
                    {"id": "retention_period", "label": "Retention", "value": "Five years"}]}],
        "optional_consents": [{"id": "notes", "label": "Include my notes in the research data."}]}
    base.update(consent)
    path = tmp_path / "study_config.json"
    path.write_text(json.dumps({"enabled": True, "consent": base}))
    monkeypatch.setattr(study, "CONFIG_PATH", str(path))


def test_shipped_consent_is_an_unapproved_template():
    doc = study.get_consent_document()
    assert doc["approved"] is False
    assert doc["version"]
    # Every researcher field ships empty: nothing about access, retention,
    # contact or rights is invented
    assert set(doc["unresolved"]) == {
        "notes_in_research", "data_access", "retention_period", "identification",
        "reporting", "withdrawal", "contact", "voluntary_participation"}
    headings = [s["heading"] for s in doc["sections"]]
    assert headings == ["Purpose of the study", "Study procedures", "Data collection",
                        "Data usage and confidentiality", "Potential risks and benefits",
                        "Voluntary participation"]


def test_shipped_data_list_does_not_claim_an_exit_survey_is_collected():
    """The app has no exit survey, so the data-collection list mustn't say it stores one."""
    doc = study.get_consent_document()
    collected = next(s for s in doc["sections"] if s["id"] == "data-collection")
    assert not any("exit survey" in item.lower() for item in collected["items"])


def test_consent_document_unresolved_fields(tmp_path, monkeypatch):
    _consent_config(tmp_path, monkeypatch)
    doc = study.get_consent_document()
    assert doc["unresolved"] == ["contact"]
    assert doc["sections"][0]["fields"][1]["value"] == "Five years"
    assert doc["optional_consents"] == [{"id": "notes", "label": "Include my notes in the research data."}]


def test_signed_out_visitor_can_read_the_information(client):
    body = client.get("/api/study/consent").json()
    assert body["status"] == "none"
    assert body["record"] is None
    assert body["document"]["sections"]


def test_new_participant_has_not_decided(client):
    _login(client, consent=False)
    assert client.get("/api/study/consent").json()["status"] == "none"


def test_agreeing_records_version_and_time(client):
    _login(client, consent=False)
    body = _decide(client, "agree")
    assert body["status"] == "agreed"
    assert body["record"]["decision"] == "agree"
    assert body["record"]["consent_version"] == study.get_consent_document()["version"]
    assert body["record"]["created_at"]
    # Persists
    assert client.get("/api/study/consent").json()["status"] == "agreed"


def test_declining_is_recorded_and_can_be_reversed(client):
    _login(client, consent=False)
    assert _decide(client, "decline")["status"] == "declined"
    assert _decide(client, "agree")["status"] == "agreed"

    from app import db
    with db.get_db() as conn:
        decisions = [r[0] for r in conn.execute("SELECT decision FROM study_consents ORDER BY id")]
    assert decisions == ["decline", "agree"]  # earlier decisions are kept


def test_consent_requires_sign_in(client):
    version = study.get_consent_document()["version"]
    response = client.post("/api/study/consent", json={"decision": "agree", "version": version})
    assert response.status_code == 401


def test_stale_version_is_refused(client):
    _login(client, consent=False)
    response = client.post("/api/study/consent", json={"decision": "agree", "version": "old"})
    assert response.status_code == 409
    assert client.get("/api/study/consent").json()["status"] == "none"


def test_new_version_asks_participants_to_decide_again(client, tmp_path, monkeypatch):
    _consent_config(tmp_path, monkeypatch, version="v1")
    _login(client, consent=False)
    _decide(client, "agree")
    _consent_config(tmp_path, monkeypatch, version="v2")
    assert client.get("/api/study/consent").json()["status"] == "outdated"
    assert client.get("/api/study/survey").status_code == 403


def test_optional_consents_are_recorded_separately(client, tmp_path, monkeypatch):
    _consent_config(tmp_path, monkeypatch)
    _login(client, consent=False)
    # Agreeing without ticking the optional box records it as false
    assert _decide(client, "agree")["record"]["optional"] == {"notes": False}
    assert _decide(client, "agree", optional={"notes": True})["record"]["optional"] == {"notes": True}
    # A refusal records no optional consent, whatever was sent
    assert _decide(client, "decline", optional={"notes": True})["record"]["optional"] == {"notes": False}


def test_unknown_optional_consent_is_refused(client, tmp_path, monkeypatch):
    _consent_config(tmp_path, monkeypatch)
    _login(client, consent=False)
    response = client.post("/api/study/consent",
                           json={"decision": "agree", "version": "v1", "optional": {"marketing": True}})
    assert response.status_code == 409


@pytest.mark.parametrize("decide", [None, "decline"])
def test_no_research_data_without_consent(client, decide):
    _login(client, consent=False)
    if decide:
        _decide(client, decide)
    assert client.get("/api/study/survey").status_code == 403
    assert client.put("/api/study/survey", json={"responses": ANSWERS}).status_code == 403
    assert client.post("/api/exams/start", json={"num_questions": 3}).status_code == 403


def test_practice_waits_for_the_survey_and_the_pretest(client):
    _login(client)
    response = client.post("/api/exams/start", json={"num_questions": 3})
    assert response.status_code == 403
    assert "background survey" in response.json()["detail"]

    client.put("/api/study/survey", json={"responses": ANSWERS})
    response = client.post("/api/exams/start", json={"num_questions": 3})
    assert response.status_code == 403
    assert "pre-test" in response.json()["detail"]

    _complete_pretest(client)
    assert client.post("/api/exams/start", json={"num_questions": 3}).status_code == 200


def test_pretest_always_has_calibration_and_practice_may_turn_it_off(client):
    """The pre-test collects confidence for every question; practice during the study may skip it."""
    from app import db
    _ready_for_pretest(client)
    body = _complete_pretest(client)
    assert db.get_exam_meta(body["exam_id"])["calibration_enabled"] is True

    practice = client.post("/api/exams/start", json={"num_questions": 3, "calibration": False})
    assert practice.status_code == 200
    assert db.get_exam_meta(practice.json()["exam_id"])["calibration_enabled"] is False


def test_consent_not_required_while_study_is_off(client, monkeypatch):
    monkeypatch.setattr(study, "is_enabled", lambda: False)
    _login(client, consent=False)
    assert client.post("/api/exams/start", json={"num_questions": 3}).status_code == 200
    assert client.get("/api/study/consent").status_code == 404


def test_assessments_need_sign_in_during_the_study(client):
    assert client.post("/api/exams/start", json={"num_questions": 3}).status_code == 401


def test_signed_out_practice_is_unaffected_while_study_is_off(client, monkeypatch):
    monkeypatch.setattr(study, "is_enabled", lambda: False)
    assert client.post("/api/exams/start", json={"num_questions": 3}).status_code == 200


# ---------------------------------------------------------------------------
# Registration within the study
# ---------------------------------------------------------------------------

def test_registration_then_consent_then_survey_link_to_one_user_id(client):
    """The order the frontend follows: register, sign in, record consent, submit the survey."""
    _login(client, "new@example.com", consent=False)
    user_id = client.get("/api/auth/me").json()["id"]
    _decide(client, "agree")
    client.put("/api/study/survey", json={"responses": ANSWERS})
    _complete_pretest(client)
    exam = client.post("/api/exams/start", json={"num_questions": 3})
    assert exam.status_code == 200

    from app import db
    with db.get_db() as conn:
        assert conn.execute("SELECT user_id FROM study_consents").fetchone()[0] == user_id
        assert conn.execute("SELECT user_id FROM study_survey_responses").fetchone()[0] == user_id
        exam_user = conn.execute("SELECT user_id FROM exams WHERE id = ?", (exam.json()["exam_id"],)).fetchone()[0]
    assert exam_user == user_id


def test_progress_survives_a_new_session(client):
    _login(client)
    client.put("/api/study/survey", json={"responses": ANSWERS})
    client.cookies.clear()  # a new browser session
    _login(client, consent=False)
    assert client.get("/api/study/consent").json()["status"] == "agreed"
    assert client.get("/api/study/survey").json()["response"]["responses"] == ANSWERS


# ---------------------------------------------------------------------------
# Stage 4: pre-test
# ---------------------------------------------------------------------------

PRETEST_FILE = os.path.join(os.path.dirname(study.SURVEY_PATH), "calibr_pretest.json")


def _ready_for_pretest(client, email="participant@example.com"):
    _login(client, email)
    assert client.put("/api/study/survey", json={"responses": ANSWERS}).status_code == 200


def _pretest_rows():
    from app import db
    with db.get_db() as conn:
        return conn.execute(
            "SELECT id, question_text, unit, item_ref FROM questions WHERE assessment = 'pretest' ORDER BY id"
        ).fetchall()


def test_pretest_file_is_loaded_in_order_and_kept_out_of_practice(client):
    with open(PRETEST_FILE, encoding="utf-8") as f:
        source = json.load(f)
    expected = [(str(u["unit"]), q["pair_id"], q["question"]) for u in source["units"] for q in u["questions"]]
    rows = _pretest_rows()
    assert [(r["unit"], r["item_ref"], r["question_text"]) for r in rows] == expected
    assert len(rows) == source["total_questions"] == 20

    # Practice topics still count only the practice bank, and never draw pre-test items
    topics = client.get("/api/exams/topics").json()["topics"]
    assert all(t["count"] == 20 for t in topics)
    from app import db
    pretest_ids = {r["id"] for r in rows}
    drawn = {q["id"] for _ in range(5) for q in db.get_random_questions(count=20)}
    assert not drawn & pretest_ids


def test_pretest_loads_once(client):
    from app import db
    db.init_db()
    assert len(_pretest_rows()) == 20


def test_pretest_instructions_data(client):
    _ready_for_pretest(client)
    body = client.get("/api/study/pretest").json()
    assert body["total_questions"] == 20
    assert body["attempt"] is None
    # Shipped config: only the time limit is decided (Calibr has no timer)
    assert body["settings"]["time_limit"] == "There is no time limit."
    assert body["settings"]["unresolved"] == ["calculator", "scratch_paper", "breaks", "resumption"]


def test_pretest_settings_from_config(tmp_path, monkeypatch):
    path = tmp_path / "study_config.json"
    path.write_text(json.dumps({"enabled": True, "pretest": {"calculator": "A basic calculator is allowed.",
                                                             "time_limit": "No time limit."}}))
    monkeypatch.setattr(study, "CONFIG_PATH", str(path))
    settings = study.get_pretest_settings()
    assert settings["calculator"] == "A basic calculator is allowed."
    assert settings["unresolved"] == ["scratch_paper", "breaks", "resumption"]


def test_pretest_needs_consent_and_survey(client):
    _login(client, consent=False)
    assert client.get("/api/study/pretest").status_code == 403
    assert client.post("/api/study/pretest").status_code == 403
    _decide(client, "agree")
    response = client.post("/api/study/pretest")
    assert response.status_code == 403
    assert "background survey" in response.json()["detail"]
    client.cookies.clear()
    assert client.post("/api/study/pretest").status_code == 401


def test_beginning_returns_the_questions_without_answers(client):
    _ready_for_pretest(client)
    body = client.post("/api/study/pretest").json()
    assert body["assessment"] == "pretest"
    assert body["resumed"] is False
    assert [q["id"] for q in body["questions"]] == [r["id"] for r in _pretest_rows()]
    for q in body["questions"]:
        assert set(q) == {"id", "question_text", "options", "unit", "unit_name"}  # no answers or explanations
        assert len(q["options"]) == 4
    assert client.get("/api/study/pretest").json()["attempt"]["exam_id"] == body["exam_id"]


def test_beginning_again_resumes_the_same_attempt(client):
    _ready_for_pretest(client)
    first = client.post("/api/study/pretest").json()
    second = client.post("/api/study/pretest").json()
    assert second["exam_id"] == first["exam_id"]
    assert second["resumed"] is True
    assert [q["id"] for q in second["questions"]] == [q["id"] for q in first["questions"]]

    from app import db
    with db.get_db() as conn:
        count = conn.execute("SELECT COUNT(*) FROM exams WHERE assessment = 'pretest'").fetchone()[0]
    assert count == 1


def test_database_refuses_a_second_attempt(client):
    _ready_for_pretest(client)
    client.post("/api/study/pretest")
    user_id = client.get("/api/auth/me").json()["id"]
    from app import db
    with pytest.raises(Exception):
        db.create_exam([1], user_id=user_id, assessment="pretest")


def test_each_participant_gets_their_own_attempt(client):
    _ready_for_pretest(client, "a@example.com")
    a = client.post("/api/study/pretest").json()["exam_id"]
    client.cookies.clear()
    _ready_for_pretest(client, "b@example.com")
    b = client.post("/api/study/pretest").json()["exam_id"]
    assert a != b


def test_pretest_must_be_complete(client):
    _ready_for_pretest(client)
    body = client.post("/api/study/pretest").json()
    payload = _pretest_answers(body["questions"])
    del payload["confidence"][str(body["questions"][-1]["id"])]
    response = client.post(f"/api/exams/{body['exam_id']}/submit", json=payload)
    assert response.status_code == 400
    assert client.get("/api/study/pretest").json()["attempt"]["completed_at"] is None


def test_pretest_confidence_must_be_0_to_100(client):
    _ready_for_pretest(client)
    body = client.post("/api/study/pretest").json()
    response = client.post(f"/api/exams/{body['exam_id']}/submit", json=_pretest_answers(body["questions"], 150))
    assert response.status_code == 400


def test_only_the_participant_can_submit_their_pretest(client):
    _ready_for_pretest(client, "a@example.com")
    body = client.post("/api/study/pretest").json()
    payload = _pretest_answers(body["questions"])
    client.cookies.clear()
    assert client.post(f"/api/exams/{body['exam_id']}/submit", json=payload).status_code == 403
    _login(client, "b@example.com")
    assert client.post(f"/api/exams/{body['exam_id']}/submit", json=payload).status_code == 403


def test_pretest_is_submitted_once(client):
    _ready_for_pretest(client)
    body = _complete_pretest(client)
    again = client.post(f"/api/exams/{body['exam_id']}/submit", json=_pretest_answers(body["questions"]))
    assert again.status_code == 409
    assert client.post("/api/study/pretest").status_code == 409
    attempt = client.get("/api/study/pretest").json()["attempt"]
    assert attempt["completed_at"]

    from app import db
    with db.get_db() as conn:
        answers = conn.execute("SELECT COUNT(*) FROM exam_answers WHERE exam_id = ?", (body["exam_id"],)).fetchone()[0]
    assert answers == 20


def test_survey_is_final_once_the_pretest_begins(client):
    _ready_for_pretest(client)
    client.post("/api/study/pretest")
    response = client.put("/api/study/survey", json={"responses": {**ANSWERS, "math_education": 1}})
    assert response.status_code == 409
    assert client.get("/api/study/survey").json()["response"]["responses"] == ANSWERS


def test_pretest_submission_is_confirmed_without_results(client):
    _ready_for_pretest(client)
    body = client.post("/api/study/pretest").json()
    response = client.post(f"/api/exams/{body['exam_id']}/submit", json=_pretest_answers(body["questions"]))
    assert response.status_code == 200
    assert response.json() == {"exam_id": body["exam_id"], "assessment": "pretest", "submitted": True}
    assert client.get(f"/api/exams/{body['exam_id']}/results").status_code == 403

    # Scored and stored for the research all the same
    from app import db
    with db.get_db() as conn:
        score = conn.execute("SELECT score FROM exams WHERE id = ?", (body["exam_id"],)).fetchone()[0]
    assert score is not None


def test_pretest_never_appears_in_history_trends_or_statistics(client):
    _ready_for_pretest(client)
    _complete_pretest(client)
    history = client.get("/api/exams/history").json()
    assert history["exams"] == []
    assert history.get("total", 0) == 0
    assert client.get("/api/exams/trends").json()["trends"] == []
    assert client.get("/api/exams/statistics").json()["total_exams"] == 0

    # A practice exam afterwards does appear
    exam = client.post("/api/exams/start", json={"num_questions": 3}).json()
    client.post(f"/api/exams/{exam['exam_id']}/submit", json=_pretest_answers(exam["questions"]))
    assert [e["id"] for e in client.get("/api/exams/history").json()["exams"]] == [exam["exam_id"]]


def test_pretest_is_not_counted_for_the_tour(client):
    _ready_for_pretest(client)
    _complete_pretest(client)
    # The guided tour is still offered after the pre-test
    onboarding = client.get("/api/onboarding").json()
    assert onboarding["progress"]["completed_exams"] == 0
    assert onboarding["state"]["tour"] == "new"


def test_practice_submission_rules_are_unchanged(client, monkeypatch):
    """Practice exams keep their old behaviour: partial answers are scored, no owner check.
    (Each answer needs a confidence rating, as every practice with calibration on does.)"""
    monkeypatch.setattr(study, "is_enabled", lambda: False)
    exam = client.post("/api/exams/start", json={"num_questions": 3}).json()
    first = exam["questions"][0]["id"]
    response = client.post(f"/api/exams/{exam['exam_id']}/submit",
                           json={"answers": {str(first): 0}, "confidence": {str(first): 70}})
    assert response.status_code == 200
