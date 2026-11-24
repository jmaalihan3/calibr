"""
Onboarding API: progress through the guided first practice, the
"How Calibr works" primer, the getting-started checklist and one-time tips.

- GET /api/onboarding: the signed-in user's onboarding state and progress
- PATCH /api/onboarding: update it (additive for tips and checklist items)

Signed-out visitors keep this state in their browser instead (see
frontend/onboarding.js), so both endpoints require a session.
"""

from typing import Dict, List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app import services
from app.auth import get_current_user
from app.services import InvalidOnboardingError


router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


class OnboardingUpdate(BaseModel):
    """
    Partial update. Omitted fields are left as they are.

    Fields:
        tour: "new" | "active" | "done" | "skipped"
        primer_seen: the student opened "How Calibr works"
        checklist_hidden: the student hid the getting-started checklist
        add_seen_tips: tip keys to mark as shown
        add_done: checklist items to mark as done
    """
    tour: Optional[Literal["new", "active", "done", "skipped"]] = None
    primer_seen: Optional[bool] = None
    checklist_hidden: Optional[bool] = None
    add_seen_tips: List[str] = Field(default_factory=list, max_length=20)
    add_done: List[str] = Field(default_factory=list, max_length=20)


@router.get("")
async def get_onboarding(user: Dict = Depends(get_current_user)):
    """
    Response:
        {
            "state": {"tour": "new", "primer_seen": false, "checklist_hidden": false,
                      "seen_tips": [], "done": []},
            "progress": {"completed_exams": 0, "notes": 0}
        }

    Status codes: 200, 401 (not signed in), 500
    """
    try:
        return services.get_onboarding(user["id"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load onboarding: {str(e)}")


@router.patch("")
async def update_onboarding(request: OnboardingUpdate, user: Dict = Depends(get_current_user)):
    """
    Status codes: 200, 400 (unknown tip or checklist item), 401, 422, 500
    """
    try:
        return services.update_onboarding(user["id"], request.model_dump(exclude_none=True))
    except InvalidOnboardingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save onboarding: {str(e)}")
