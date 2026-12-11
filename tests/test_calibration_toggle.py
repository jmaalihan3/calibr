"""
Tests for the calibration switch on practice exams.

An exam is generated with calibration on (the default) or off. Off means
questions only: no confidence ratings, no score or topic predictions, and no
calibration feedback. The choice is stored on the exam and fixed for it.

Tests:
- Generation stores the choice; the guided first practice must have it on
- Submissions must match the choice (ratings for every answer when on, none when off)
- Topic predictions and calibration notes are refused when off
- Results, history, statistics and trends report the choice
"""

import os

import pytest
from fastapi.testclient import TestClient

TEST_DB = "test_calibration_toggle.db"


@pytest.fixture
def client(monkeypatch):
    """FastAPI test client backed by a fresh SQLite database, study off."""
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

    from app import db, study
    original_path, original_url = db.DATABASE_PATH, db.DATABASE_URL
    db.DATABASE_PATH = TEST_DB
    db.DATABASE_URL = None

    from app.main import app
    db.init_db()

    from app.auth import _rate_limit_store
    _rate_limit_store.clear()

    monkeypatch.setattr(study, "is_enabled", lambda: False)
    yield TestClient(app)

    db.DATABASE_PATH, db.DATABASE_URL = original_path, original_url
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)


def _login(client, email="learner@example.com"):
    client.post("/api/auth/register", json={"email": email, "password": "TestPass123!"})
    response = client.post("/api/auth/login", json={"email": email, "password": "TestPass123!"})
    assert response.status_code == 200


def _start(client, calibration=True, num_questions=3, **extra):
    response = client.post("/api/exams/start", json={
        "num_questions": num_questions, "calibration": calibration, **extra,
    })
    assert response.status_code == 200, response.text
    return response.json()


def _answers(exam):
    return {str(q["id"]): 0 for q in exam["questions"]}


def _submit_on(client, exam, confidence=60, predicted_score=1):
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={
        "answers": _answers(exam),
        "confidence": {str(q["id"]): confidence for q in exam["questions"]},
        "predicted_score": predicted_score,
    })
    assert response.status_code == 200, response.text
    return response.json()


def _submit_off(client, exam):
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={"answers": _answers(exam)})
    assert response.status_code == 200, response.text
    return response.json()


def _stored_flag(exam_id):
    from app import db
    with db.get_db() as conn:
        return conn.execute("SELECT calibration_enabled FROM exams WHERE id = ?", (exam_id,)).fetchone()[0]


# --- Generation -------------------------------------------------------------

def test_calibration_defaults_to_on(client):
    response = client.post("/api/exams/start", json={"num_questions": 2})
    assert response.json()["calibration_enabled"] is True
    assert _stored_flag(response.json()["exam_id"]) == 1


def test_calibration_off_is_stored(client):
    exam = _start(client, calibration=False)
    assert exam["calibration_enabled"] is False
    assert _stored_flag(exam["exam_id"]) == 0


def test_guided_practice_cannot_turn_calibration_off(client):
    _login(client)
    response = client.post("/api/exams/start", json={"num_questions": 3, "guided": True, "calibration": False})
    assert response.status_code == 400
    assert "guided" in response.json()["detail"]


def test_migration_marks_existing_exams_as_calibrated(client):
    """Exams created before the column existed were all taken with calibration."""
    from app import db
    with db.get_db() as conn:
        conn.execute("INSERT INTO exams (question_ids) VALUES ('[1]')")
        exam_id = conn.execute("SELECT max(id) FROM exams").fetchone()[0]
    assert _stored_flag(exam_id) == 1
    assert db.get_exam_meta(exam_id)["calibration_enabled"] is True


# --- Submission rules -------------------------------------------------------

def test_calibration_on_requires_a_rating_for_every_answer(client):
    exam = _start(client)
    first, *rest = [str(q["id"]) for q in exam["questions"]]
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={
        "answers": _answers(exam),
        "confidence": {first: 70},  # the others are missing
    })
    assert response.status_code == 400
    assert "confidence" in response.json()["detail"]
    # Nothing was recorded: the exam can still be submitted properly
    assert _submit_on(client, exam)["score"] is not None


@pytest.mark.parametrize("bad", [-1, 101])
def test_calibration_on_ratings_must_be_0_to_100(client, bad):
    exam = _start(client)
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={
        "answers": _answers(exam),
        "confidence": {str(q["id"]): bad for q in exam["questions"]},
    })
    assert response.status_code == 400


def test_calibration_on_without_any_ratings_is_rejected(client):
    exam = _start(client)
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={"answers": _answers(exam)})
    assert response.status_code == 400


def test_calibration_off_rejects_ratings(client):
    exam = _start(client, calibration=False)
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={
        "answers": _answers(exam),
        "confidence": {str(exam["questions"][0]["id"]): 50},
    })
    assert response.status_code == 400
    assert "calibration off" in response.json()["detail"]


def test_calibration_off_rejects_a_score_prediction(client):
    exam = _start(client, calibration=False)
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={
        "answers": _answers(exam), "predicted_score": 1,
    })
    assert response.status_code == 400


def test_calibration_off_accepts_an_empty_confidence_map(client):
    exam = _start(client, calibration=False)
    response = client.post(f"/api/exams/{exam['exam_id']}/submit", json={
        "answers": _answers(exam), "confidence": {},
    })
    assert response.status_code == 200


def test_calibration_off_rejects_topic_predictions(client):
    exam = _start(client, calibration=False)
    unit = exam["questions"][0]["unit"]
    response = client.post(f"/api/exams/{exam['exam_id']}/topic-predictions",
                           json={"predictions": {unit: 1}})
    assert response.status_code == 400
    assert "calibration off" in response.json()["detail"]


# --- Results ----------------------------------------------------------------

def test_results_with_calibration_off_have_no_calibration_figures(client):
    exam = _start(client, calibration=False)
    submitted = _submit_off(client, exam)
    stored = client.get(f"/api/exams/{exam['exam_id']}/results").json()

    for body in (submitted, stored):
        assert body["calibration_enabled"] is False
        assert body["score"] is not None
        assert body["brier_score"] is None
        assert body["bias_score"] is None
        assert body["average_confidence"] is None
        assert body["predicted_score"] is None
        assert body["topic_predictions"] == []
        assert all(r["confidence"] is None and r["calibrated"] is None for r in body["results"])


def test_results_with_calibration_on_report_it(client):
    exam = _start(client)
    submitted = _submit_on(client, exam)
    assert submitted["calibration_enabled"] is True
    assert submitted["brier_score"] is not None
    assert client.get(f"/api/exams/{exam['exam_id']}/results").json()["calibration_enabled"] is True


# --- Notes ------------------------------------------------------------------

def test_calibration_note_refused_when_calibration_was_off(client):
    exam = _start(client, calibration=False)
    _submit_off(client, exam)
    url = f"/api/exams/{exam['exam_id']}/notes"

    refused = client.post(url, json={"content": "x", "association": {"type": "calibration"}})
    assert refused.status_code == 400
    # Other associations still work
    assert client.post(url, json={"content": "x", "association": {"type": "accuracy"}}).status_code == 201

    # Moving a note onto calibration is refused too
    note = client.post(url, json={"content": "y"}).json()
    moved = client.patch(f"{url}/{note['note_id']}", json={"association": {"type": "calibration"}})
    assert moved.status_code == 400


# --- Progress tracking ------------------------------------------------------

def test_history_labels_each_exam(client):
    _login(client)
    on = _start(client)
    _submit_on(client, on)
    off = _start(client, calibration=False)
    _submit_off(client, off)

    exams = {e["id"]: e for e in client.get("/api/exams/history").json()["exams"]}
    assert exams[on["exam_id"]]["calibration_enabled"] is True
    assert exams[off["exam_id"]]["calibration_enabled"] is False


def test_trends_keep_one_numbering_with_gaps_for_calibration_off(client):
    _login(client)
    first = _start(client)
    _submit_on(client, first)
    second = _start(client, calibration=False)
    _submit_off(client, second)
    third = _start(client)
    _submit_on(client, third)

    trends = client.get("/api/exams/trends").json()["trends"]
    assert [t["exam_number"] for t in trends] == [1, 2, 3]
    assert [t["calibration_enabled"] for t in trends] == [True, False, True]

    gap = trends[1]
    assert gap["accuracy"] is not None
    assert gap["average_confidence"] is None
    assert gap["brier_score"] is None
    assert gap["bias_score"] is None
    assert gap["predicted_score"] is None
    assert all(trends[i]["brier_score"] is not None for i in (0, 2))


def test_statistics_count_calibrated_exams_separately(client):
    _login(client)
    on = _start(client, num_questions=2)
    _submit_on(client, on, confidence=100)
    off = _start(client, calibration=False, num_questions=2)
    _submit_off(client, off)

    stats = client.get("/api/exams/statistics").json()
    assert stats["total_exams"] == 2
    assert stats["calibrated_exams"] == 1
    assert stats["total_questions"] == 4  # accuracy covers both exams
    assert stats["average_confidence"] == 100.0  # from the calibrated exam only


def test_statistics_with_no_exams_report_zero_calibrated(client):
    _login(client)
    assert client.get("/api/exams/statistics").json()["calibrated_exams"] == 0
