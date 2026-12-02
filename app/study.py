"""
Evaluation study: pre-test onboarding.

Implemented: Stage 1, the study introduction; Stage 2, participant
information and consent; Stage 3, the background survey; Stage 4, the
pre-test instructions and the start of the pre-test.

- The survey definition is study/statcal_educational_background.json, read as-is.
  The researcher edits that file; nothing here needs to change. Its version is
  a hash of the file's contents, so each saved response records exactly which
  wording it answered.
- study/study_config.json holds researcher settings. "enabled": false (the
  default) leaves Calibr unchanged; the study endpoints then answer 404.
  Its "introduction" block holds the time commitment and participation
  requirements shown in Stage 1. A null value has not been decided by the
  researcher yet, and the page marks it as such rather than inventing one.
- The "consent" block holds the participant information, versioned. It ships
  as a draft ("approved": false) with the researcher's fields left null: it is
  a template to be completed and approved, not an approved consent document.
  Changing "version" asks every participant to decide again.
- Research data (survey responses, assessments) is accepted only from a
  participant whose latest decision is "agree" to the current version.
- The pre-test is study/calibr_pretest.json, loaded into the questions table
  (assessment = "pretest") by db.init_db and kept out of practice. Each
  participant has one attempt; starting again resumes it. The "pretest" block
  of the config holds the researcher's rules for calculators, scratch paper,
  time limits, breaks and resuming, shown on the instructions page (null =
  not decided yet). Calibr itself enforces none of them.
- Onboarding order is enforced here too: practice assessments need a
  signed-in participant who has agreed, submitted the background survey and
  submitted the pre-test (require_ready_for_assessment). The survey can't be
  changed once the pre-test has begun.

Used by: routers/study.py
"""

import hashlib
import json
import os
from typing import Dict, List

from app import db


STUDY_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "study")
CONFIG_PATH = os.path.join(STUDY_DIR, "study_config.json")
SURVEY_PATH = os.path.join(STUDY_DIR, "statcal_educational_background.json")

# Question types the survey renderer supports. The survey file only uses
# single_choice; another type is rejected rather than shown wrongly.
SUPPORTED_TYPES = ("single_choice",)


class StudyDisabledError(Exception):
    """The study is switched off in study_config.json."""


class ConsentRequiredError(Exception):
    """Research data was sent by a participant who hasn't agreed to the current consent version."""


class OnboardingIncompleteError(Exception):
    """An assessment was started before the participant finished the onboarding stages."""


class PretestCompletedError(Exception):
    """The participant has already submitted the pre-test."""


class SurveyLockedError(Exception):
    """The survey was changed after the pre-test began."""


PRETEST = "pretest"
PRETEST_SETTINGS = ("calculator", "scratch_paper", "time_limit", "breaks", "resumption")


class InvalidConsentError(ValueError):
    """A consent decision names an old version or an unknown optional consent."""


class InvalidSurveyResponseError(ValueError):
    """A survey submission is incomplete or names an unknown question or option."""

    def __init__(self, errors: Dict[str, str]):
        super().__init__("; ".join(f"{k}: {v}" for k, v in errors.items()))
        self.errors = errors


def load_config() -> Dict:
    """study_config.json as a dict ({} if missing or unreadable). Read on each call, so no restart is needed."""
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def is_enabled() -> bool:
    """True when study_config.json switches the study on."""
    return bool(load_config().get("enabled"))


def _text_or_none(value):
    return value.strip() if isinstance(value, str) and value.strip() else None


def _text_list(value) -> List[str]:
    if isinstance(value, str):
        value = [value]
    return [v.strip() for v in value if isinstance(v, str) and v.strip()] if isinstance(value, list) else []


def get_introduction() -> Dict:
    """
    The researcher-set parts of the study introduction (Stage 1).

    Returns:
        {
            "daily_time_commitment": "About 20 minutes" | None,
            "total_time_commitment": "About 2 hours" | None,
            "minimum_participation": ["...", ...] | None,   # requirements
            "recommendations": ["...", ...],                # optional suggestions
            "unresolved": ["daily_time_commitment", ...]    # still null in the config
        }
        None means the researcher hasn't supplied the value. Recommendations
        may stay empty: the study doesn't need any.

    Used by: routers/study.py GET /api/study
    """
    intro = load_config().get("introduction") or {}
    result = {
        "daily_time_commitment": _text_or_none(intro.get("daily_time_commitment")),
        "total_time_commitment": _text_or_none(intro.get("total_time_commitment")),
        "minimum_participation": _text_list(intro.get("minimum_participation")) or None,
        "recommendations": _text_list(intro.get("recommendations")),
    }
    result["unresolved"] = [k for k in ("daily_time_commitment", "total_time_commitment",
                                        "minimum_participation") if result[k] is None]
    return result


def _require_enabled() -> None:
    if not is_enabled():
        raise StudyDisabledError("The study is not running")


# ---------------------------------------------------------------------------
# Stage 2: participant information and consent
# ---------------------------------------------------------------------------

def get_consent_document() -> Dict:
    """
    The participant information and consent text from the config.

    Returns:
        {
            "version": "draft-1",
            "approved": false,
            "sections": [{"id", "heading", "paragraphs": [...], "items": [...],
                          "fields": [{"id", "label", "value": str | None}]}],
            "optional_consents": [{"id", "label"}],
            "unresolved": ["contact", ...]      # field ids still null
        }
    """
    consent = load_config().get("consent") or {}
    sections = []
    unresolved = []
    for section in consent.get("sections") or []:
        fields = []
        for field in section.get("fields") or []:
            value = _text_or_none(field.get("value"))
            if value is None:
                unresolved.append(field.get("id"))
            fields.append({"id": field.get("id"), "label": field.get("label", ""), "value": value})
        sections.append({
            "id": section.get("id"),
            "heading": section.get("heading", ""),
            "paragraphs": _text_list(section.get("paragraphs")),
            "items": _text_list(section.get("items")),
            "fields": fields,
        })
    return {
        "version": str(consent.get("version") or ""),
        "approved": consent.get("approved") is True,
        "sections": sections,
        "optional_consents": [
            {"id": o["id"], "label": o.get("label", "")}
            for o in consent.get("optional_consents") or [] if isinstance(o, dict) and o.get("id")
        ],
        "unresolved": unresolved,
    }


def consent_status(user_id: str, document: Dict = None) -> Dict:
    """
    The participant's consent state against the current version.

    Returns:
        {"status": "none" | "agreed" | "declined" | "outdated", "record": latest decision or None}
        "outdated" means they decided on an earlier version and must decide again.
    """
    document = document or get_consent_document()
    record = db.get_latest_consent(user_id)
    if record is None:
        status = "none"
    elif record["consent_version"] != document["version"]:
        status = "outdated"
    else:
        status = "agreed" if record["decision"] == "agree" else "declined"
    return {"status": status, "record": record}


def get_consent(user_id: str = None) -> Dict:
    """
    The consent document, plus the participant's state when signed in.

    Used by: routers/study.py GET /api/study/consent
    """
    _require_enabled()
    document = get_consent_document()
    state = consent_status(user_id, document) if user_id else {"status": "none", "record": None}
    return {"document": document, **state}


def record_consent(user_id: str, decision: str, version: str, optional: Dict[str, bool] = None) -> Dict:
    """
    Record an affirmative agreement or a refusal to the version the participant saw.

    Optional consents are recorded separately from the required one, and only
    with an agreement (a refusal records none). Every optional consent in the
    config is stored, false when not ticked.

    Raises:
        InvalidConsentError: version isn't the current one (the page is out of
        date), or an optional consent id is unknown

    Used by: routers/study.py POST /api/study/consent
    """
    _require_enabled()
    document = get_consent_document()
    if version != document["version"]:
        raise InvalidConsentError("The participant information has changed. Please read it again.")
    known = {o["id"] for o in document["optional_consents"]}
    optional = optional or {}
    unknown = [k for k in optional if k not in known]
    if unknown:
        raise InvalidConsentError(f"Unknown optional consent: {', '.join(unknown)}")
    agreed = decision == "agree"
    db.add_consent_record(user_id, document["version"], decision,
                          {k: bool(agreed and optional.get(k)) for k in sorted(known)})
    return get_consent(user_id)


def require_consent(user_id: str) -> None:
    """
    Refuse research data from a participant who hasn't agreed to the current
    version. Does nothing while the study is off.

    Used by: submit_survey(), get_survey(), require_ready_for_assessment()
    """
    if is_enabled() and consent_status(user_id)["status"] != "agreed":
        raise ConsentRequiredError("Consent to the current participant information is required")


def require_ready_for_assessment(user_id) -> None:
    """
    Refuse to start a practice assessment until the onboarding stages are
    done: signed in, agreed to the current information, survey submitted,
    pre-test submitted.
    Does nothing while the study is off.

    Raises:
        OnboardingIncompleteError: not signed in, or survey or pre-test not submitted
        ConsentRequiredError: no current agreement

    Used by: routers/exams.py POST /api/exams/start
    """
    if not is_enabled():
        return
    if not user_id:
        raise OnboardingIncompleteError("Sign in to take part in the study")
    require_consent(user_id)
    if db.get_survey_response(user_id, load_survey()["id"]) is None:
        raise OnboardingIncompleteError("Complete the background survey first")
    attempt = db.get_assessment_exam(user_id, PRETEST)
    if attempt is None or not attempt["completed_at"]:
        raise OnboardingIncompleteError("Complete the pre-test first")


# ---------------------------------------------------------------------------
# Stage 3: background survey
# ---------------------------------------------------------------------------

def load_survey(path: str = None) -> Dict:
    """
    Read and check the survey definition.

    Returns:
        {"id", "title", "version", "questions": [...]} where each question has
        "required" filled in (true unless the file says "required": false).
        id is the file name without .json; version is the first 12 hex digits
        of the file's SHA-256.

    Raises:
        ValueError: the file has a duplicate question id, a duplicate option
        value, no options, or a question type the renderer doesn't support.
    """
    path = path or SURVEY_PATH
    with open(path, "rb") as f:
        raw = f.read()
    data = json.loads(raw)

    questions: List[Dict] = []
    seen_ids = set()
    for q in data.get("questions", []):
        qid = q.get("id")
        if not qid or qid in seen_ids:
            raise ValueError(f"Survey question id missing or repeated: {qid!r}")
        seen_ids.add(qid)
        if q.get("type") not in SUPPORTED_TYPES:
            raise ValueError(f"Survey question {qid}: unsupported type {q.get('type')!r}")
        values = [o.get("value") for o in q.get("options", [])]
        if not values or len(set(values)) != len(values):
            raise ValueError(f"Survey question {qid}: options missing or values repeated")
        questions.append({**q, "required": q.get("required", True) is not False})
    if not questions:
        raise ValueError("Survey has no questions")

    return {
        "id": os.path.splitext(os.path.basename(path))[0],
        "title": data.get("title", ""),
        "version": hashlib.sha256(raw).hexdigest()[:12],
        "questions": questions,
    }


def validate_responses(survey: Dict, responses: Dict) -> Dict:
    """
    Check a submission against the survey and return the cleaned responses
    (only answered questions, in survey order).

    Raises:
        InvalidSurveyResponseError: with one message per problem question
    """
    errors: Dict[str, str] = {}
    known = {q["id"] for q in survey["questions"]}
    for qid in responses:
        if qid not in known:
            errors[qid] = "Unknown question"

    cleaned: Dict = {}
    for q in survey["questions"]:
        value = responses.get(q["id"])
        if value is None:
            if q["required"]:
                errors[q["id"]] = "Select a response"
            continue
        # bool is excluded because True == 1 would match option value 1
        if isinstance(value, bool) or value not in [o["value"] for o in q["options"]]:
            errors[q["id"]] = "Not one of the listed responses"
            continue
        cleaned[q["id"]] = value

    if errors:
        raise InvalidSurveyResponseError(errors)
    return cleaned


def get_survey(user_id: str) -> Dict:
    """
    The survey definition plus the participant's saved submission (or null).

    Used by: routers/study.py GET /api/study/survey
    """
    _require_enabled()
    require_consent(user_id)
    survey = load_survey()
    return {"survey": survey, "response": db.get_survey_response(user_id, survey["id"])}


def submit_survey(user_id: str, responses: Dict) -> Dict:
    """
    Validate and save the participant's responses (replacing any earlier
    submission), then return the same shape as get_survey().

    Used by: routers/study.py PUT /api/study/survey
    """
    _require_enabled()
    require_consent(user_id)
    if db.get_assessment_exam(user_id, PRETEST) is not None:
        raise SurveyLockedError("Background survey responses can't be changed after the pre-test has begun")
    survey = load_survey()
    cleaned = validate_responses(survey, responses)
    db.save_survey_response(user_id, survey["id"], survey["version"], cleaned)
    return {"survey": survey, "response": db.get_survey_response(user_id, survey["id"])}


# ---------------------------------------------------------------------------
# Stage 4: pre-test instructions and start
# ---------------------------------------------------------------------------

def get_pretest_settings() -> Dict:
    """
    The researcher's pre-test rules from the config, shown on the instructions
    page. None means not decided yet (the page says so); nothing is assumed.

    Returns:
        {"calculator": str | None, "scratch_paper": ..., "time_limit": ...,
         "breaks": ..., "resumption": ..., "unresolved": [names still None]}
    """
    config = load_config().get("pretest") or {}
    settings = {name: _text_or_none(config.get(name)) for name in PRETEST_SETTINGS}
    settings["unresolved"] = [name for name in PRETEST_SETTINGS if settings[name] is None]
    return settings


def _attempt_payload(attempt):
    if attempt is None:
        return None
    return {"exam_id": attempt["id"], "started_at": attempt["created_at"], "completed_at": attempt["completed_at"]}


def get_pretest(user_id: str) -> Dict:
    """
    What the instructions page needs: question count, researcher settings and
    the participant's attempt (null until they begin).

    Used by: routers/study.py GET /api/study/pretest
    """
    _require_enabled()
    require_consent(user_id)
    return {
        "total_questions": len(db.get_assessment_questions(PRETEST)),
        "settings": get_pretest_settings(),
        "attempt": _attempt_payload(db.get_assessment_exam(user_id, PRETEST)),
    }


def start_pretest(user_id: str) -> Dict:
    """
    Begin the pre-test, or resume the participant's attempt if it is already
    under way. Creating the attempt is what marks onboarding as complete (its
    created_at is when they pressed "Begin Pre-Test").

    Returns:
        {"exam_id", "assessment": "pretest", "resumed": bool,
         "questions": [{"id", "question_text", "options", "unit", "unit_name"}]}
        Questions are in the fixed pre-test order, without answers or explanations.

    Raises:
        ConsentRequiredError, OnboardingIncompleteError (survey not submitted),
        PretestCompletedError (already submitted)

    Used by: routers/study.py POST /api/study/pretest
    """
    _require_enabled()
    require_consent(user_id)
    if db.get_survey_response(user_id, load_survey()["id"]) is None:
        raise OnboardingIncompleteError("Complete the background survey first")

    attempt = db.get_assessment_exam(user_id, PRETEST)
    resumed = attempt is not None
    if attempt is None:
        questions = db.get_assessment_questions(PRETEST)
        if not questions:
            raise RuntimeError("The pre-test questions are not loaded")
        try:
            db.create_exam([q["id"] for q in questions], user_id=user_id, assessment=PRETEST)
        except Exception:
            # Another request created the attempt first (unique index): use that one
            if db.get_assessment_exam(user_id, PRETEST) is None:
                raise
            resumed = True
        attempt = db.get_assessment_exam(user_id, PRETEST)

    if attempt["completed_at"]:
        raise PretestCompletedError("You have already submitted the pre-test")

    by_id = {q["id"]: q for q in db.get_assessment_questions(PRETEST)}
    return {
        "exam_id": attempt["id"],
        "assessment": PRETEST,
        "resumed": resumed,
        "questions": [by_id[qid] for qid in attempt["question_ids"] if qid in by_id],
    }
