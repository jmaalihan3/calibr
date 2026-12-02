# Calibr User Registration — Implementation Prompt

Implement user registration within the existing Calibr onboarding sequence, **immediately after the app introduction and informed consent, but before the diagnostic survey and pre-test instructions.**

Requirements:

* Allow unauthenticated users to access the introduction and study information.
* Prompt users to register only after providing informed consent.
* Provide a minimal registration form and a sign-in option for existing users.
* Briefly explain that registration enables users to save progress, track calibration, and resume learning across sessions.
* Associate all subsequent survey responses, assessments, and learning activities with a unique user ID.
* Persist authentication and onboarding progress across sessions.
* Automatically advance users to the diagnostic survey after successful registration.
* Redirect returning users to their last incomplete onboarding stage.
* Enforce authentication and onboarding requirements on the backend.

Maintain the existing application's visual design, accessibility standards, and technical architecture. Avoid unnecessary registration fields or modifications to unrelated features.

