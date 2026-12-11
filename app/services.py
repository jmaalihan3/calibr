"""
Business logic layer for exam management.

This module sits between the API layer (routers) and database layer (db.py).
It handles:
- Exam generation and initialization
- Answer validation and scoring
- Result formatting for frontend display

Design principle: Keep routers thin, business logic here.
"""

from typing import Dict, List, Optional
from app import db


class InvalidPredictionError(ValueError):
    """Raised when an exam-level predicted score is outside 0..total questions."""


class InvalidTopicsError(ValueError):
    """Raised when an exam is requested with no topics or unknown topics."""


class InvalidTopicPredictionError(ValueError):
    """Raised when topic predictions name a unit not in the exam or exceed its question count."""


class IncompleteAssessmentError(ValueError):
    """A study assessment was submitted without an answer and confidence rating for every question."""


class AssessmentAccessError(PermissionError):
    """A study assessment was submitted by someone other than the participant it belongs to."""


class AssessmentResultsHiddenError(PermissionError):
    """Results were requested for a study assessment, which participants never see."""


class CalibrationMismatchError(ValueError):
    """
    A request doesn't match the exam's calibration setting: confidence ratings or
    predictions for an exam with calibration off, a rating missing (or outside
    0-100) for an exam with calibration on, or calibration off where it must be on.
    """


class ExamAlreadyCompletedError(ValueError):
    """Raised when topic predictions are sent for an exam that has already been submitted."""


def get_topics() -> Dict:
    """
    List the topics (units) students can choose exam questions from.

    Used by: routers/exams.py GET /api/exams/topics

    Example response:
    {"topics": [{"unit": "1", "unit_name": "Analyzing Categorical Data", "count": 20}, ...]}
    """
    return {"topics": db.get_available_units()}


def _prediction_fields(predicted_score: Optional[int], score: int, total: int) -> Dict:
    """
    Build exam-level prediction fields for result payloads.
    
    Returns:
        - predicted_score: Predicted number correct (None if not provided)
        - predicted_percentage: Prediction as percentage of total
        - prediction_error: predicted - actual (>0 overestimated, <0 underestimated)
    """
    if predicted_score is None:
        return {"predicted_score": None, "predicted_percentage": None, "prediction_error": None}
    predicted_percentage = (predicted_score / total * 100) if total > 0 else None
    return {
        "predicted_score": predicted_score,
        "predicted_percentage": round(predicted_percentage, 2) if predicted_percentage is not None else None,
        "prediction_error": predicted_score - score,
    }


def _unit_sort_key(unit: str):
    """Order units numerically when possible ("2" before "10"), others after."""
    return (0, int(unit), "") if unit.isdigit() else (1, 0, unit)


def _exam_topics(questions: Dict) -> Dict[str, Dict]:
    """
    Group an exam's questions by unit.
    
    Args:
        questions: question_id -> question data (as from db.get_exam_with_answers)
    
    Returns:
        {unit: {"unit_name": ..., "question_ids": [...]}} ordered by unit
    """
    topics: Dict[str, Dict] = {}
    for question_id, question_data in questions.items():
        unit = str(question_data.get("unit") or "")
        topic = topics.setdefault(unit, {"unit_name": question_data.get("unit_name"), "question_ids": []})
        topic["question_ids"].append(question_id)
    return {u: topics[u] for u in sorted(topics, key=_unit_sort_key)}


def _topic_prediction_fields(questions: Dict, results: List[Dict],
                             predictions: Optional[Dict[str, int]]) -> List[Dict]:
    """
    Build the per-topic predicted-vs-actual breakdown for result payloads.
    
    Returns one entry per unit in the exam (empty list if no predictions were made):
        - unit, unit_name
        - total: questions from this unit in the exam
        - correct: questions from this unit answered correctly
        - predicted: predicted number correct (None if this unit has no prediction)
        - predicted_percentage / actual_percentage
        - prediction_error: predicted - correct (>0 overestimated, <0 underestimated)
    """
    if not predictions:
        return []
    correct_ids = {r["question_id"] for r in results if r["is_correct"]}
    breakdown = []
    for unit, topic in _exam_topics(questions).items():
        total = len(topic["question_ids"])
        correct = sum(1 for qid in topic["question_ids"] if qid in correct_ids)
        predicted = predictions.get(unit)
        breakdown.append({
            "unit": unit,
            "unit_name": topic["unit_name"],
            "total": total,
            "correct": correct,
            "predicted": predicted,
            "predicted_percentage": round(predicted / total * 100, 2) if predicted is not None and total else None,
            "actual_percentage": round(correct / total * 100, 2) if total else None,
            "prediction_error": predicted - correct if predicted is not None else None,
        })
    return breakdown


def save_topic_predictions(exam_id: int, predictions: Dict[str, int]) -> Dict:
    """
    Record the student's per-topic predictions, made before answering any questions.
    
    Args:
        exam_id: The exam instance ID
        predictions: {unit: predicted number correct}, e.g. {"1": 2, "6": 3}
    
    Returns:
        {"exam_id": ..., "topic_predictions": [{"unit", "unit_name", "total", "predicted"}, ...]}
    
    Raises:
        ValueError: exam not found
        ExamAlreadyCompletedError: the exam has already been submitted
        InvalidTopicPredictionError: unknown unit, or a value outside 0..questions in that unit
        CalibrationMismatchError: the exam was started with calibration off
    
    Used by: routers/exams.py POST /api/exams/{exam_id}/topic-predictions
    """
    exam_data = db.get_exam_with_answers(exam_id)
    if not exam_data:
        raise ValueError(f"Exam {exam_id} not found")
    if exam_data.get("completed_at") is not None:
        raise ExamAlreadyCompletedError("Topic predictions must be made before the exam is submitted")
    if not exam_data["calibration_enabled"]:
        raise CalibrationMismatchError("This exam was started with calibration off: it takes no predictions")
    
    topics = _exam_topics(exam_data["questions"])
    normalized = {str(unit): value for unit, value in predictions.items()}
    if not normalized:
        raise InvalidTopicPredictionError("Provide a prediction for at least one topic")
    
    unknown = [u for u in normalized if u not in topics]
    if unknown:
        raise InvalidTopicPredictionError(f"Topic(s) not in this exam: {', '.join(unknown)}")
    for unit, value in normalized.items():
        total = len(topics[unit]["question_ids"])
        if not (0 <= value <= total):
            raise InvalidTopicPredictionError(
                f"Prediction for unit {unit} must be between 0 and {total}"
            )
    
    db.save_topic_predictions(exam_id, normalized)
    
    return {
        "exam_id": exam_id,
        "topic_predictions": [
            {
                "unit": unit,
                "unit_name": topic["unit_name"],
                "total": len(topic["question_ids"]),
                "predicted": normalized.get(unit),
            }
            for unit, topic in topics.items()
        ],
    }


def start_exam(num_questions: int = 5, user_id: str = None,
               units: Optional[List[str]] = None, guided: bool = False,
               calibration: bool = True) -> Dict:
    """
    Initialize a new exam with random questions.
    
    Args:
        num_questions: Number of questions to include (default 5)
        user_id: Optional user ID to link exam to (for authenticated users)
        units: Optional list of units (topics) to draw questions from.
               None means all units. If the selected units hold fewer
               questions than requested, the exam uses all of them.
        guided: True when this is the guided first practice (onboarding tour);
                stored so History can label it. Scoring is unchanged.
        calibration: False for questions only: no confidence ratings and no
                score or topic predictions, so no calibration feedback. Fixed
                for the exam once it is created.
    
    Raises:
        InvalidTopicsError: units is empty or contains an unknown unit
        CalibrationMismatchError: calibration off for the guided first practice,
            which teaches calibration
    
    Returns:
        Dictionary containing:
        - exam_id: Newly created exam instance ID
        - calibration_enabled: Whether the exam asks for confidence and predictions
        - questions: List of question objects (without correct answers)
    
    Process:
    1. Fetch random questions from database
    2. Create exam instance with question IDs (and optional user_id)
    3. Return exam data for frontend
    
    Used by: routers/exams.py POST /api/exams/start
    
    Example response:
    {
        "exam_id": 123,
        "questions": [
            {
                "id": 5,
                "question_text": "What is 2 + 2?",
                "options": ["3", "4", "5", "6"]
            },
            ...
        ]
    }
    """
    if guided and not calibration:
        raise CalibrationMismatchError("The guided practice always includes calibration")
    
    if units is not None:
        units = list(dict.fromkeys(str(u) for u in units))  # de-duplicate, keep order
        if not units:
            raise InvalidTopicsError("Select at least one topic")
        available = {u["unit"] for u in db.get_available_units()}
        unknown = [u for u in units if u not in available]
        if unknown:
            raise InvalidTopicsError(f"Unknown topic(s): {', '.join(unknown)}")
    
    # Get random questions from database (restricted to the chosen units)
    questions = db.get_random_questions(count=num_questions, units=units)
    
    # Extract question IDs for exam record
    question_ids = [q["id"] for q in questions]
    
    # Create exam instance (with optional user_id)
    exam_id = db.create_exam(question_ids, user_id=user_id, is_guided=guided,
                             calibration_enabled=calibration)
    
    return {
        "exam_id": exam_id,
        "calibration_enabled": calibration,
        "questions": questions
    }


def _check_assessment_submission(meta: Dict, answers: Dict[int, int],
                                 confidence: Optional[Dict[int, int]], user_id: Optional[str]) -> None:
    """
    Extra rules for a study assessment (e.g. the pre-test), so its data is
    complete and recorded once: only its participant may submit, only once,
    and only with an answer and a 0-100 confidence rating for every question.
    """
    if meta["user_id"] is None or str(user_id) != meta["user_id"]:
        raise AssessmentAccessError("This assessment belongs to another participant")
    if meta["completed_at"]:
        raise ExamAlreadyCompletedError("This assessment has already been submitted")
    confidence = confidence or {}
    for question_id in meta["question_ids"]:
        conf = confidence.get(question_id)
        if answers.get(question_id) is None or not isinstance(conf, int) or not 0 <= conf <= 100:
            raise IncompleteAssessmentError("Answer every question and rate your confidence before submitting")


def _check_calibration_submission(meta: Dict, answers: Dict[int, int],
                                  confidence: Optional[Dict[int, int]],
                                  predicted_score: Optional[int]) -> None:
    """
    Make a submission match the exam's calibration setting, so the stored flag
    can be trusted: with calibration on, every answered question has a 0-100
    confidence rating; with it off, there are no ratings and no score prediction.
    """
    ratings = {qid: conf for qid, conf in (confidence or {}).items() if conf is not None}
    if not meta["calibration_enabled"]:
        if ratings or predicted_score is not None:
            raise CalibrationMismatchError(
                "This exam was started with calibration off: send answers only, "
                "without confidence ratings or a score prediction"
            )
        return
    for question_id, answer in answers.items():
        if answer is None:
            continue
        conf = ratings.get(question_id)
        if not isinstance(conf, int) or isinstance(conf, bool) or not 0 <= conf <= 100:
            raise CalibrationMismatchError("Rate your confidence (0 to 100) for every answer before submitting")


def submit_exam(exam_id: int, answers: Dict[str, int], confidence: Dict[str, int] = None,
                predicted_score: Optional[int] = None, user_id: Optional[str] = None) -> Dict:
    """
    Process exam submission, calculate score and Brier Score, and return results.
    
    Args:
        exam_id: The exam instance ID
        answers: Dictionary mapping question_id (as string) -> answer_index
                 Example: {"5": 1, "7": 2, "3": 0}
        confidence: Dictionary mapping question_id (as string) -> confidence
                    0-100 = Confidence percentage
        predicted_score: Optional exam-level prediction of number correct (0..total)
        user_id: The signed-in user, if any (checked for study assessments)
    
    Returns:
        Dictionary containing:
        - score: Number of correct answers
        - total: Total number of questions
        - percentage: Score as percentage (0-100)
        - brier_score: Calibration metric (0=perfect, 1=worst)
        - bias_score: Bias metric (-1 to 1, negative=underconfident, positive=overconfident)
        - average_confidence: Average confidence across all questions (0-100%)
        - predicted_score / predicted_percentage / prediction_error: Exam-level prediction
        - topic_predictions: Per-topic predicted vs actual (empty if none were made)
        - results: List of result objects with question details
    
    Raises:
        ValueError: If exam not found
        InvalidPredictionError: If predicted_score is outside 0..total questions
        CalibrationMismatchError: confidence or a prediction sent for an exam
            with calibration off, or a rating missing for an exam with it on
    
    Process:
    1. Convert answer keys to integers
    2. Save answers and confidence to database
    3. Retrieve questions with correct answers
    4. Calculate score by comparing user answers with correct answers
    5. Calculate Brier Score for calibration
    6. Update exam record with score
    7. Format results for frontend display
    
    Used by: routers/exams.py POST /api/exams/{exam_id}/submit
    
    Note: Frontend sends question IDs as strings (JSON keys), we convert to int
    """
    # Convert string keys to integers for database
    int_answers = {int(k): v for k, v in answers.items()}
    int_confidence = {int(k): v for k, v in confidence.items()} if confidence else None
    
    meta = db.get_exam_meta(exam_id)
    if not meta:
        raise ValueError(f"Exam {exam_id} not found")
    
    # Study assessments (the pre-test) have stricter rules than practice
    if meta["assessment"]:
        _check_assessment_submission(meta, int_answers, int_confidence, user_id)
    _check_calibration_submission(meta, int_answers, int_confidence, predicted_score)
    
    # Save user answers and confidence to database
    db.save_exam_answers(exam_id, int_answers, int_confidence)
    
    # Get exam with correct answers for scoring
    exam_data = db.get_exam_with_answers(exam_id)
    
    if not exam_data:
        raise ValueError(f"Exam {exam_id} not found")
    
    if predicted_score is not None and not (0 <= predicted_score <= len(exam_data["questions"])):
        raise InvalidPredictionError(
            f"predicted_score must be between 0 and {len(exam_data['questions'])}"
        )
    
    # Calculate score and build results
    score = 0
    results = []
    brier_sum = 0.0
    brier_count = 0
    bias_sum = 0.0
    bias_count = 0
    confidence_sum = 0.0
    confidence_count = 0
    
    for question_id, question_data in exam_data["questions"].items():
        user_answer = exam_data["user_answers"].get(question_id)
        correct_answer = question_data["correct_answer"]
        is_correct = user_answer == correct_answer
        user_conf = exam_data["user_confidence"].get(question_id)
        
        if is_correct:
            score += 1
        
        # Calculate Brier Score and Bias Score contributions for this question
        # Brier = (confidence_probability - correctness)^2
        # Bias = (confidence_probability - correctness)
        # confidence: 0-100 percentage, converted to 0-1 probability
        # correctness: 1 = Correct, 0 = Incorrect
        if user_conf is not None:
            confidence_probability = user_conf / 100.0  # Convert percentage to probability
            correctness = 1 if is_correct else 0
            brier_sum += (confidence_probability - correctness) ** 2
            brier_count += 1
            bias_sum += (confidence_probability - correctness)
            bias_count += 1
            confidence_sum += user_conf
            confidence_count += 1
        
        # Determine calibration match
        # Match = (confident ≥50% AND correct) OR (not confident <50% AND incorrect)
        calibrated = None
        if user_conf is not None:
            calibrated = (user_conf >= 50 and is_correct) or (user_conf < 50 and not is_correct)
        
        # Build result object for this question
        results.append({
            "question_id": question_id,
            "question_text": question_data["question_text"],
            "options": question_data["options"],
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "confidence": user_conf,
            "calibrated": calibrated,
            "unit": question_data.get("unit"),
            "unit_name": question_data.get("unit_name"),
            "choices": question_data.get("choices"),  # New: Rich choice data
            "review": question_data.get("review")     # New: Review metadata
        })
    
    total_questions = len(exam_data["questions"])
    percentage = (score / total_questions * 100) if total_questions > 0 else 0
    
    # Calculate final Brier Score (average)
    brier_score = (brier_sum / brier_count) if brier_count > 0 else None
    
    # Calculate final Bias Score (average)
    # Bias > 0 = overconfident, Bias < 0 = underconfident, Bias = 0 = calibrated
    bias_score = (bias_sum / bias_count) if bias_count > 0 else None
    
    # Calculate average confidence
    average_confidence = (confidence_sum / confidence_count) if confidence_count > 0 else None
    
    # Update exam with final score
    db.update_exam_score(exam_id, score, predicted_score)
    
    # A study assessment (the pre-test) is scored and stored for the research,
    # but the participant gets a confirmation only: no score, answers or feedback
    if meta["assessment"]:
        return {"exam_id": exam_id, "assessment": meta["assessment"], "submitted": True}
    
    return {
        "exam_id": exam_id,
        "score": score,
        "total": total_questions,
        "percentage": round(percentage, 2),
        "calibration_enabled": exam_data["calibration_enabled"],
        "brier_score": round(brier_score, 3) if brier_score is not None else None,
        "bias_score": round(bias_score, 3) if bias_score is not None else None,
        "average_confidence": round(average_confidence, 1) if average_confidence is not None else None,
        **_prediction_fields(predicted_score, score, total_questions),
        "topic_predictions": _topic_prediction_fields(
            exam_data["questions"], results, exam_data.get("topic_predictions")
        ),
        "results": results
    }


def get_exam_results(exam_id: int) -> Dict:
    """
    Retrieve results for a completed exam.
    
    Args:
        exam_id: The exam instance ID
    
    Returns:
        Dictionary containing exam results (same structure as submit_exam)
        Includes Brier Score, Bias Score, and calibration data if confidence was recorded
    
    Raises:
        ValueError: If exam not found
        AssessmentResultsHiddenError: a study assessment (the pre-test), whose
            results participants never see
    
    Used by: routers/exams.py GET /api/exams/{exam_id}/results
    
    Note: This allows retrieving results after submission for review
    """
    meta = db.get_exam_meta(exam_id)
    if meta and meta["assessment"]:
        raise AssessmentResultsHiddenError("Results of the pre-test are not shown")
    
    exam_data = db.get_exam_with_answers(exam_id)
    
    if not exam_data:
        raise ValueError(f"Exam {exam_id} not found")
    
    # Rebuild results from stored data
    results = []
    score = 0
    brier_sum = 0.0
    brier_count = 0
    bias_sum = 0.0
    bias_count = 0
    confidence_sum = 0.0
    confidence_count = 0
    
    for question_id, question_data in exam_data["questions"].items():
        user_answer = exam_data["user_answers"].get(question_id)
        correct_answer = question_data["correct_answer"]
        is_correct = user_answer == correct_answer
        user_conf = exam_data["user_confidence"].get(question_id)
        
        if is_correct:
            score += 1
        
        # Calculate Brier Score and Bias Score contributions
        if user_conf is not None:
            confidence_probability = user_conf / 100.0  # Convert percentage to probability
            correctness = 1 if is_correct else 0
            brier_sum += (confidence_probability - correctness) ** 2
            brier_count += 1
            bias_sum += (confidence_probability - correctness)
            bias_count += 1
            confidence_sum += user_conf
            confidence_count += 1
        
        # Determine calibration match
        calibrated = None
        if user_conf is not None:
            calibrated = (user_conf >= 50 and is_correct) or (user_conf < 50 and not is_correct)
        
        results.append({
            "question_id": question_id,
            "question_text": question_data["question_text"],
            "options": question_data["options"],
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct,
            "confidence": user_conf,
            "calibrated": calibrated,
            "unit": question_data.get("unit"),
            "unit_name": question_data.get("unit_name"),
            "choices": question_data.get("choices"),  # New: Rich choice data
            "review": question_data.get("review")     # New: Review metadata
        })
    
    total_questions = len(exam_data["questions"])
    percentage = (score / total_questions * 100) if total_questions > 0 else 0
    
    # Calculate final Brier Score
    brier_score = (brier_sum / brier_count) if brier_count > 0 else None
    
    # Calculate final Bias Score
    bias_score = (bias_sum / bias_count) if bias_count > 0 else None
    
    # Calculate average confidence
    average_confidence = (confidence_sum / confidence_count) if confidence_count > 0 else None
    
    return {
        "exam_id": exam_id,
        "score": score,
        "total": total_questions,
        "percentage": round(percentage, 2),
        "calibration_enabled": exam_data["calibration_enabled"],
        "brier_score": round(brier_score, 3) if brier_score is not None else None,
        "bias_score": round(bias_score, 3) if bias_score is not None else None,
        "average_confidence": round(average_confidence, 1) if average_confidence is not None else None,
        **_prediction_fields(exam_data.get("predicted_score"), score, total_questions),
        "topic_predictions": _topic_prediction_fields(
            exam_data["questions"], results, exam_data.get("topic_predictions")
        ),
        "results": results,
        "completed_at": exam_data["completed_at"]
    }


def get_user_exam_history(user_id: str, limit: int = 50, offset: int = 0) -> Dict:
    """
    Retrieve exam history for a user.
    
    Args:
        user_id: User UUID
        limit: Maximum number of exams to return (default 50)
        offset: Number of exams to skip (for pagination)
    
    Returns:
        Dictionary containing:
        - exams: List of exam summaries
        - total: Total number of exams
        - limit: Applied limit
        - offset: Applied offset
    
    Used by: routers/exams.py GET /api/exams/history
    """
    exams = db.get_user_exams(user_id, limit=limit, offset=offset)
    total = db.get_user_exam_count(user_id)
    
    return {
        "exams": exams,
        "total": total,
        "limit": limit,
        "offset": offset
    }


def get_user_statistics(user_id: str) -> Dict:
    """
    Get statistics for a user's completed exams.
    
    Args:
        user_id: User UUID
    
    Returns:
        Dictionary with statistics (see db.get_user_statistics)
    
    Used by: routers/exams.py GET /api/exams/statistics
    """
    return db.get_user_statistics(user_id)


def get_user_exam_trends(user_id: str) -> Dict:
    """
    Get time-series statistics for longitudinal tracking.
    
    Args:
        user_id: User UUID
    
    Returns:
        Dictionary containing:
        - trends: List of per-exam statistics ordered chronologically
    
    Used by: routers/exams.py GET /api/exams/trends
    """
    trends = db.get_user_exam_trends(user_id)
    return {"trends": trends}


# ============================================================================
# Assessment Notes
# ============================================================================

NOTE_ASSOCIATION_TYPES = ("general", "accuracy", "calibration", "topic", "question")
MAX_NOTE_LENGTH = 5000


class InvalidNoteError(ValueError):
    """Raised when note content or its association is invalid."""


class NoteNotFoundError(ValueError):
    """Raised when a note doesn't exist for the given exam attempt."""


class ExamNotCompletedError(ValueError):
    """Raised when notes are requested for an exam that hasn't been submitted."""


def _note_exam(exam_id: int, user_id: Optional[str]) -> Dict:
    """
    Load an exam for note operations and check the caller may use it.
    
    An exam owned by a user is visible only to that user; any other caller gets
    "not found" so exam ids aren't leaked. Anonymous exams are open to anyone with
    the id, matching GET /api/exams/{exam_id}/results.
    
    Raises:
        ValueError: exam not found (or owned by someone else)
        ExamNotCompletedError: exam not yet submitted
    """
    exam = db.get_exam_meta(exam_id)
    if not exam or (exam["user_id"] is not None and exam["user_id"] != (str(user_id) if user_id else None)):
        raise ValueError(f"Exam {exam_id} not found")
    if exam["completed_at"] is None:
        raise ExamNotCompletedError("Notes can be added once the exam has been submitted")
    return exam


def _clean_content(content: Optional[str]) -> str:
    text = (content or "").strip()
    if not text:
        raise InvalidNoteError("Note can't be empty")
    if len(text) > MAX_NOTE_LENGTH:
        raise InvalidNoteError(f"Note must be at most {MAX_NOTE_LENGTH} characters")
    return text


def _clean_association(association: Optional[Dict], exam: Dict) -> tuple:
    """
    Validate an association against the exam and return (type, id).
    
    None means general. "topic" and "question" associations carry an id: for a
    topic, the unit, which must be a unit of this exam attempt's questions; for a
    question, its stable database id, which must be one of this attempt's questions.
    """
    if association is None:
        return "general", None
    assoc_type = association.get("type") or "general"
    if assoc_type not in NOTE_ASSOCIATION_TYPES:
        raise InvalidNoteError(
            f"Association type must be one of: {', '.join(NOTE_ASSOCIATION_TYPES)}"
        )
    if assoc_type == "calibration" and not exam["calibration_enabled"]:
        raise InvalidNoteError("This exam was taken with calibration off, so it has no calibration results")
    if assoc_type == "topic":
        unit = str(association.get("id") or "").strip()
        if not unit:
            raise InvalidNoteError("A topic association needs the topic's unit")
        if unit not in exam["units"]:
            raise InvalidNoteError(f"Unit {unit} is not part of this exam")
        return "topic", unit
    if assoc_type != "question":
        if association.get("id") is not None:
            raise InvalidNoteError(f"A '{assoc_type}' association takes no id")
        return assoc_type, None
    
    raw_id = association.get("id")
    try:
        question_id = int(str(raw_id))
    except (TypeError, ValueError):
        raise InvalidNoteError("A question association needs the question's id")
    if question_id not in exam["question_ids"]:
        raise InvalidNoteError(f"Question {raw_id} is not part of this exam")
    return "question", str(question_id)


def _note_payload(row: Dict) -> Dict:
    """Shape a stored note for the API."""
    return {
        "note_id": row["id"],
        "assessment_attempt_id": row["exam_id"],
        "content": row["content"],
        "association": {"type": row["association_type"], "id": row["association_id"]},
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def list_notes(exam_id: int, user_id: Optional[str] = None) -> Dict:
    """
    Notes for one exam attempt, oldest first.
    
    Used by: routers/exams.py GET /api/exams/{exam_id}/notes
    """
    _note_exam(exam_id, user_id)
    return {"notes": [_note_payload(row) for row in db.get_exam_notes(exam_id)]}


def create_note(exam_id: int, content: str, association: Optional[Dict] = None,
                user_id: Optional[str] = None) -> Dict:
    """
    Save a new note on an exam attempt. The association is optional (general by default).
    
    Raises:
        ValueError / ExamNotCompletedError: see _note_exam
        InvalidNoteError: empty content or bad association
    
    Used by: routers/exams.py POST /api/exams/{exam_id}/notes
    """
    exam = _note_exam(exam_id, user_id)
    text = _clean_content(content)
    assoc_type, assoc_id = _clean_association(association, exam)
    return _note_payload(db.create_exam_note(exam_id, text, assoc_type, assoc_id))


def update_note(exam_id: int, note_id: str, changes: Dict, user_id: Optional[str] = None) -> Dict:
    """
    Change a note's content and/or association. Keys absent from `changes` keep
    their current value; {"association": None} or {"type": "general"} removes it.
    
    Raises:
        NoteNotFoundError: no such note on this exam
        InvalidNoteError: nothing to change, empty content, or bad association
    
    Used by: routers/exams.py PATCH /api/exams/{exam_id}/notes/{note_id}
    """
    exam = _note_exam(exam_id, user_id)
    if "content" not in changes and "association" not in changes:
        raise InvalidNoteError("Provide content and/or association to update")
    current = db.get_exam_note(exam_id, note_id)
    if not current:
        raise NoteNotFoundError(f"Note {note_id} not found")
    
    text = _clean_content(changes["content"]) if "content" in changes else current["content"]
    if "association" in changes:
        assoc_type, assoc_id = _clean_association(changes["association"], exam)
    else:
        assoc_type, assoc_id = current["association_type"], current["association_id"]
    
    updated = db.update_exam_note(exam_id, note_id, text, assoc_type, assoc_id)
    if not updated:
        raise NoteNotFoundError(f"Note {note_id} not found")
    return _note_payload(updated)


def delete_note(exam_id: int, note_id: str, user_id: Optional[str] = None) -> None:
    """
    Delete a note from an exam attempt.
    
    Used by: routers/exams.py DELETE /api/exams/{exam_id}/notes/{note_id}
    """
    _note_exam(exam_id, user_id)
    if not db.delete_exam_note(exam_id, note_id):
        raise NoteNotFoundError(f"Note {note_id} not found")


# ============================================================================
# Onboarding (guided first practice, "How Calibr works", checklist and tips)
# ============================================================================

# Tour status: "new" (welcome card offered), "active" (guided practice under way),
# "done" (finished) or "skipped".
ONBOARDING_TOUR_STATES = ("new", "active", "done", "skipped")
# One-time tips; each key is shown once per account.
ONBOARDING_TIPS = ("topic-predictions", "confidence", "score-prediction",
                   "calibration", "notes", "history-trend")
# Getting-started checklist items the page reports as done.
ONBOARDING_ITEMS = ("start", "confidence", "predict", "calibration", "note", "trend")


class InvalidOnboardingError(ValueError):
    """An onboarding update names an unknown tour state, tip or checklist item."""


def _default_onboarding(completed_exams: int) -> Dict:
    # Students who already have results skip the welcome card; new ones are offered it
    return {
        "tour": "new" if completed_exams == 0 else "skipped",
        "primer_seen": False,
        "checklist_hidden": False,
        "seen_tips": [],
        "done": [],
    }


def _clean_onboarding(saved: Optional[Dict], completed_exams: int) -> Dict:
    """Saved state merged over the defaults, dropping anything unknown."""
    state = _default_onboarding(completed_exams)
    if not saved:
        return state
    if saved.get("tour") in ONBOARDING_TOUR_STATES:
        state["tour"] = saved["tour"]
    for flag in ("primer_seen", "checklist_hidden"):
        if isinstance(saved.get(flag), bool):
            state[flag] = saved[flag]
    state["seen_tips"] = [t for t in ONBOARDING_TIPS if t in (saved.get("seen_tips") or [])]
    state["done"] = [i for i in ONBOARDING_ITEMS if i in (saved.get("done") or [])]
    return state


def get_onboarding(user_id: str) -> Dict:
    """
    The user's onboarding state plus the progress the server can see.

    Returns:
        {
            "state": {"tour", "primer_seen", "checklist_hidden", "seen_tips", "done"},
            "progress": {"completed_exams": int, "notes": int}
        }

    The page combines state["done"] with progress (one completed exam covers
    start / confidence / predict / calibration, two cover the trend, one note
    covers the note item), so the checklist is right even for exams taken
    before onboarding existed.

    Used by: routers/onboarding.py GET /api/onboarding
    """
    # Practice only (the count leaves out the pre-test), so a study participant
    # is still offered the tour after taking the pre-test
    completed = db.get_user_exam_count(user_id)
    return {
        "state": _clean_onboarding(db.get_onboarding_state(user_id), completed),
        "progress": {"completed_exams": completed, "notes": db.count_user_notes(user_id)},
    }


def update_onboarding(user_id: str, changes: Dict) -> Dict:
    """
    Apply a partial update and return the same shape as get_onboarding().

    Args:
        changes: any of
            tour: one of ONBOARDING_TOUR_STATES
            primer_seen, checklist_hidden: bool
            add_seen_tips: tip keys to mark as shown (added, never removed)
            add_done: checklist items to mark done (added, never removed)

    Raises:
        InvalidOnboardingError: unknown tour state, tip or item

    Used by: routers/onboarding.py PATCH /api/onboarding
    """
    tour = changes.get("tour")
    if tour is not None and tour not in ONBOARDING_TOUR_STATES:
        raise InvalidOnboardingError(f"Unknown tour state: {tour}")
    tips = changes.get("add_seen_tips") or []
    unknown = [t for t in tips if t not in ONBOARDING_TIPS]
    if unknown:
        raise InvalidOnboardingError(f"Unknown tip(s): {', '.join(unknown)}")
    items = changes.get("add_done") or []
    unknown = [i for i in items if i not in ONBOARDING_ITEMS]
    if unknown:
        raise InvalidOnboardingError(f"Unknown checklist item(s): {', '.join(unknown)}")

    completed = db.get_user_exam_count(user_id)
    state = _clean_onboarding(db.get_onboarding_state(user_id), completed)
    if tour is not None:
        state["tour"] = tour
    for flag in ("primer_seen", "checklist_hidden"):
        if changes.get(flag) is not None:
            state[flag] = bool(changes[flag])
    state["seen_tips"] = [t for t in ONBOARDING_TIPS if t in state["seen_tips"] or t in tips]
    state["done"] = [i for i in ONBOARDING_ITEMS if i in state["done"] or i in items]
    db.save_onboarding_state(user_id, state)
    return {
        "state": state,
        "progress": {"completed_exams": completed, "notes": db.count_user_notes(user_id)},
    }
