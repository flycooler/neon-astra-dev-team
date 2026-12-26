# Neon + Astra Dev Team (Antigravity Plugin)

A reusable, **strictly opt-in** Antigravity plugin that packages a battle-tested cross-model AI engineering workflow:

- **Architect:** Gemini Neon (`Extra High`) — requirements, architecture, design convergence, isolated worktree orchestration, independent QA, and release.
- **Programmer:** Gemini Neon (`Extra High`) — isolated subagent implementing staged tasks inside a dedicated Git worktree.
- **Senior Code Reviewer:** GPT-6.3 Astra (`Extra High`, strictly `read-only` via Codex CLI) — independent cross-model **Design Review** (before Gate 1) and **Global Code & Evidence Review** (before Gate 2).
- **Two Mandatory Human Gates:** **Gate 1** (approve converged design before coding) and **Gate 2** (approve verified code before merging/tagging/deploying).

---

## How to Use (Zero Interference by Default)

Because this plugin ships **only an opt-in Skill** (no always-on `rules/AGENTS.md`), installing it globally does **not** alter normal chats or projects where you do not ask for it.

To activate it in any project, explicitly ask Antigravity:

- Chinese: `请用 neon-astra-dev-team 流程为当前项目设计并实现：<你的需求>`
- English: `Use neon-astra-dev-team to design and implement: <your requirement>`

For auditing an existing codebase first (Stage 0):
- `请先跑 neon-astra-dev-team 的 Stage 0，让 Astra 只读体检当前代码库再讨论改进方案`

---

## Turning On/Off Globally or Per Project

- **Global toggle (UI):** Open Antigravity **Customizations / Plugins** → **Neon + Astra Dev Team** → toggle enabled/disabled anytime.
- **Exclude a specific project:** Add `.agents/plugins.json` in that project's root if you ever want to explicitly disable or scope project plugins, or simply don't invoke the skill in that project.
- **Project-only mode (for collaborators who prefer opt-in per repo):** Place this folder outside `~/.gemini/config/plugins/` (for example `~/tools/neon-astra-dev-team`) and add `.agents/plugins.json` inside only the chosen repository:
  ```json
  {
    "entries": [
      { "path": "~/tools", "include_only": ["neon-astra-dev-team"] }
    ]
  }
  ```

---

## Sharing with Collaborators (e.g., Emily on Windows 11 or Linux)

This entire directory (`neon-astra-dev-team/`) is **100% self-contained and portable** (no hardcoded local paths, cross-platform Python helper script).

1. **Share via GitHub or folder copy:**
   - Initialize a Git repo inside this directory (or copy it to a dedicated repo) and push to GitHub, or zip/share the folder directly.
2. **Install on Linux / macOS:**
   ```bash
   git clone https://github.com/flycooler/neon-astra-dev-team.git ~/.gemini/config/plugins/neon-astra-dev-team
   ```
3. **Install on Windows 11 (PowerShell):**
   ```powershell
   git clone https://github.com/flycooler/neon-astra-dev-team.git "$env:USERPROFILE\.gemini\config\plugins\neon-astra-dev-team"
   ```
4. **Prerequisites for Senior Reviewer (GPT-6.3 Astra):**
   - Install OpenAI Codex CLI (`codex`) and sign in with an account that has access to `gpt-6.3-astra`.
   - Test readiness anytime:
     ```bash
     python3 ~/.gemini/config/plugins/neon-astra-dev-team/skills/neon-astra-dev-team/scripts/run_reviewer.py preflight
     ```
     *(On Windows PowerShell, use `python "$env:USERPROFILE\.gemini\config\plugins\neon-astra-dev-team\skills\neon-astra-dev-team\scripts\run_reviewer.py" preflight`.)*
   - If `codex` is not installed on a machine, the skill stops cleanly at preflight and asks before using any fallback reviewer.
