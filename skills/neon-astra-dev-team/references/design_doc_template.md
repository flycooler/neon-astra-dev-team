# Architect Design Document — `<Task Name>` (`v1`)

- **Author (Architect):** Gemini Neon (Extra High)
- **Target Repo / Base Commit:** `<repo>` @ `<base_sha>`
- **Planned Worktree / Branch:** `<worktree_path>` (`feat/<slug>`)
- **Review Target:** Senior Reviewer (GPT-6.3 Astra, Extra High, read-only) -> `Gate 1`

## 1. Business Goal & Non-Goals
- **Goal:** ...
- **Non-Goals (Explicitly Out of Scope):** ...

## 2. Current State & Root Cause Analysis
- Verified file paths, current behavior, and measured gaps (grounded in actual code reads).

## 3. System Architecture & Module Breakdown
- File-by-file change plan, data flow, state ownership, and module dependencies.

## 4. Protected Paths & Non-Negotiable Invariants
- Exact list of files/modules/APIs that **MUST remain byte-identical** (zero diff vs `main`).
- Core invariants that must never be violated.

## 5. Failure Modes, Concurrency & Boundary Conditions
| Scenario / Edge Case | Expected System Behavior | Enforcement Mechanism |
|---|---|---|
| ... | ... | ... |

## 6. Staged Implementation Plan (Programmer Scope)
- Stage 3.1: ...
- Stage 3.2: ...

## 7. Falsifiable Acceptance Criteria (Pre-Gate 2)
- Unit / integration tests (exact commands & non-tautological assertions)
- Build / lint / typecheck requirements
- Real runtime / browser QA matrix & visual checks (if applicable)
- Protected-path diff check (`git diff --name-only main..HEAD -- <protected>` empty)
