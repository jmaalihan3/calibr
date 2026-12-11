"""
Tests for onboarding progress and the guided-exam flag.

Covers:
- Defaults: new students are offered the tour; students with results skip it
- Partial updates: tour state, flags, additive tips and checklist items
- Validation of unknown tour states, tips and items
- Progress counts (completed exams, notes) that back the checklist
- Authentication and per-user isolation
- Guided exams: stored, labelled in history, scored like any other exam
"""

import os

import pytest
from fastapi.testclient import TestClient

TEST_DB = "test_onboarding.db"


@pytest.fixture
def client():
    """FastAPI test client backed by a fresh SQLite database."""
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

    yield TestClient(app)

    db.DATABASE_PATH, db.DATABASE_URL = original_path, original_url
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


def _login(client, email):
    client.post("/api/auth/register", json={"email": email, "password": "TestPass123!"})
    response = client.post("/api/auth/login", json={"email": email, "password": "TestPass123!"})
    assert response.status_code == 200


def _completed_exam(client, guided=False, num_questions=3):
    exam = client.post("/api/exams/start", json={"num_questions": num_questions, "guided": guided}).json()
    question_ids = [q["id"] for q in exam["questions"]]
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={
        "answers": {str(q): 0 for q in question_ids},
        "confidence": {str(q): 60 for q in question_ids},
        "predicted_score": 1,
    })
    assert response.status_code == 200
    return exam["exam_id"]


# --- Defaults ---------------------------------------------------------------

def test_new_student_is_offered_the_tour(client):
    _login(client, "new@example.com")

    body = client.get("/api/onboarding").json()

    assert body == {
        "state": {"tour": "new", "primer_seen": False, "checklist_hidden": False,
                  "seen_tips": [], "done": []},
        "progress": {"completed_exams": 0, "notes": 0},
    }


def test_student_with_results_skips_the_welcome_card(client):
    _login(client, "returning@example.com")
    _completed_exam(client)

    body = client.get("/api/onboarding").json()

    assert body["state"]["tour"] == "skipped"
    assert body["progress"]["completed_exams"] == 1


def test_requires_sign_in(client):
    assert client.get("/api/onboarding").status_code == 401
    assert client.patch("/api/onboarding", json={"tour": "done"}).status_code == 401


# --- Updates ----------------------------------------------------------------

def test_update_is_partial_and_persists(client):
    _login(client, "a@example.com")

    client.patch("/api/onboarding", json={"tour": "active"})
    response = client.patch("/api/onboarding", json={"primer_seen": True})

    assert response.status_code == 200
    state = client.get("/api/onboarding").json()["state"]
    assert state["tour"] == "active"
    assert state["primer_seen"] is True
    assert state["checklist_hidden"] is False


def test_tips_and_items_are_additive_and_deduplicated(client):
    _login(client, "b@example.com")

    client.patch("/api/onboarding", json={"add_seen_tips": ["confidence"], "add_done": ["start"]})
    client.patch("/api/onboarding", json={"add_seen_tips": ["calibration", "confidence"],
                                          "add_done": ["note"]})

    state = client.get("/api/onboarding").json()["state"]
    assert state["seen_tips"] == ["confidence", "calibration"]
    assert state["done"] == ["start", "note"]


@pytest.mark.parametrize("payload", [
    {"add_seen_tips": ["not-a-tip"]},
    {"add_done": ["not-an-item"]},
])
def test_unknown_tip_or_item_rejected(client, payload):
    _login(client, "c@example.com")

    response = client.patch("/api/onboarding", json=payload)

    assert response.status_code == 400
    assert client.get("/api/onboarding").json()["state"]["seen_tips"] == []


def test_unknown_tour_state_rejected(client):
    _login(client, "d@example.com")
    assert client.patch("/api/onboarding", json={"tour": "halfway"}).status_code == 422


def test_state_is_per_user(client):
    _login(client, "first@example.com")
    client.patch("/api/onboarding", json={"tour": "done", "checklist_hidden": True})

    _login(client, "second@example.com")
    state = client.get("/api/onboarding").json()["state"]

    assert state["tour"] == "new"
    assert state["checklist_hidden"] is False


def test_progress_counts_exams_and_notes(client):
    _login(client, "e@example.com")
    exam_id = _completed_exam(client)
    _completed_exam(client)
    client.post(f"/api/exams/{exam_id}/notes", json={"content": "Revisit two-way tables"})

    progress = client.get("/api/onboarding").json()["progress"]

    assert progress == {"completed_exams": 2, "notes": 1}


def test_other_users_notes_not_counted(client):
    _login(client, "owner@example.com")
    exam_id = _completed_exam(client)
    client.post(f"/api/exams/{exam_id}/notes", json={"content": "Mine"})

    _login(client, "other@example.com")
    assert client.get("/api/onboarding").json()["progress"]["notes"] == 0


# --- Guided exams -----------------------------------------------------------

def test_guided_exam_is_labelled_in_history(client):
    _login(client, "f@example.com")
    _completed_exam(client, guided=True)
    _completed_exam(client)

    exams = client.get("/api/exams/history").json()["exams"]

    assert [e["is_guided"] for e in exams] == [False, True]  # newest first


def test_guided_exam_counts_in_trends_and_scores_normally(client):
    _login(client, "g@example.com")
    guided_id = _completed_exam(client, guided=True)
    plain_id = _completed_exam(client)

    trends = client.get("/api/exams/trends").json()["trends"]
    guided = client.get(f"/api/exams/{guided_id}/results").json()
    plain = client.get(f"/api/exams/{plain_id}/results").json()

    assert [t["exam_id"] for t in trends] == [guided_id, plain_id]
    assert set(guided) == set(plain)


def test_guided_defaults_to_false(client):
    _login(client, "h@example.com")
    exam = client.post("/api/exams/start", json={"num_questions": 1}).json()
    qid = str(exam["questions"][0]["id"])
    client.post(f"/api/exams/{exam['exam_id']}/submit",
                json={"answers": {qid: 0}, "confidence": {qid: 50}})

    assert client.get("/api/exams/history").json()["exams"][0]["is_guided"] is False
