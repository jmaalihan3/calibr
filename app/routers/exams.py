"""
Exam API endpoints.

REST API for exam operations:
- GET /api/exams/topics: List topics (units) questions can be drawn from
- POST /api/exams/start: Create new exam (anonymous or authenticated)
- POST /api/exams/{exam_id}/topic-predictions: Predict correct answers per topic (before answering)
- POST /api/exams/{exam_id}/submit: Submit answers
- GET /api/exams/{exam_id}/results: Retrieve results
- GET /api/exams/history: Get user's exam history (authenticated)
- GET /api/exams/statistics: Get user's statistics (authenticated)
- GET/POST /api/exams/{exam_id}/notes: List / add notes on a completed exam
- PATCH/DELETE /api/exams/{exam_id}/notes/{note_id}: Edit / delete a note

Design: Thin controller layer, delegates to services.py
"""

from fastapi import APIRouter, HTTPException, Depends, Response
from pydantic import BaseModel, Field
from typing import Annotated, Dict, List, Literal, Optional, Union
from app import services, study
from app.services import (
    AssessmentAccessError,
    AssessmentResultsHiddenError,
    CalibrationMismatchError,
    ExamAlreadyCompletedError,
    IncompleteAssessmentError,
    ExamNotCompletedError,
    InvalidNoteError,
    InvalidPredictionError,
    InvalidTopicPredictionError,
    InvalidTopicsError,
)
from app.auth import get_current_user, get_current_user_optional
from app.study import ConsentRequiredError, OnboardingIncompleteError


router = APIRouter(prefix="/api/exams", tags=["exams"])

# Maximum number of questions a student can request for one exam
MAX_QUESTIONS_PER_EXAM = 20


class StartExamRequest(BaseModel):
    """
    Request model for starting a new exam.
    
    Fields:
        num_questions: Number of questions to include (default 5, 1-20)
        units: Optional list of units (topics) to draw from, e.g. ["1", "6"].
               Omitted/null means all units.
        guided: True for the guided first practice (onboarding tour). Stored so
                History can label the attempt; scoring is unchanged.
        calibration: False for questions only: no confidence ratings, no score
                or topic predictions, no calibration feedback. Defaults to on;
                the guided first practice must have it on.
    """
    num_questions: int = Field(5, ge=1, le=MAX_QUESTIONS_PER_EXAM)
    units: Optional[List[str]] = Field(None, max_length=50)
    guided: bool = False
    calibration: bool = True


@router.get("/topics")
async def get_topics():
    """
    List the topics (units) exam questions can be drawn from.
    
    Response:
        {
            "topics": [
                {"unit": "1", "unit_name": "Analyzing Categorical Data", "count": 20},
                {"unit": "6", "unit_name": "Study Design", "count": 20}
            ]
        }
    """
    try:
        return services.get_topics()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load topics: {str(e)}")


class SubmitExamRequest(BaseModel):
    """
    Request model for submitting exam answers.
    
    Fields:
        answers: Dictionary mapping question_id (as string) to answer index
                 Example: {"5": 1, "7": 2, "3": 0}
        confidence: Dictionary mapping question_id (as string) to a 0-100
                    confidence rating. Required for every answer when the exam
                    has calibration on; must be omitted (or empty) when it is off.
                    Example: {"5": 80, "7": 40, "3": 95}
        predicted_score: Optional exam-level prediction of how many questions
                         the student answered correctly (0..total questions).
                         Not allowed when the exam has calibration off.
    
    Note: JSON object keys are always strings, converted to int in services layer
    """
    answers: Dict[str, int]
    confidence: Dict[str, int] = None
    predicted_score: Optional[int] = Field(None, ge=0)


@router.post("/start")
async def start_exam(
    request: StartExamRequest = StartExamRequest(),
    user: Optional[Dict] = Depends(get_current_user_optional)
):
    """
    Start a new exam with random questions.
    
    Authentication: Optional
    - If authenticated, exam is linked to user for history tracking
    - If anonymous, exam works but won't appear in history
    
    Request body:
        {
            "num_questions": 5,      // optional, 1-20, defaults to 5
            "units": ["1", "6"],     // optional, defaults to all units
            "guided": false,         // optional, true for the guided first practice
            "calibration": true      // optional, false for questions only
        }
    
    Response:
        {
            "exam_id": 123,
            "calibration_enabled": true,
            "questions": [
                {
                    "id": 5,
                    "question_text": "What is 2 + 2?",
                    "options": ["3", "4", "5", "6"]
                },
                ...
            ]
        }
    
    Status codes:
        200: Success
        400: No topics selected, or an unknown topic, or calibration off for
             the guided first practice
        401: The study is running and the visitor isn't signed in
        403: The study is running and this participant hasn't agreed to the
             current participant information or submitted the background
             survey (study.py)
        500: Server error (database issues, etc.)
    
    Note: Questions do not include correct answers (security)
    """
    try:
        # Extract user_id if authenticated
        user_id = user["id"] if user else None
        
        # While the study is running, assessments are research data and come
        # after the onboarding stages
        if study.is_enabled() and not user_id:
            raise HTTPException(status_code=401, detail="Sign in to take part in the study")
        study.require_ready_for_assessment(user_id)
        
        result = services.start_exam(
            num_questions=request.num_questions,
            user_id=user_id,
            units=request.units,
            guided=request.guided,
            calibration=request.calibration
        )
        return result
    except (InvalidTopicsError, CalibrationMismatchError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (ConsentRequiredError, OnboardingIncompleteError) as e:
        raise HTTPException(status_code=403, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start exam: {str(e)}")


class TopicPredictionsRequest(BaseModel):
    """
    Request model for topic-level predictions, made before answering.
    
    Fields:
        predictions: Dictionary mapping unit (as string) to the number of that
                     unit's questions the student predicts they will get right
                     Example: {"1": 2, "6": 3}
    """
    predictions: Dict[str, Annotated[int, Field(ge=0)]] = Field(..., max_length=50)


@router.post("/{exam_id}/topic-predictions")
async def save_topic_predictions(exam_id: int, request: TopicPredictionsRequest):
    """
    Record how many questions the student predicts they will get right in each
    topic (unit) of the exam. Must be called before the exam is submitted;
    calling it again before submission replaces the earlier predictions.
    
    Request body:
        {
            "predictions": {"1": 2, "6": 3}  // unit: predicted number correct
        }
    
    Response:
        {
            "exam_id": 123,
            "topic_predictions": [
                {"unit": "1", "unit_name": "Analyzing Categorical Data", "total": 3, "predicted": 2},
                {"unit": "6", "unit_name": "Study Design", "total": 4, "predicted": 3}
            ]
        }
    
    Status codes:
        200: Success
        400: Unit not in this exam, or prediction above that unit's question
             count, or the exam was started with calibration off
        404: Exam not found
        409: Exam already submitted
        422: Negative prediction / malformed body
    """
    try:
        return services.save_topic_predictions(exam_id, request.predictions)
    except ExamAlreadyCompletedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except (InvalidTopicPredictionError, CalibrationMismatchError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save topic predictions: {str(e)}")


@router.post("/{exam_id}/submit")
async def submit_exam(
    exam_id: int,
    request: SubmitExamRequest,
    user: Optional[Dict] = Depends(get_current_user_optional)
):
    """
    Submit exam answers and get results.
    
    Path parameters:
        exam_id: The exam instance ID
    
    Request body:
        {
            "answers": {
                "5": 1,  // question_id: answer_index
                "7": 2,
                "3": 0
            },
            "confidence": {
                "5": 80,  // question_id: confidence 0-100 (omit if calibration is off)
                "7": 40,
                "3": 95
            },
            "predicted_score": 4  // optional: predicted number correct (omit if calibration is off)
        }
    
    Response:
        {
            "score": 3,
            "total": 5,
            "percentage": 60.0,
            "calibration_enabled": true,
            "brier_score": 0.4,
            "predicted_score": 4,
            "predicted_percentage": 80.0,
            "prediction_error": 1,  // predicted - actual
            "results": [
                {
                    "question_id": 5,
                    "question_text": "What is 2 + 2?",
                    "options": ["3", "4", "5", "6"],
                    "user_answer": 1,
                    "correct_answer": 1,
                    "is_correct": true,
                    "confidence": 80,
                    "calibrated": true
                },
                ...
            ]
        }
    
    A study assessment (the pre-test) answers 200 with a confirmation only:
        {"exam_id": 123, "assessment": "pretest", "submitted": true}
    
    Status codes:
        200: Success
        404: Exam not found
        400: Invalid request data (e.g. predicted_score > total questions), a
             study assessment without an answer and confidence for every question,
             or a submission that doesn't match the exam's calibration setting
             (a missing rating with calibration on; ratings or a prediction with it off)
        403: A study assessment submitted by someone other than its participant
        409: A study assessment that has already been submitted
        500: Server error
    """
    try:
        result = services.submit_exam(
            exam_id, request.answers, request.confidence, request.predicted_score,
            user_id=user["id"] if user else None
        )
        return result
    except (InvalidPredictionError, IncompleteAssessmentError, CalibrationMismatchError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except AssessmentAccessError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ExamAlreadyCompletedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit exam: {str(e)}")


@router.get("/{exam_id}/results")
async def get_results(exam_id: int):
    """
    Retrieve results for a completed exam.
    
    Path parameters:
        exam_id: The exam instance ID
    
    Response:
        {
            "score": 3,
            "total": 5,
            "percentage": 60.0,
            "results": [...],
            "completed_at": "2026-10-21T04:22:00"
        }
    
    Status codes:
        200: Success
        403: A study assessment (the pre-test), whose results are never shown
        404: Exam not found
        500: Server error
    
    Use case: Allows users to review results after submission
    """
    try:
        result = services.get_exam_results(exam_id)
        return result
    except AssessmentResultsHiddenError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve results: {str(e)}")


@router.get("/history")
async def get_exam_history(
    limit: int = 50,
    offset: int = 0,
    user: Dict = Depends(get_current_user)
):
    """
    Get exam history for authenticated user.
    
    Authentication: Required
    
    Query parameters:
        limit: Maximum number of exams to return (default 50, max 100)
        offset: Number of exams to skip for pagination (default 0)
    
    Response:
        {
            "exams": [
                {
                    "id": 123,
                    "created_at": "2026-11-09T17:30:00",
                    "completed_at": "2026-11-09T17:35:00",
                    "score": 4,
                    "total_questions": 5,
                    "percentage": 80.0
                },
                ...
            ],
            "total": 15,
            "limit": 50,
            "offset": 0
        }
    
    Status codes:
        200: Success
        401: Not authenticated
        500: Server error
    
    Note: Ordered by created_at DESC (newest first)
    """
    try:
        # Limit max to 100 for performance
        if limit > 100:
            limit = 100
        
        result = services.get_user_exam_history(
            user_id=user["id"],
            limit=limit,
            offset=offset
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve exam history: {str(e)}")


@router.get("/statistics")
async def get_statistics(user: Dict = Depends(get_current_user)):
    """
    Get overall statistics for authenticated user.
    
    Authentication: Required
    
    Response:
        {
            "total_exams": 10,
            "total_questions": 50,
            "correct_answers": 42,
            "accuracy": 84.0,
            "average_confidence": 75.5,
            "average_brier_score": 0.123,
            "average_bias_score": -0.045,
            "calibrated_exams": 8  // exams with confidence ratings (calibration on)
        }
    
    Status codes:
        200: Success
        401: Not authenticated
        500: Server error
    
    Note: Only includes completed exams
    """
    try:
        result = services.get_user_statistics(user_id=user["id"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve statistics: {str(e)}")


@router.get("/trends")
async def get_exam_trends(user: Dict = Depends(get_current_user)):
    """
    Get time-series statistics for longitudinal tracking.
    
    Authentication: Required
    
    Response:
        {
            "trends": [
                {
                    "exam_id": 123,
                    "completed_at": "2026-11-09T17:30:00",
                    "exam_number": 1,
                    "accuracy": 80.0,
                    "average_confidence": 75.5,
                    "brier_score": 0.123,
                    "bias_score": -0.045,
                    "total_questions": 5,
                    "calibration_enabled": true  // false: confidence/Brier/bias are null
                },
                ...
            ]
        }
    
    Status codes:
        200: Success
        401: Not authenticated
        500: Server error
    
    Note: Ordered chronologically by completion date
    Used for: Longitudinal tracking charts showing trends over time
    """
    try:
        result = services.get_user_exam_trends(user_id=user["id"])
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve exam trends: {str(e)}")


# ============================================================================
# Assessment Notes
# ============================================================================

class NoteAssociation(BaseModel):
    """
    What a note is about. At most one per note.
    
    Fields:
        type: "general" (default), "accuracy", "calibration", "topic", or "question"
        id: For "topic", the unit (e.g. "6"); for "question", the question's id from
            the results payload; null otherwise
    """
    type: Literal["general", "accuracy", "calibration", "topic", "question"] = "general"
    id: Optional[Union[int, str]] = None


class CreateNoteRequest(BaseModel):
    """
    Request model for adding a note.
    
    Example: {"content": "I mixed up independent and mutually exclusive events.",
              "association": {"type": "question", "id": "42"}}
    """
    content: str = Field(..., max_length=services.MAX_NOTE_LENGTH)
    association: Optional[NoteAssociation] = None


class UpdateNoteRequest(BaseModel):
    """
    Request model for editing a note. Send only the fields to change;
    association null (or {"type": "general"}) removes the association.
    """
    content: Optional[str] = Field(None, max_length=services.MAX_NOTE_LENGTH)
    association: Optional[NoteAssociation] = None


def _user_id(user: Optional[Dict]) -> Optional[str]:
    return user["id"] if user else None


def _note_errors(action: str, fn):
    """Run a note service call, mapping its errors to HTTP status codes."""
    try:
        return fn()
    except InvalidNoteError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ExamNotCompletedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:  # exam or note not found (NoteNotFoundError is a ValueError)
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to {action}: {str(e)}")


@router.get("/{exam_id}/notes")
async def list_notes(exam_id: int, user: Optional[Dict] = Depends(get_current_user_optional)):
    """
    List the notes saved on a completed exam attempt, oldest first.
    
    Authentication: Optional. An exam linked to a user is only visible to that
    user (others get 404); anonymous exams are open to anyone with the id, like
    GET /api/exams/{exam_id}/results.
    
    Response:
        {"notes": [{"note_id", "assessment_attempt_id", "content",
                    "association": {"type", "id"}, "created_at", "updated_at"}, ...]}
    
    Status codes: 200, 404 (exam not found), 409 (exam not submitted)
    """
    return _note_errors("load notes", lambda: services.list_notes(exam_id, _user_id(user)))


@router.post("/{exam_id}/notes", status_code=201)
async def create_note(exam_id: int, request: CreateNoteRequest,
                      user: Optional[Dict] = Depends(get_current_user_optional)):
    """
    Add a note to a completed exam attempt. The association is optional.
    
    Status codes: 201, 400 (empty note / question not in this exam),
                  404, 409 (exam not submitted), 422 (malformed body)
    """
    association = request.association.model_dump() if request.association else None
    return _note_errors("save note", lambda: services.create_note(
        exam_id, request.content, association, _user_id(user)))


@router.patch("/{exam_id}/notes/{note_id}")
async def update_note(exam_id: int, note_id: str, request: UpdateNoteRequest,
                      user: Optional[Dict] = Depends(get_current_user_optional)):
    """
    Edit a note's text and/or association.
    
    Status codes: 200, 400 (nothing to change / empty note / bad association),
                  404 (exam or note not found), 409, 422
    """
    changes = {}
    if "content" in request.model_fields_set:
        changes["content"] = request.content
    if "association" in request.model_fields_set:
        changes["association"] = request.association.model_dump() if request.association else None
    return _note_errors("update note", lambda: services.update_note(
        exam_id, note_id, changes, _user_id(user)))


@router.delete("/{exam_id}/notes/{note_id}", status_code=204)
async def delete_note(exam_id: int, note_id: str,
                      user: Optional[Dict] = Depends(get_current_user_optional)):
    """
    Delete a note.
    
    Status codes: 204, 404 (exam or note not found), 409
    """
    _note_errors("delete note", lambda: services.delete_note(exam_id, note_id, _user_id(user)))
    return Response(status_code=204)
