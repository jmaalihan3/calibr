"""
Integration tests for API endpoints.

Tests:
- POST /api/exams/start
- POST /api/exams/{exam_id}/submit
- GET /api/exams/{exam_id}/results
- Error handling and status codes

Uses FastAPI TestClient for integration testing.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app


@pytest.fixture
def client():
    """
    Fixture providing FastAPI test client.
    """
    return TestClient(app)


@pytest.fixture
def mock_services():
    """
    Fixture to mock services layer for API tests.
    """
    with patch('app.routers.exams.services') as mock:
        yield mock


def test_start_exam_success(client, mock_services):
    """
    Test POST /api/exams/start returns exam data.
    """
    # Setup mock
    mock_services.start_exam.return_value = {
        "exam_id": 123,
        "questions": [
            {
                "id": 1,
                "question_text": "What is 2 + 2?",
                "options": ["3", "4", "5", "6"]
            }
        ]
    }
    
    # Make request
    response = client.post("/api/exams/start", json={"num_questions": 5})
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data['exam_id'] == 123
    assert len(data['questions']) == 1
    
    # Verify service was called
    mock_services.start_exam.assert_called_once_with(num_questions=5, user_id=None, units=None, guided=False, calibration=True)


def test_start_exam_default_questions(client, mock_services):
    """
    Test POST /api/exams/start with default question count.
    """
    # Setup mock
    mock_services.start_exam.return_value = {
        "exam_id": 123,
        "questions": []
    }
    
    # Make request without body (use defaults)
    response = client.post("/api/exams/start")
    
    # Verify response
    assert response.status_code == 200
    
    # Verify default count of 5 was used
    mock_services.start_exam.assert_called_once_with(num_questions=5, user_id=None, units=None, guided=False, calibration=True)


def test_start_exam_max_questions(client, mock_services):
    """
    Test POST /api/exams/start accepts the maximum of 20 questions.
    """
    mock_services.start_exam.return_value = {"exam_id": 123, "questions": []}

    response = client.post("/api/exams/start", json={"num_questions": 20})

    assert response.status_code == 200
    mock_services.start_exam.assert_called_once_with(num_questions=20, user_id=None, units=None, guided=False, calibration=True)


@pytest.mark.parametrize("num_questions", [0, -1, 21, 100])
def test_start_exam_question_count_out_of_range(client, mock_services, num_questions):
    """
    Test POST /api/exams/start rejects question counts outside 1-20.
    """
    response = client.post("/api/exams/start", json={"num_questions": num_questions})

    assert response.status_code == 422
    mock_services.start_exam.assert_not_called()


def test_start_exam_error(client, mock_services):
    """
    Test POST /api/exams/start handles service errors.
    """
    # Setup mock to raise exception
    mock_services.start_exam.side_effect = Exception("Database error")
    
    # Make request
    response = client.post("/api/exams/start", json={"num_questions": 5})
    
    # Verify error response
    assert response.status_code == 500
    assert "Failed to start exam" in response.json()['detail']


def test_submit_exam_success(client, mock_services):
    """
    Test POST /api/exams/{exam_id}/submit returns results.
    """
    # Setup mock
    mock_services.submit_exam.return_value = {
        "score": 3,
        "total": 5,
        "percentage": 60.0,
        "results": [
            {
                "question_id": 1,
                "question_text": "What is 2 + 2?",
                "options": ["3", "4", "5", "6"],
                "user_answer": 1,
                "correct_answer": 1,
                "is_correct": True
            }
        ]
    }
    
    # Make request
    answers = {"1": 1, "2": 0, "3": 2}
    response = client.post("/api/exams/123/submit", json={"answers": answers})
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data['score'] == 3
    assert data['total'] == 5
    assert data['percentage'] == 60.0
    
    # Verify service was called
    mock_services.submit_exam.assert_called_once_with(123, answers, None, None, user_id=None)


def test_submit_exam_with_prediction(client, mock_services):
    """
    Test POST /api/exams/{exam_id}/submit passes predicted_score to services.
    """
    mock_services.submit_exam.return_value = {"score": 1, "total": 2, "percentage": 50.0,
                                              "predicted_score": 2, "results": []}
    answers = {"1": 1, "2": 0}
    response = client.post("/api/exams/123/submit",
                           json={"answers": answers, "predicted_score": 2})

    assert response.status_code == 200
    assert response.json()['predicted_score'] == 2
    mock_services.submit_exam.assert_called_once_with(123, answers, None, 2, user_id=None)


def test_submit_exam_negative_prediction_rejected(client, mock_services):
    """
    Test negative predicted_score fails request validation.
    """
    response = client.post("/api/exams/123/submit",
                           json={"answers": {"1": 0}, "predicted_score": -1})

    assert response.status_code == 422
    mock_services.submit_exam.assert_not_called()


def test_submit_exam_prediction_out_of_range(client, mock_services):
    """
    Test predicted_score above total questions returns 400.
    """
    from app.services import InvalidPredictionError
    mock_services.submit_exam.side_effect = InvalidPredictionError("predicted_score must be between 0 and 1")

    response = client.post("/api/exams/123/submit",
                           json={"answers": {"1": 0}, "predicted_score": 5})

    assert response.status_code == 400
    assert "predicted_score" in response.json()['detail']


def test_submit_exam_not_found(client, mock_services):
    """
    Test POST /api/exams/{exam_id}/submit handles exam not found.
    """
    # Setup mock to raise ValueError
    mock_services.submit_exam.side_effect = ValueError("Exam 999 not found")
    
    # Make request
    response = client.post("/api/exams/999/submit", json={"answers": {"1": 0}})
    
    # Verify 404 response
    assert response.status_code == 404
    assert "not found" in response.json()['detail']


def test_submit_exam_server_error(client, mock_services):
    """
    Test POST /api/exams/{exam_id}/submit handles server errors.
    """
    # Setup mock to raise generic exception
    mock_services.submit_exam.side_effect = Exception("Database error")
    
    # Make request
    response = client.post("/api/exams/123/submit", json={"answers": {"1": 0}})
    
    # Verify 500 response
    assert response.status_code == 500
    assert "Failed to submit exam" in response.json()['detail']


def test_get_results_success(client, mock_services):
    """
    Test GET /api/exams/{exam_id}/results returns results.
    """
    # Setup mock
    mock_services.get_exam_results.return_value = {
        "score": 5,
        "total": 5,
        "percentage": 100.0,
        "results": [],
        "completed_at": "2026-10-21T04:22:00"
    }
    
    # Make request
    response = client.get("/api/exams/123/results")
    
    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert data['score'] == 5
    assert data['completed_at'] == "2026-10-21T04:22:00"
    
    # Verify service was called
    mock_services.get_exam_results.assert_called_once_with(123)


def test_get_results_not_found(client, mock_services):
    """
    Test GET /api/exams/{exam_id}/results handles exam not found.
    """
    # Setup mock to raise ValueError
    mock_services.get_exam_results.side_effect = ValueError("Exam 999 not found")
    
    # Make request
    response = client.get("/api/exams/999/results")
    
    # Verify 404 response
    assert response.status_code == 404
    assert "not found" in response.json()['detail']


def test_get_results_server_error(client, mock_services):
    """
    Test GET /api/exams/{exam_id}/results handles server errors.
    """
    # Setup mock to raise generic exception
    mock_services.get_exam_results.side_effect = Exception("Database error")
    
    # Make request
    response = client.get("/api/exams/123/results")
    
    # Verify 500 response
    assert response.status_code == 500
    assert "Failed to retrieve results" in response.json()['detail']


def test_health_check(client):
    """
    Test GET /api/health endpoint.
    """
    response = client.get("/api/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'ok'


def test_cors_headers(client):
    """
    Test CORS headers are set correctly.
    
    Note: This is a basic check. Full CORS testing would require
    testing OPTIONS requests and various origins.
    """
    response = client.get("/api/health")
    
    # CORS middleware should set these headers
    # (exact headers depend on request origin)
    assert response.status_code == 200


def test_get_topics(client, mock_services):
    """
    Test GET /api/exams/topics returns the available topics.
    """
    topics = [
        {"unit": "1", "unit_name": "Analyzing Categorical Data", "count": 20},
        {"unit": "6", "unit_name": "Study Design", "count": 20},
    ]
    mock_services.get_topics.return_value = {"topics": topics}

    response = client.get("/api/exams/topics")

    assert response.status_code == 200
    assert response.json() == {"topics": topics}


def test_start_exam_with_units(client, mock_services):
    """
    Test POST /api/exams/start passes the selected units to the service.
    """
    mock_services.start_exam.return_value = {"exam_id": 123, "questions": []}

    response = client.post("/api/exams/start", json={"num_questions": 5, "units": ["6"]})

    assert response.status_code == 200
    mock_services.start_exam.assert_called_once_with(num_questions=5, user_id=None, units=["6"], guided=False, calibration=True)


def test_start_exam_invalid_topics(client, mock_services):
    """
    Test POST /api/exams/start returns 400 for empty or unknown topics.
    """
    from app.services import InvalidTopicsError
    mock_services.start_exam.side_effect = InvalidTopicsError("Select at least one topic")

    response = client.post("/api/exams/start", json={"num_questions": 5, "units": []})

    assert response.status_code == 400
    assert response.json()["detail"] == "Select at least one topic"


# ============================================================================
# Topic-level predictions
# ============================================================================

def test_save_topic_predictions_success(client, mock_services):
    mock_services.save_topic_predictions.return_value = {"exam_id": 123, "topic_predictions": []}

    response = client.post("/api/exams/123/topic-predictions",
                           json={"predictions": {"1": 2, "6": 0}})

    assert response.status_code == 200
    mock_services.save_topic_predictions.assert_called_once_with(123, {"1": 2, "6": 0})


def test_save_topic_predictions_negative_rejected(client, mock_services):
    response = client.post("/api/exams/123/topic-predictions",
                           json={"predictions": {"1": -1}})

    assert response.status_code == 422
    mock_services.save_topic_predictions.assert_not_called()


def test_save_topic_predictions_invalid(client, mock_services):
    from app.services import InvalidTopicPredictionError
    mock_services.save_topic_predictions.side_effect = InvalidTopicPredictionError(
        "Prediction for unit 1 must be between 0 and 2")

    response = client.post("/api/exams/123/topic-predictions",
                           json={"predictions": {"1": 5}})

    assert response.status_code == 400
    assert "unit 1" in response.json()["detail"]


def test_save_topic_predictions_not_found(client, mock_services):
    mock_services.save_topic_predictions.side_effect = ValueError("Exam 999 not found")

    response = client.post("/api/exams/999/topic-predictions",
                           json={"predictions": {"1": 1}})

    assert response.status_code == 404


def test_save_topic_predictions_after_submission(client, mock_services):
    from app.services import ExamAlreadyCompletedError
    mock_services.save_topic_predictions.side_effect = ExamAlreadyCompletedError("already submitted")

    response = client.post("/api/exams/123/topic-predictions",
                           json={"predictions": {"1": 1}})

    assert response.status_code == 409
