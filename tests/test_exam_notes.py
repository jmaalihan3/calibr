"""
Tests for assessment notes on exam results.

Covers:
- Creating, listing, editing and deleting notes
- Optional associations (general / accuracy / calibration / topic / question) and changing them
- Invalid submissions (empty, whitespace, bad type, foreign topic or question, unsubmitted exam)
- Notes staying with the right attempt across revisits and retakes
- Ownership: another user can't see or change a user's notes
- Persistence across a re-initialised database (app restart)
"""

import os

import pytest
from fastapi.testclient import TestClient

TEST_DB = "test_notes.db"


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


def _completed_exam(client, num_questions=3, units=None):
    """Start and submit an exam; returns (exam_id, [question_id, ...])."""
    payload = {"num_questions": num_questions}
    if units is not None:
        payload["units"] = units
    exam = client.post("/api/exams/start", json=payload).json()
    question_ids = [q["id"] for q in exam["questions"]]
    answers = {str(qid): 0 for qid in question_ids}
    confidence = {str(qid): 60 for qid in question_ids}
    response = client.post(f"/api/exams/{exam['exam_id']}/submit",
                           json={"answers": answers, "confidence": confidence})
    assert response.status_code == 200
    return exam["exam_id"], question_ids


def _login(client, email):
    client.post("/api/auth/register", json={"email": email, "password": "TestPass123!"})
    response = client.post("/api/auth/login", json={"email": email, "password": "TestPass123!"})
    assert response.status_code == 200


# --- Creation and retrieval -------------------------------------------------

def test_results_include_exam_id(client):
    exam_id, _ = _completed_exam(client)
    assert client.get(f"/api/exams/{exam_id}/results").json()["exam_id"] == exam_id


def test_create_general_note_without_association(client):
    exam_id, _ = _completed_exam(client)

    response = client.post(f"/api/exams/{exam_id}/notes",
                           json={"content": "  Review conditional probability.  "})

    assert response.status_code == 201
    note = response.json()
    assert note["content"] == "Review conditional probability."  # trimmed
    assert note["assessment_attempt_id"] == exam_id
    assert note["association"] == {"type": "general", "id": None}
    assert note["note_id"]
    assert note["created_at"].endswith("Z")
    assert note["created_at"] == note["updated_at"]


@pytest.mark.parametrize("assoc_type", ["general", "accuracy", "calibration"])
def test_create_note_with_metric_association(client, assoc_type):
    exam_id, _ = _completed_exam(client)
    response = client.post(f"/api/exams/{exam_id}/notes",
                           json={"content": "x", "association": {"type": assoc_type}})
    assert response.status_code == 201
    assert response.json()["association"] == {"type": assoc_type, "id": None}


def test_create_note_with_question_association(client):
    exam_id, question_ids = _completed_exam(client)
    response = client.post(f"/api/exams/{exam_id}/notes", json={
        "content": "Confused independent and mutually exclusive events.",
        "association": {"type": "question", "id": question_ids[1]},
    })
    assert response.status_code == 201
    # Stored with the question's stable id (as a string), not its position
    assert response.json()["association"] == {"type": "question", "id": str(question_ids[1])}


def _two_units(client):
    units = [t["unit"] for t in client.get("/api/exams/topics").json()["topics"]]
    if len(units) < 2:
        pytest.skip("question bank has fewer than two units")
    return units[0], units[1]


def test_create_note_with_topic_association(client):
    unit, _ = _two_units(client)
    exam_id, _ = _completed_exam(client, units=[unit])
    response = client.post(f"/api/exams/{exam_id}/notes", json={
        "content": "Mixing up joint and conditional frequencies.",
        "association": {"type": "topic", "id": unit},
    })
    assert response.status_code == 201
    assert response.json()["association"] == {"type": "topic", "id": unit}
    listed = client.get(f"/api/exams/{exam_id}/notes").json()["notes"]
    assert listed[0]["association"] == {"type": "topic", "id": unit}


def test_topic_association_accepts_numeric_unit(client):
    unit, _ = _two_units(client)
    if not unit.isdigit():
        pytest.skip("unit is not numeric")
    exam_id, _ = _completed_exam(client, units=[unit])
    response = client.post(f"/api/exams/{exam_id}/notes",
                           json={"content": "x", "association": {"type": "topic", "id": int(unit)}})
    assert response.status_code == 201
    assert response.json()["association"] == {"type": "topic", "id": unit}


def test_topic_not_in_exam_rejected(client):
    unit, other = _two_units(client)
    exam_id, _ = _completed_exam(client, units=[unit])
    response = client.post(f"/api/exams/{exam_id}/notes",
                           json={"content": "x", "association": {"type": "topic", "id": other}})
    assert response.status_code == 400
    assert "not part of this exam" in response.json()["detail"]


def test_change_association_between_topic_and_question(client):
    unit, _ = _two_units(client)
    exam_id, question_ids = _completed_exam(client, units=[unit])
    note = client.post(f"/api/exams/{exam_id}/notes", json={
        "content": "keep me", "association": {"type": "topic", "id": unit}}).json()
    url = f"/api/exams/{exam_id}/notes/{note['note_id']}"

    to_question = client.patch(url, json={"association": {"type": "question", "id": question_ids[0]}})
    assert to_question.json()["association"] == {"type": "question", "id": str(question_ids[0])}
    back_to_topic = client.patch(url, json={"association": {"type": "topic", "id": unit}})
    assert back_to_topic.json()["association"] == {"type": "topic", "id": unit}
    assert back_to_topic.json()["content"] == "keep me"


def test_list_notes_returns_multiple_in_creation_order(client):
    exam_id, _ = _completed_exam(client)
    for text in ["first", "second", "third"]:
        client.post(f"/api/exams/{exam_id}/notes", json={"content": text})

    response = client.get(f"/api/exams/{exam_id}/notes")

    assert response.status_code == 200
    assert [n["content"] for n in response.json()["notes"]] == ["first", "second", "third"]


def test_list_notes_empty(client):
    exam_id, _ = _completed_exam(client)
    assert client.get(f"/api/exams/{exam_id}/notes").json() == {"notes": []}


# --- Editing and association changes ---------------------------------------

def test_edit_note_content_keeps_association(client):
    exam_id, question_ids = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_id}/notes", json={
        "content": "old", "association": {"type": "question", "id": question_ids[0]}}).json()

    response = client.patch(f"/api/exams/{exam_id}/notes/{note['note_id']}", json={"content": "new"})

    assert response.status_code == 200
    updated = response.json()
    assert updated["content"] == "new"
    assert updated["association"] == {"type": "question", "id": str(question_ids[0])}
    assert updated["created_at"] == note["created_at"]
    assert updated["updated_at"] >= note["updated_at"]


def test_change_association_without_rewriting_note(client):
    exam_id, question_ids = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_id}/notes", json={"content": "keep me"}).json()
    url = f"/api/exams/{exam_id}/notes/{note['note_id']}"

    to_question = client.patch(url, json={"association": {"type": "question", "id": question_ids[2]}})
    assert to_question.json()["association"] == {"type": "question", "id": str(question_ids[2])}
    assert to_question.json()["content"] == "keep me"

    to_calibration = client.patch(url, json={"association": {"type": "calibration"}})
    assert to_calibration.json()["association"] == {"type": "calibration", "id": None}


def test_remove_association(client):
    exam_id, _ = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_id}/notes",
                       json={"content": "x", "association": {"type": "accuracy"}}).json()

    response = client.patch(f"/api/exams/{exam_id}/notes/{note['note_id']}", json={"association": None})

    assert response.json()["association"] == {"type": "general", "id": None}


def test_edit_persists(client):
    exam_id, _ = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_id}/notes", json={"content": "old"}).json()
    client.patch(f"/api/exams/{exam_id}/notes/{note['note_id']}",
                 json={"content": "new", "association": {"type": "accuracy"}})

    [stored] = client.get(f"/api/exams/{exam_id}/notes").json()["notes"]
    assert stored["content"] == "new"
    assert stored["association"]["type"] == "accuracy"


# --- Deletion ---------------------------------------------------------------

def test_delete_note(client):
    exam_id, _ = _completed_exam(client)
    keep = client.post(f"/api/exams/{exam_id}/notes", json={"content": "keep"}).json()
    drop = client.post(f"/api/exams/{exam_id}/notes", json={"content": "drop"}).json()

    response = client.delete(f"/api/exams/{exam_id}/notes/{drop['note_id']}")

    assert response.status_code == 204
    notes = client.get(f"/api/exams/{exam_id}/notes").json()["notes"]
    assert [n["note_id"] for n in notes] == [keep["note_id"]]


def test_delete_missing_note_404(client):
    exam_id, _ = _completed_exam(client)
    assert client.delete(f"/api/exams/{exam_id}/notes/nope").status_code == 404


# --- Invalid submissions ----------------------------------------------------

@pytest.mark.parametrize("content", ["", "   ", "\n\t "])
def test_empty_or_whitespace_note_rejected(client, content):
    exam_id, _ = _completed_exam(client)
    response = client.post(f"/api/exams/{exam_id}/notes", json={"content": content})
    assert response.status_code == 400
    assert client.get(f"/api/exams/{exam_id}/notes").json()["notes"] == []


def test_edit_to_empty_rejected(client):
    exam_id, _ = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_id}/notes", json={"content": "x"}).json()
    response = client.patch(f"/api/exams/{exam_id}/notes/{note['note_id']}", json={"content": "  "})
    assert response.status_code == 400


def test_edit_with_no_fields_rejected(client):
    exam_id, _ = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_id}/notes", json={"content": "x"}).json()
    assert client.patch(f"/api/exams/{exam_id}/notes/{note['note_id']}", json={}).status_code == 400


def test_overlong_note_rejected(client):
    exam_id, _ = _completed_exam(client)
    response = client.post(f"/api/exams/{exam_id}/notes", json={"content": "a" * 5001})
    assert response.status_code == 422


def test_unknown_association_type_rejected(client):
    exam_id, _ = _completed_exam(client)
    response = client.post(f"/api/exams/{exam_id}/notes",
                           json={"content": "x", "association": {"type": "chapter"}})
    assert response.status_code == 422


@pytest.mark.parametrize("assoc", [
    {"type": "question"},                   # missing id
    {"type": "question", "id": "abc"},      # not an id
    {"type": "question", "id": 999999},     # not in this exam
    {"type": "accuracy", "id": "1"},        # metric associations take no id
    {"type": "topic"},                      # topic needs its unit
    {"type": "topic", "id": "  "},          # blank unit
    {"type": "topic", "id": "no-such-unit"},  # not in this exam
])
def test_invalid_association_rejected(client, assoc):
    exam_id, _ = _completed_exam(client)
    response = client.post(f"/api/exams/{exam_id}/notes", json={"content": "x", "association": assoc})
    assert response.status_code == 400


def test_question_from_another_attempt_rejected(client):
    exam_a, _ = _completed_exam(client, num_questions=2)
    from app import db
    _, questions_b = _completed_exam(client, num_questions=2)
    only_in_b = [q for q in questions_b if q not in db.get_exam_meta(exam_a)["question_ids"]]
    if not only_in_b:
        pytest.skip("random draw put the same questions in both exams")

    response = client.post(f"/api/exams/{exam_a}/notes", json={
        "content": "x", "association": {"type": "question", "id": only_in_b[0]}})
    assert response.status_code == 400


def test_notes_on_unsubmitted_exam_rejected(client):
    exam_id = client.post("/api/exams/start", json={"num_questions": 2}).json()["exam_id"]
    assert client.post(f"/api/exams/{exam_id}/notes", json={"content": "x"}).status_code == 409
    assert client.get(f"/api/exams/{exam_id}/notes").status_code == 409


def test_notes_on_missing_exam_404(client):
    assert client.get("/api/exams/999999/notes").status_code == 404
    assert client.post("/api/exams/999999/notes", json={"content": "x"}).status_code == 404


def test_note_from_another_exam_not_editable(client):
    exam_a, _ = _completed_exam(client)
    exam_b, _ = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_a}/notes", json={"content": "a"}).json()

    assert client.patch(f"/api/exams/{exam_b}/notes/{note['note_id']}",
                        json={"content": "hijack"}).status_code == 404
    assert client.delete(f"/api/exams/{exam_b}/notes/{note['note_id']}").status_code == 404
    assert client.get(f"/api/exams/{exam_a}/notes").json()["notes"][0]["content"] == "a"


# --- Revisits, retakes, ownership, persistence -------------------------------

def test_notes_stay_with_their_attempt_on_retake(client):
    _login(client, "retake@example.com")
    first, _ = _completed_exam(client)
    client.post(f"/api/exams/{first}/notes", json={"content": "attempt one"})

    second, _ = _completed_exam(client)  # retake = new attempt
    client.post(f"/api/exams/{second}/notes", json={"content": "attempt two"})

    # Revisit the first attempt from history: only its own note comes back
    assert [n["content"] for n in client.get(f"/api/exams/{first}/notes").json()["notes"]] == ["attempt one"]
    assert [n["content"] for n in client.get(f"/api/exams/{second}/notes").json()["notes"]] == ["attempt two"]


def test_other_user_cannot_access_notes(client):
    _login(client, "owner@example.com")
    exam_id, _ = _completed_exam(client)
    note = client.post(f"/api/exams/{exam_id}/notes", json={"content": "private"}).json()

    client.cookies.clear()
    _login(client, "intruder@example.com")
    assert client.get(f"/api/exams/{exam_id}/notes").status_code == 404
    assert client.post(f"/api/exams/{exam_id}/notes", json={"content": "x"}).status_code == 404
    assert client.patch(f"/api/exams/{exam_id}/notes/{note['note_id']}",
                        json={"content": "x"}).status_code == 404
    assert client.delete(f"/api/exams/{exam_id}/notes/{note['note_id']}").status_code == 404

    client.cookies.clear()  # anonymous visitor
    assert client.get(f"/api/exams/{exam_id}/notes").status_code == 404


def test_notes_survive_restart(client):
    from app import db
    exam_id, _ = _completed_exam(client)
    client.post(f"/api/exams/{exam_id}/notes", json={"content": "durable"})

    db.init_db()  # what app startup does

    assert [n["content"] for n in client.get(f"/api/exams/{exam_id}/notes").json()["notes"]] == ["durable"]


def test_notes_do_not_change_results(client):
    exam_id, question_ids = _completed_exam(client)
    before = client.get(f"/api/exams/{exam_id}/results").json()
    client.post(f"/api/exams/{exam_id}/notes", json={
        "content": "x", "association": {"type": "question", "id": question_ids[0]}})
    assert client.get(f"/api/exams/{exam_id}/results").json() == before
