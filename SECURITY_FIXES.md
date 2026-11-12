# Security Fixes - Critical Issues Resolved

**Date:** 2026-11-10  
**Severity:** High (2 Critical, 1 Medium)

## Overview

Fixed critical security vulnerabilities related to Insecure Direct Object Reference (IDOR) and unauthorized access to exam data. These fixes ensure proper authentication and authorization for user-linked exams while maintaining support for anonymous exams.

---

## Critical Issues Fixed

### 1. Cross-User Exam Results Disclosure (IDOR) - HIGH SEVERITY

**Issue:** Any client could read another user's completed exam results without authentication or authorization. The `GET /api/exams/{exam_id}/results` endpoint had no ownership checks.

**Impact:** Complete breach of exam result privacy. Attackers could enumerate exam IDs and view:
- User answers
- Scores and accuracy
- Calibration metrics
- Question details

**Fix Applied:**
- Added authentication check using `get_current_user_optional` dependency
- Added ownership verification in `services.get_exam_results()`
- Return 403 Forbidden if user doesn't own the exam
- Differentiate between authenticated and anonymous exams

**Files Modified:**
- `app/routers/exams.py` - Added `user` parameter to `get_results` endpoint
- `app/services.py` - Added `user_id` parameter and ownership validation
- `app/db.py` - Added `get_exam_owner()` helper function

**Test Coverage:**
- `test_cross_user_results_isolation` - Verifies users cannot access other users' results
- `test_anonymous_cannot_access_user_exam_results` - Verifies anonymous users cannot access authenticated exams
- `test_anonymous_exam_remains_accessible` - Ensures anonymous exams still work

---

### 2. Correct Answers Exposed for In-Progress Exams - HIGH SEVERITY

**Issue:** The `/api/exams/{exam_id}/results` endpoint returned correct answers even for incomplete exams, enabling cheating.

**Impact:** 
- Attackers could retrieve all correct answers before completing an exam
- Completely undermines exam integrity
- Enables systematic cheating

**Fix Applied:**
- Added completion check in `services.get_exam_results()`
- Return 404 with "Exam not completed yet" if `completed_at` is NULL
- Prevents any access to correct answers until submission

**Files Modified:**
- `app/services.py` - Added `if not exam_data["completed_at"]` check

**Test Coverage:**
- `test_cannot_view_incomplete_exam_results` - Verifies incomplete exams return 404

---

### 3. Unauthenticated Exam Submission / Answer Tampering - MEDIUM SEVERITY

**Issue:** Anyone who knew an `exam_id` could submit or re-submit answers for another user's exam. No authentication or ownership checks on `POST /api/exams/{exam_id}/submit`.

**Impact:**
- Cross-user answer tampering
- Score manipulation
- Data integrity compromise

**Fix Applied:**
- Added authentication check using `get_current_user_optional` dependency
- Added ownership verification in `services.submit_exam()`
- Return 403 Forbidden if user doesn't own the exam
- Maintain support for anonymous exam submission

**Files Modified:**
- `app/routers/exams.py` - Added `user` parameter to `submit_exam` endpoint
- `app/services.py` - Added `user_id` parameter and ownership validation

**Test Coverage:**
- `test_cross_user_submit_isolation` - Verifies users cannot submit for other users' exams

---

## Implementation Details

### Authorization Flow

```
1. Client requests exam action (submit/results)
   ↓
2. Router extracts user from session (if authenticated)
   ↓
3. Service layer calls get_exam_owner(exam_id)
   ↓
4. Returns: (exam_exists, owner_user_id)
   ↓
5. Authorization checks:
   - If exam not found → 404
   - If exam has owner AND (no user OR wrong user) → 403
   - If exam is anonymous (owner=None) → allow
   - Otherwise → allow
```

### New Database Function

**`get_exam_owner(exam_id: int) -> tuple[bool, Optional[str]]`**

Returns:
- `(True, user_id_string)` - Exam linked to user
- `(True, None)` - Anonymous exam
- `(False, None)` - Exam not found

This clean separation allows proper authorization without extra database queries.

---

## Backward Compatibility

✅ **Anonymous exams still work** - Users can take exams without authentication  
✅ **Existing tests pass** - All 21 exam history tests pass  
✅ **API contracts unchanged** - Same endpoints, just with proper security

---

## Test Coverage Summary

**New Security Tests Added:**
- `test_cross_user_results_isolation` ✅
- `test_cross_user_submit_isolation` ✅
- `test_anonymous_cannot_access_user_exam_results` ✅
- `test_cannot_view_incomplete_exam_results` ✅
- `test_anonymous_exam_remains_accessible` ✅
- `test_submit_exam_forbidden` ✅
- `test_get_results_forbidden` ✅

**Total Test Results:** 34 tests passing

---

## Remaining Medium-Priority Issues

The following issues were identified but not fixed in this iteration:

1. **CSRF protection gap** - Exam endpoints don't require CSRF tokens
2. **In-memory rate limiting** - Doesn't scale across instances
3. **Sequential exam IDs** - Predictable, consider UUIDs or tokens

These should be addressed in a future security hardening phase.

---

## Verification

To verify the fixes:

```bash
# Run security-specific tests
pytest tests/test_exam_history.py::test_cross_user_results_isolation -v
pytest tests/test_exam_history.py::test_cross_user_submit_isolation -v
pytest tests/test_exam_history.py::test_anonymous_cannot_access_user_exam_results -v
pytest tests/test_exam_history.py::test_cannot_view_incomplete_exam_results -v

# Run full test suite
pytest tests/test_exam_history.py -v
pytest tests/test_api.py -v
```

All tests should pass with no failures.

---

## Deployment Notes

⚠️ **Breaking Change:** None - This is a security fix that adds authorization where there was none.

**Migration Required:** No database changes needed.

**Rollout:** Can be deployed immediately. Existing anonymous exams and authenticated exams will continue to work correctly.

---

## References

- Security Review Report: See initial security review output
- Issue Tracking: Critical IDOR vulnerabilities
- Test Suite: `tests/test_exam_history.py` lines 621-820
