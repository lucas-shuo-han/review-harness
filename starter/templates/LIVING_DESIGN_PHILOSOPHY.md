# Constitutional Preamble — Original Product Intent and Requirements (CD r7; higher priority than everything below)
1. This design philosophy is subordinate to, and must serve, the original Review Hub requirements (RH-MASTER-002 and the requirements-engineering discussions). It does not replace them.
2. The complete product: Personalized Planner and adaptive replanning; Progressive Work Orders; Master Quiz (Survival / Understanding / Deep Mastery); Master Synthesis; Genesis of Mathematical Thinking; Capability Bank; Connection Bank; Formal Mathematical Proof; Learning Progress & Celebration; AI Learning and Feynman Prompts; Developer Mode; Teaching Impact Evidence.
3. Backend richness, frontend simplicity. Optimize learning return on time. Students never navigate the whole DAG or build their own curriculum. Optional exploration stays optional.
4. For each requirement, record whether it is: implemented and verified; implemented but deficient; partial; draft or disconnected asset; missing; or superseded. Judge actual behavior, not file existence.
5. Counting L1 is a reference implementation, not the product. Extract its reusable lessons; do not force its structure onto every module type.
6. Governance: the RH-002 DAG stays frozen; RH-003 is draft; MQ pipeline frozen; no remote publish without authorization.
7. Thinking must materialize: every round produces a usable, independently checked product increment.

---

# CS70 Review Hub — Living Design Philosophy

**Version:** 1.0  
**Date:** December 9, 2026  
**Scope:** Student-facing learning experience, with Counting L1 as the current design reference.
**Source:** Creative Director, 70 hub (CD_EVAL-002 r6). Attach this file to every design consultation.

## 1. Product Thesis

We are not building an animated textbook, a collection of quizzes, or an attention-economy product.

We are building an environment in which an intelligent student can understand difficult mathematical ideas, think independently, and experience the satisfaction of solving a problem.

The ultimate measure of success is learning, not engagement, screen count, animation count, or visual novelty.

## 2. Accepted Product Principles

1. **Respect Intelligence.** Trust the student. Never explain obvious actions or add unnecessary instructions.
2. **Protect Attention.** Every element must justify its existence.
3. **One Focus at a Time.** Maintain one primary cognitive focus, NOT one component per viewport.
4. **Depth Without Overload.** Preserve mathematical sophistication while controlling presentation.
5. **Motion With Meaning.** Motion guides attention and reveals mathematical relationships. Never animate merely for decoration.
6. **Less, but Better.** Prefer deleting unnecessary material over adding more interface elements.
7. **Delight Through Craft.** Correctness is the minimum. Typography, spacing, mathematical rendering and choreography should feel carefully designed.
8. **Respect Student Agency.** Students control their reading and thinking pace. Never force unnecessary clicks or interactions.

## 3. Typography and Mathematical Language

Typography is a product-level invariant.

- Body: Times New Roman, 18px desktop, 17px mobile, approximately 1.5 line height.
- Headings: Times New Roman as well. Establish hierarchy through size, weight and spacing, not a second typeface.
- Mathematical expressions: one consistent MathJax SVG pipeline.
- Inline and display mathematics must have consistent sizing, baselines, alignment and deliberate vertical spacing.
- Never mix manually typeset formulas, Unicode approximations and LaTeX.
- Mathematical notation must remain crisp and readable.

Do not silently substitute IBM Plex Sans, Source Serif 4, or another font for the approved typography.

## 4. Focus and Information Architecture

One focus at a time does not mean one sentence or one component per screen.

A complete mathematical argument may contain several connected expressions and explanations. Keep them together when they belong together.

The student should encounter:
- A clear mathematical question or idea.
- Enough context to reason independently.
- A coherent explanation.
- A meaningful conclusion.

Do not create artificial whitespace to manufacture focus.

Information density should remain similar to the approved version. Do not turn a sophisticated mathematical lesson into a sequence of empty presentation slides.

## 5. Teaching Architecture

Evaluate teaching at three scales.

**Micro — Component**
- Typography and mathematical rendering.
- Visual hierarchy.
- Animation and reveal.
- Each component has a clear pedagogical purpose.

**Meso — Problem**
- Encounter: understand the problem and identify what matters.
- Discover: find the relevant structure.
- Solve: construct and verify the solution.
- Abstract: identify the reusable mathematical principle.
- Transfer: recognize its boundary conditions and apply it elsewhere.

These are five pedagogical moves, not five mandatory screens.

They should be organized into three broader narrative beats:

1. Encounter.
2. Solve.
3. Generalize.

The moves may be combined, extended or shortened according to the mathematics.

**Macro — Topic**
- The complete learning objective.
- Appropriate problem selection and sequencing.
- Coverage and mathematical depth.
- Realistic study time.
- The overall length and coherence of the learning journey.

Never optimize a component at the expense of the complete topic.

## 6. Question-First and Scroll-to-Reveal

This is a fundamental learning interaction.

- A student must encounter the complete question before seeing its answer.
- The answer must not be visible in the initial question presentation.
- The student should be able to think without an explicit Show Answer button.
- A further downward scroll reveals the answer.
- Reveal happens once, with deliberate entrance choreography.
- Scrolling upward must not cause distracting repeated animations.
- After revelation, the student can read the complete explanation naturally.

Do not use large fixed blank spacers as the primary mechanism for preventing premature answers.

The interaction should feel like naturally reading a carefully designed university learning page.

**Approved reveal rule (r6):** additional downward scroll of at least 28vh on desktop (24vh on mobile) AND the answer's top edge has passed 62% of the viewport height. No fixed 40vh/34vh blank gap. Reveal happens once; never fades in and out with scroll position. Under reduced motion, the same trigger reveals instantly.

## 7. Motion and Choreography

The approved v1 visual language is the reference.

For Problem 1, preserve the original choreography:
- Principle appears first.
- Formula terms arrive in a deliberate 60ms stagger.
- The original examination problem appears on a restrained surface.
- The 6, 3 and 7 choices enter in sequence.
- Multiplication connectors establish the relationship.
- The result appears after a deliberate pause.

Problems 2–5 need their own choreography derived from their mathematical structure.

Examples:
- Repeated letters: distinguish identical objects from distinct arrangements.
- Stars and bars: establish the correspondence between stars, bars and positions.
- Complementary counting: show the total, excluded configurations and subtraction.
- Forbidden adjacency: reveal the block construction and complementary argument.

Do not replace these with a generic fade applied to every element.

Animations should be elegant, purposeful and restrained.

## 8. Accessibility

- Reduced-motion preferences must be respected.
- Reduced motion removes unnecessary animation, not the logical order of teaching.
- The answer remains hidden until the question-first reveal condition is satisfied.
- Content remains readable and navigable without animation.
- Mobile layouts must remain readable and free of horizontal overflow.

Desktop is the primary design target for this iteration. Mobile should preserve the same teaching logic without requiring equally elaborate choreography.

## 9. Counting L1 — Current Reference

The complete Level 1 Core Essentials lesson should cover five core structures:

1. Independent choices.
2. Repeated-letter anagrams.
3. Stars and bars.
4. Complementary counting.
5. Forbidden adjacency.

The first three represent stable recurring examination structures. The last two provide representative coverage of rotating counting problems.

Target core study time: approximately 20–25 minutes.

Uneven attention is intentional: simple ideas should be taught efficiently; difficult and reusable ideas deserve more room.

A formula sheet may remain available as an optional reference rather than becoming a mandatory opening lecture.

Do not confuse one problem's prototype with the complete Counting L1 deliverable, or Counting L1 with the entire multi-level Counting curriculum.

## 10. Content Ownership

All student-facing text must be authored and polished by Gemini Neon.

Responsibilities:
- Chat: pedagogical architecture, mathematical reasoning, design decisions, critique and quality judgment.
- Gemini Neon: student-facing prose, explanations, transitions and final wording.
- Agent: repository inspection, implementation, integration, browser testing, evidence collection and regression testing.

The Agent must not independently invent student-facing copy or substitute its own interpretation for approved teaching design.

Original examination questions must remain verbatim where designated as original questions.

## 11. Collaboration Protocol

Design is a conversation, not a one-way work order.

Before significant implementation:
1. Agent presents the current artifact and relevant evidence.
2. Chat examines the problem and asks questions.
3. Agent answers with evidence.
4. Chat and Agent iterate until the design decision is sufficiently clear.
5. Gemini produces or revises student-facing text.
6. Agent implements and tests.
7. Chat independently evaluates the result.

Do not jump directly from user feedback to code changes.

Keep exchanges concise and interactive. Avoid enormous speculative tickets and repetitive status reports.

The user should not be required to participate in routine design decisions or repeatedly inspect every revision.

## 12. Evaluation and Non-Regression

Every iteration must preserve established achievements.

The approved v1 prototype is a visual and choreography reference. Later accepted improvements are also part of the baseline.

Before accepting a change, verify:

- Actual browser-rendered Times New Roman typography.
- Consistent MathJax SVG rendering.
- Correct animation timing and choreography.
- No premature answer exposure.
- No unnecessary blank space.
- Appropriate information density.
- Complete L1 learning objectives.
- Mathematical correctness.
- Reduced-motion behavior.
- Desktop usability and mobile readability.

Code presence does not prove that an animation works. A successful automated test does not prove that a lesson is beautiful or pedagogically effective.

Use independent visual and content reviews. Report evidence, not unsupported declarations of success.

## 13. Stopping Rule

Do not pursue endless cosmetic refinement.

Stop when:
- Mathematical content is correct.
- The complete learning objective is achieved.
- The interaction works reliably.
- Typography and visual craft meet the approved standard.
- The experience supports independent thinking.
- No significant regressions remain.

Non-critical improvements can enter the backlog.

The purpose of this system is to create better learning experiences while reducing the amount of human supervision required.
