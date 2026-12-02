"""
Study API (evaluation study onboarding).

- GET /api/study: whether the study is running, and the introduction's researcher settings (public)
- GET /api/study/consent: participant information, and the signed-in participant's decision (public)
- POST /api/study/consent: record agreement or refusal (signed in)
- GET /api/study/survey: the background survey and the participant's saved responses
- PUT /api/study/survey: submit (or replace) the participant's responses
- GET /api/study/pretest: what the pre-test instructions need, and the participant's attempt
- POST /api/study/pretest: begin the pre-test, or resume the attempt under way

All but GET /api/study answer 404 while the study is switched off in
study/study_config.json. The survey endpoints require a session and consent
to the current version of the participant information (403 otherwise).
"""

from typing import Dict, Literal, Optional, Union

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StrictInt, StrictStr

from app import study
from app.auth import get_current_user, get_current_user_optional
from app.study import (
    ConsentRequiredError,
    InvalidConsentError,
    InvalidSurveyResponseError,
    OnboardingIncompleteError,
    PretestCompletedError,
    StudyDisabledError,
    SurveyLockedError,
)


router = APIRouter(prefix="/api/study", tags=["study"])


class ConsentDecision(BaseModel):
    """
    Fields:
        decision: "agree" (the participant ticked the consent box and confirmed)
                  or "decline"
        version: the consent version the participant read
        optional: optional consent id -> ticked, e.g. {"notes": true}
    """
    decision: Literal["agree", "decline"]
    version: str = Field(..., max_length=100)
    optional: Dict[str, bool] = Field(default_factory=dict, max_length=20)


class SurveySubmission(BaseModel):
    """
    Fields:
        responses: question id -> chosen option value, e.g. {"math_education": 4}.
                   An optional question may be omitted or null. Strict types, so
                   true is not read as 1 and "4" is not read as 4.
    """
    responses: Dict[str, Optional[Union[StrictInt, StrictStr]]] = Field(..., max_length=100)


@router.get("")
async def get_study_status():
    """
    Response:
        {"enabled": false}
        {"enabled": true, "introduction": {see study.get_introduction()}}
    """
    if not study.is_enabled():
        return {"enabled": False}
    return {"enabled": True, "introduction": study.get_introduction()}


@router.get("/consent")
async def get_consent(user: Optional[Dict] = Depends(get_current_user_optional)):
    """
    Response:
        {
            "document": {"version", "approved", "sections", "optional_consents", "unresolved"},
            "status": "none" | "agreed" | "declined" | "outdated",
            "record": null | {"consent_version", "decision", "optional", "created_at"}
        }

    Status codes: 200, 404 (study not running), 500
    """
    try:
        return study.get_consent(user["id"] if user else None)
    except StudyDisabledError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load participant information: {str(e)}")


@router.post("/consent")
async def record_consent(request: ConsentDecision, user: Dict = Depends(get_current_user)):
    """
    Status codes:
        200: recorded (same body as GET)
        401, 404 (study not running)
        409: the version isn't current (the participant must read the new one)
        422, 500
    """
    try:
        return study.record_consent(user["id"], request.decision, request.version, request.optional)
    except StudyDisabledError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except InvalidConsentError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to record consent: {str(e)}")


@router.get("/survey")
async def get_survey(user: Dict = Depends(get_current_user)):
    """
    Response:
        {
            "survey": {"id", "title", "version", "questions": [
                {"id", "question", "type", "required", "options": [{"value", "label"}]}
            ]},
            "response": null | {"survey_version", "responses", "submitted_at", "updated_at"}
        }

    Status codes: 200, 401, 403 (no consent), 404 (study not running), 500
    """
    try:
        return study.get_survey(user["id"])
    except StudyDisabledError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ConsentRequiredError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load survey: {str(e)}")


@router.put("/survey")
async def submit_survey(request: SurveySubmission, user: Dict = Depends(get_current_user)):
    """
    Status codes:
        200: saved (same body as GET)
        400: {"detail": {"message", "errors": {question_id: message}}}
        401, 403 (no consent), 404 (study not running),
        409 (the pre-test has begun, so responses are final), 422, 500
    """
    try:
        return study.submit_survey(user["id"], request.responses)
    except StudyDisabledError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ConsentRequiredError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except InvalidSurveyResponseError as e:
        raise HTTPException(status_code=400, detail={"message": "Some responses need attention", "errors": e.errors})
    except SurveyLockedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save survey: {str(e)}")


@router.get("/pretest")
async def get_pretest(user: Dict = Depends(get_current_user)):
    """
    Response:
        {
            "total_questions": 20,
            "settings": {"calculator", "scratch_paper", "time_limit", "breaks",
                         "resumption", "unresolved"},
            "attempt": null | {"exam_id", "started_at", "completed_at"}
        }

    Status codes: 200, 401, 403 (no consent), 404 (study not running), 500
    """
    try:
        return study.get_pretest(user["id"])
    except StudyDisabledError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ConsentRequiredError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load the pre-test: {str(e)}")


@router.post("/pretest")
async def start_pretest(user: Dict = Depends(get_current_user)):
    """
    Begin the pre-test, or resume the attempt already under way (never a
    second attempt).

    Response: {"exam_id", "assessment": "pretest", "resumed", "questions": [...]}

    Status codes:
        200, 401
        403: no consent, or the background survey isn't submitted
        404: study not running
        409: the pre-test has already been submitted
        500
    """
    try:
        return study.start_pretest(user["id"])
    except StudyDisabledError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except (ConsentRequiredError, OnboardingIncompleteError) as e:
        raise HTTPException(status_code=403, detail=str(e))
    except PretestCompletedError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start the pre-test: {str(e)}")
