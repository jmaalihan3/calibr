# Calibr — Pre-Test Onboarding Implementation Prompts

The following four prompts implement onboarding stages 1–4. They assume the existing shared onboarding framework and should be submitted sequentially to a coding LLM.

## Prompt 1 — Study introduction

Implement Stage 1 of the Calibr onboarding workflow: Study Introduction.

### Objective

Introduce participants to Calibr and the evaluation study, communicating the purpose, expected activities and participation requirements without unnecessarily influencing baseline assessment results.

### Content

**Welcome to Calibr: The Calibration Lab**

Calibr is an educational tool designed to support statistics learning and help learners reflect on their understanding and learning progress.

During this study, you will use Calibr to complete statistics assessments, report your confidence in your answers, review feedback and engage in independent learning.

**Purpose of the study**

The purpose of this study is to evaluate Calibr as a learning tool. The study is not intended to grade or judge your academic ability.

**What you will do**

Over the course of one week, you will:

- Complete a brief background survey.
- Complete an initial statistics assessment (pre-test).
- Complete practice assessments using Calibr.
- Review assessment results and feedback.
- Study statistical concepts using the provided learning resources.
- Complete a final statistics assessment (post-test).
- Complete an exit survey about your experience.

**Study schedule**

Present a concise visual timeline consisting of three phases:

- Day 1: Initial survey and pre-test.
- Days 2–6: Practice assessments and independent learning.
- Day 7: Post-test and exit survey.

Include configurable fields for the expected daily time commitment, total time commitment and minimum participation requirements. Do not invent requirements that have not been established by the researcher.

**Participation expectations**

Please approach the activities naturally, make a genuine effort and provide responses that accurately reflect your knowledge and experiences.

### Design requirements

- Use a welcoming but academically neutral tone.
- Organize information into short, easily scannable sections.
- Present the study schedule visually using a simple timeline or structured cards.
- Distinguish study requirements from recommendations.
- Provide a Continue button leading to Participant Information and Consent.
- Maintain consistency with the existing onboarding framework.

### Evaluation considerations

Do not claim that Calibr will improve learning outcomes. Do not suggest that higher confidence, lower confidence or particular assessment results are desirable.

Do not introduce Brier scores, calibration bias, overconfidence, underconfidence or specific metacognitive strategies at this stage.

Implement this screen using reusable components and accessible semantic markup.

---

## Prompt 2 — Participant information and consent

Implement Stage 2 of the Calibr onboarding workflow: Participant Information and Consent.

### Objective

Provide participants with transparent information about the evaluation study, data collection, data usage and participation rights before collecting research-related survey or assessment data.

### Information sections

Present the following sections using clear, accessible language.

**Purpose of the study**

Explain that the study evaluates the effectiveness and usability of Calibr as an educational tool.

**Study procedures**

Summarize the background survey, pre-test, practice assessments, independent study, post-test and exit survey.

**Data collection**

Describe the categories of information collected by the application, which may include:

- Educational background and diagnostic survey responses.
- Assessment answers and correctness.
- Confidence ratings.
- Assessment performance and calibration metrics.
- Assessment timestamps and completion information.
- Relevant application usage data.
- Exit survey responses.
- Learning notes and reflections, if explicitly included in the research protocol.

Inspect the existing application and verify which information is actually collected. Do not claim that information is collected, excluded or protected unless this is supported by the implementation and approved study protocol.

**Data usage and confidentiality**

Explain how participant data will be used to evaluate Calibr and report study findings.

Provide researcher-configurable fields for:

- Data access permissions.
- Data retention period.
- Participant identification or pseudonymization.
- Reporting and publication practices.
- Data withdrawal procedures.
- Researcher contact information.

**Potential risks and benefits**

Explain that participation may involve mental effort, frustration or discomfort associated with assessment activities. Potential benefits include opportunities to practice statistics and reflect on learning, but improvements are not guaranteed.

**Voluntary participation**

Explain the applicable participation and withdrawal rights using researcher-approved language.

### Consent interface

- Display the participant information before requesting consent.
- Provide an explicit, initially unchecked consent checkbox.
- Do not bundle optional permissions with required consent.
- If optional data collection is supported, provide separate consent controls where appropriate.
- Require an affirmative consent action before proceeding.
- Provide a clear option to decline participation.
- Do not use manipulative language or interface patterns to encourage consent.
- Allow participants to revisit the participant information after onboarding.

### Data persistence

Record consent status, consent document version and consent timestamp using the existing application architecture.

Prevent research-related survey and assessment data collection before the applicable consent requirements have been satisfied.

### Implementation constraints

The participant information and consent text must be configurable and versioned.

Do not fabricate institutional approval, privacy guarantees, researcher contact details or legal requirements. Clearly identify unresolved information that must be supplied by the researcher before deployment.

Treat the implemented screen as a consent interface template requiring researcher review and any applicable institutional approval, not as an automatically approved informed consent document.

Implement appropriate validation, accessibility and tests for affirmative consent, declined consent and persistence.

---

## Prompt 3 — Diagnostic survey

Implement Stage 3 of the Calibr onboarding workflow: Diagnostic Survey.

### Objective

Collect background information that may help contextualize participants' initial statistics knowledge, subsequent learning outcomes and experiences with Calibr.

The survey should characterize participants rather than provide instruction, evaluate their academic ability or influence their pre-test performance.

### Survey content

Use the existing Calibr diagnostic survey JSON file as the authoritative source of survey questions, response options and question identifiers.

Locate and inspect the existing survey file before implementation. Preserve the wording and response options of the previously established questions unless a change is necessary for technical compatibility.

The survey should support questions concerning:

- Educational background.
- Formal mathematics education.
- Formal statistics education.
- Informal education through online courses, videos, textbooks, blogs and other independent learning resources.
- Additional background variables included in the existing survey configuration.

Do not invent additional questions without researcher approval.

### Introductory text

Display the following introduction:

"Before beginning the initial assessment, please answer a few questions about your educational background and prior learning experiences. Your responses will help us understand the backgrounds of participants and contextualize the results of the study.

There are no correct or incorrect responses. Please select the responses that best describe your experiences."

### Interface requirements

- Render survey questions dynamically from the existing JSON configuration.
- Support the question types defined in the survey configuration.
- Use appropriate accessible form controls, such as radio buttons, checkboxes and text inputs.
- Clearly distinguish required and optional questions.
- Avoid preselecting responses.
- Include neutral response options such as 'Not applicable' or 'Prefer not to answer' only where defined or explicitly approved.
- Group related questions into logical sections if necessary.
- Preserve responses when navigating backward or resuming onboarding.
- Provide clear and accessible validation messages.
- Do not display scores, judgments or personalized recommendations based on survey responses.

### Data persistence

Associate survey responses with the participant's existing study identifier.

Preserve stable question identifiers and, where applicable, response option identifiers and survey version information.

Ensure that responses can be retrieved for subsequent evaluation analysis.

Prevent duplicate submissions and accidental data loss.

### Implementation constraints

Reuse existing survey components and data models when available. Keep the survey definition separate from the rendering and persistence logic so that the researcher can modify survey content without rewriting the interface.

Do not adapt the pre-test, provide study recommendations or change assessment difficulty based on diagnostic survey responses.

After successful submission, proceed to Stage 4: Pre-Test Instructions.

Include tests for dynamic rendering, validation, data persistence and navigation.

---

## Prompt 4 — Pre-test instructions

Implement Stage 4 of the Calibr onboarding workflow: Pre-Test Instructions.

### Objective

Prepare participants to complete the initial assessment under consistent conditions. Explain the assessment format and confidence rating procedure without providing substantive metacognitive instruction or influencing baseline measurements.

### Content

**Initial Assessment**

You will now complete an initial statistics assessment. This assessment helps establish your current understanding of statistics before you begin the Calibr learning experience.

The assessment is not intended to grade or judge your academic ability. Please make a genuine effort and respond based on your current knowledge.

**Assessment format**

- The assessment consists of 20 multiple-choice questions.
- Select the answer that you believe is most appropriate for each question.
- After selecting an answer, report how confident you are that your selected answer is correct.
- Complete all required questions and confidence ratings before submitting the assessment.

**Assessment guidelines**

- Complete the assessment independently.
- Do not consult textbooks, websites, AI assistants or other people while answering questions.
- Select the best available answer even when you are uncertain.
- Report your genuine confidence judgment.
- Complete the assessment in an environment with minimal distractions where possible.
- Contact the researcher if you encounter technical problems.

Use researcher-configurable settings for calculator usage, scratch paper, time limits, breaks and assessment resumption. Do not establish restrictions that conflict with the actual assessment configuration.

**Reporting your confidence**

After answering each question, you will be asked to estimate the probability that your selected answer is correct.

Confidence is expressed on a scale from 0% to 100%.

- 0%: You believe your selected answer has no chance of being correct.
- 50%: You believe your selected answer is equally likely to be correct or incorrect.
- 100%: You are certain that your selected answer is correct.

For example, a confidence rating of 70% means that you estimate a 70% probability that your selected answer is correct.

Confidence refers to the likelihood that your selected answer is correct, not how difficult the question appears or how familiar you are with the topic.

There is no preferred confidence rating. Please provide the rating that best reflects your own judgment.

### Interactive demonstration

Include a small, optional demonstration of the confidence rating interface.

- Reuse the actual confidence input component used in Calibr assessments.
- Allow participants to select a confidence rating.
- Dynamically display a neutral interpretation of the selected rating, such as: "You estimate a 70% probability that your selected answer is correct."
- Do not use a statistics question from the assessment bank.
- Do not evaluate or score the participant's demonstration response.
- Do not include demonstration responses in evaluation data.
- Do not require participants to select a particular confidence value.

### Assessment initiation

Provide a prominent "Begin Pre-Test" button.

Before initiating the assessment:

- Verify that all required onboarding stages are complete.
- Persist the participant's onboarding completion status.
- Direct the participant to the correct pre-test assessment.
- Prevent accidental creation of duplicate assessment attempts.
- Apply the existing assessment initialization and persistence logic.

### Evaluation validity

Do not introduce the following concepts before the pre-test:

- Calibration bias.
- Brier scores.
- Overconfidence and underconfidence.
- Strategies for improving calibration.
- Strategies for identifying misconceptions.
- Personalized study recommendations.
- Reflection strategies.

These topics should be introduced in the Calibr learning tutorial after the pre-test.

Ensure that the neutral assessment instructions and confidence scale explanation can be reused for the post-test to maintain consistency across evaluation conditions.

### Accessibility and implementation

Use plain language, accessible form controls and the existing Calibr visual design system.

Ensure the confidence demonstration is operable using both keyboard and pointer input and that its value is communicated to assistive technologies.

Implement and test the transition from onboarding to the pre-test, including incomplete onboarding, returning participants and interrupted sessions.
