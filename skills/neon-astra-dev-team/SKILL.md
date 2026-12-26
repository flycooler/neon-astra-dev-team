---
name: neon-astra-dev-team
description: >-
  Strictly opt-in cross-model AI software engineering team workflow: Gemini Neon (Extra High)
  as Architect and isolated Git worktree Programmer, paired with GPT-6.3 Astra (Extra High,
  strictly read-only via Codex CLI) as Senior Reviewer for both pre-implementation design review
  and post-implementation global acceptance, gated by two mandatory human approval gates (Gate 1
  and Gate 2). ONLY activate when the user explicitly asks to use `neon-astra-dev-team`, invokes
  the Neon + Astra team workflow, or requests this 3-role Architect/Programmer/Reviewer pipeline.
  Never activate automatically for ordinary questions or quick single-agent edits.
---

# Neon + Astra Cross-Model Dev Team SOP

This skill orchestrates a disciplined 3-role cross-model software engineering workflow with **two cross-model review loops** (before coding AND before merging) and **two mandatory human gates** (`Gate 1` and `Gate 2`).

## Activation Guardrail (Strictly Opt-In)

- Run this workflow **ONLY** when the user explicitly requests it.
- Never silently expand scope, modify unrelated files, or bypass Gate 1 or Gate 2.

---

## Role & Model Assignments

| Role | Model & Execution Mechanism | Core Ownership |
|---|---|---|
| **Architect** | **Gemini Neon (`Extra High`)** — current coordinator agent | Requirements clarification, system architecture, Design Doc authoring, multi-round convergence with Senior Reviewer, isolated Git worktree setup, independent global acceptance (tests/build/browser QA), and final merge/tag/release/deployment. |
| **Programmer** | **Gemini Neon (`Extra High`)** — isolated subagent via `invoke_subagent(TypeName="self", Model="Gemini Neon (XHigh)")` | Staged implementation **strictly inside its assigned Git worktree**, obeying protected-path boundaries, running tests after every module, never skipping tests or hiding errors. |
| **Senior Reviewer** | **GPT-6.3 Astra (`Extra High`, strictly `read-only`)** — invoked via [run_reviewer.py](./scripts/run_reviewer.py) wrapping `codex exec -m gpt-6.3-astra --effort xhigh -c 'approval_policy="never"' -s read-only` | Independent cross-model **Stage 2 Design Review** (before Gate 1) and **Stage 4 Global Code & Evidence Review** (before Gate 2), grounded strictly in actual code, diffs, test runs, logs, and screenshots. |

### Preflight Check (Run Before Stage 0 or Stage 2)

Run the bundled cross-platform helper from the target repository:

```bash
python3 <skill_dir>/scripts/run_reviewer.py preflight --repo <repo_path>
```

- On Windows, use `python` instead of `python3`.
- If `codex_available` is `false` (for example on a collaborator's laptop without Codex CLI or OpenAI Astra access), **stop and report the preflight result to the user**. Ask whether they want to install/login Codex CLI or explicitly authorize a fallback read-only subagent reviewer (`invoke_subagent(TypeName="research", ...)`). Never silently substitute the reviewer model without user consent.

---

## Traceable Run Directory

Create one dedicated archive folder per workflow run inside the conversation's scratch directory (never polluting the target repository unless the user requests committing docs):

```text
<artifact_dir>/scratch/workflow_runs/<YYYYMMDD>_<task_slug>/
├── 00_codebase_audit.md              # Optional Stage 0 audit
├── 01_architect_design_v1.md         # Stage 1 Architect draft
├── 02_design_review_r1.md            # Stage 2 Senior Reviewer rounds
├── ...                               # v2 / r2 ... until APPROVE_FOR_GATE_1
├── design_thread_id.txt              # Saved Astra thread ID for design review
├── code_review_thread_id.txt         # Saved Astra thread ID for code review
├── 10_global_code_review_r1.md       # Stage 4 Senior Reviewer rounds
├── ...                               # r2 ... until APPROVE_FOR_GATE_2
├── logs/                             # Build, lint, unit/integration, QA logs
├── screenshots/                      # Real browser / UI QA captures (if UI touched)
└── RELEASE_NOTES_<tag>.md            # Stage 5 release summary
```

---

## End-to-End 5-Stage Pipeline (+ Optional Stage 0)

### Stage 0 (Optional — Existing Codebase Audit)
Use when taking over or improving an existing codebase where root causes are not yet settled:
1. Architect scopes the read-only audit prompt (target modules, known symptoms, invariants).
2. Run Senior Reviewer via `run_reviewer.py start` in read-only mode to produce `00_codebase_audit.md`.
3. Architect reconciles findings with the user to pick the exact worktree scope before Stage 1.

### Stage 1 — Architecture Design (Architect: Neon XHigh)
1. Clarify ambiguous business goals or constraints with the user up front.
2. Inspect the real codebase first (never design from memory).
3. Produce `01_architect_design_v1.md` using [design_doc_template.md](./references/design_doc_template.md), explicitly listing:
   - Business goal & non-goals
   - Module breakdown, interfaces, and dependencies
   - **Protected paths / invariants** that MUST NOT be modified
   - Failure modes, concurrency/race conditions, and boundary conditions
   - Concrete, falsifiable acceptance criteria (unit, integration, and browser/visual if UI)

### Stage 2 — Cross-Model Design Review (Senior Reviewer: Astra XHigh, Read-Only)
**Mandatory before writing any production code:**
1. Invoke Senior Reviewer via `run_reviewer.py start` (saving `design_thread_id.txt`), instructing Astra to check for missed requirements, architectural flaws, technical risks, exception scenarios, race conditions, and boundary conditions, and end with a headline verdict: `# APPROVE_FOR_GATE_1` or `# CHANGES_REQUIRED`.
2. If `# CHANGES_REQUIRED`, Architect revises the design (`v2`, `v3`, ...) addressing every blocker and resumes the **same** Astra review thread via `run_reviewer.py resume --thread-file design_thread_id.txt`.
3. Repeat until Senior Reviewer issues **`# APPROVE_FOR_GATE_1`** with zero open blockers.

### 🚦 GATE 1 — Mandatory Human Design Approval
- Present a concise Gate 1 summary using [gate_report_template.md](./references/gate_report_template.md) with clickable `file://` links to the converged design doc and Astra's `# APPROVE_FOR_GATE_1` verdict.
- **STOP and wait for explicit user approval.** Do NOT create worktrees or modify production code before Gate 1 approval.

### Stage 3 — Isolated Worktree Staged Implementation (Programmer: Neon XHigh)
1. **Create an isolated Git worktree** off `main` (e.g., `git -C <repo> worktree add -b feat/<slug> <worktree_path> main`).
   - **Never modify `main` directly** during implementation.
   - **Dependency isolation rule**: Always `cd "<worktree_path>"` BEFORE running `uv sync`, `pip`, or `npm ci` — never accidentally run worktree dependency sync inside `main`.
2. **Delegate to Programmer subagent**: Call `invoke_subagent(TypeName="self", Model="Gemini Neon (XHigh)", Role="<Task> Programmer", Prompt=...)` pointing strictly to `<worktree_path>` and the converged Gate 1 Design Doc.
   - Enforce: one clearly defined task/module at a time; zero unrelated refactors; zero modifications to protected paths; run tests & linters immediately after each module; fix failures rather than skipping tests.
   - Reuse the **same** Programmer subagent via `send_message` for any follow-up remediation rounds.
3. **Exclude build caches before committing**: Ensure transient files such as `tsconfig.tsbuildinfo`, `.pytest_cache`, and untracked logs are clean and excluded from commits.

### Stage 4 — Architect Global Verification + Senior Code Review
1. **Architect Independent Acceptance**:
   - Inspect cumulative `git diff main..HEAD` and verify **protected-path diff is empty** and `git diff --check main..HEAD` passes.
   - Independently execute typecheck, production build, linters, and full test suites; save all logs to `logs/`.
   - **If UI/Web changes are included**: Run real headless browser (Playwright/Chromium) matrix checks across desktop, compact, tablet, and mobile viewports against an isolated server, verify zero console/page errors, zero layout overlaps/clipping, non-empty API payloads, real rendered pixel assertions, and visually inspect screenshots via `read_file`.
   - **Critical Data Isolation Rule**: When cloning live/production data directories for temporary QA servers, **ALWAYS use independent real copies (`cp -a` / `shutil.copytree`), NEVER hardlinks (`cp -al`)** so QA writes can never mutate `main/data`.
   - **Verification Integrity Rule**: Never pass an acceptance check on a fixture that does not exercise the branch under test (no tautological assertions).
2. **Senior Reviewer Independent Global Code Review (Read-Only)**:
   - Run `run_reviewer.py start` (saving `code_review_thread_id.txt`) against `<worktree_path>`, providing the commit hash, scope, protected-path rules, and paths to all verification logs/screenshots.
   - Instruct Astra to stay strictly read-only (no edits, no disk-writing builds like `tsc -b`; use `tsc --noEmit` / `vitest run --no-cache` / `pytest`) and issue `# APPROVE_FOR_GATE_2` or `# CHANGES_REQUIRED`.
   - If `# CHANGES_REQUIRED`, send blockers back to the Programmer subagent via `send_message`, re-verify as Architect, commit clean remediation, and `run_reviewer.py resume --thread-file code_review_thread_id.txt` until **`# APPROVE_FOR_GATE_2`** with zero remaining blockers.

### 🚦 GATE 2 — Mandatory Human Release Approval
- Present a concise Gate 2 report using [gate_report_template.md](./references/gate_report_template.md) summarizing changes, protected-path cleanliness, test/QA evidence, and Astra's `# APPROVE_FOR_GATE_2` verdict with clickable links.
- **STOP and wait for explicit user approval.** Do NOT merge into `main`, tag, push, or restart live services before Gate 2 approval.

### Stage 5 — Integration, Release, Cleanup & Post-Merge Verification
Only after explicit Gate 2 approval:
1. Verify `main` HEAD matches the expected merge base and the worktree is clean.
2. Merge via `--no-ff` into `main` and create an annotated semantic version tag (`vX.Y.Z-<slug>`).
3. Write `RELEASE_NOTES_<tag>.md` using [release_notes_template.md](./references/release_notes_template.md).
4. Remove temporary worktree (`git worktree remove`) and merged local feature branch (`git branch -d`).
5. Rebuild production artifacts on `main` (if applicable), rerun full post-merge test & lint verification on `main`, and restart + smoke-test local services if deployed locally.
6. **Remote push rule**: Push to remote (`git push origin main <tag>`) **ONLY** when the user explicitly requests pushing.

---

## Quick Verification Checklist (Every Stage)
- [ ] Current role, task scope, acceptance criteria, and completion status stated clearly.
- [ ] Every Astra review run verified zero unexpected git mutations in the target repo.
- [ ] Both `APPROVE_FOR_GATE_1` and `APPROVE_FOR_GATE_2` archived in `<run_dir>`.
- [ ] Unverified features are never marked complete; confirmed product requirements are never silently altered.
