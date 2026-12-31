# Global agents rules

From conversation with Gemini on [global antigravity agents rules](https://share.google/aimode/yMCPZZG7ZdELPw3oV)

In Google Antigravity, global rules are persistent Markdown instructions stored in your home directory (`~/.gemini/`) that automatically apply across every project and workspace on your machine.

Instead of repeating coding preferences, architectural constraints, or communication styles in every prompt or repository, Antigravity automatically discovers these files and injects them into the agent's context.

## 1. Where Global Rules Live

You can define global rules either as single always-active files or as modular files triggered by specific conditions:

| Format | File Paths | Activation Behavior |
| :--- | :--- | :--- |
| **Standalone Global Files** | `~/.gemini/AGENTS.md`<br>`~/.gemini/GEMINI.md`<br>`~/.gemini/config/AGENTS.md`<br>`~/.gemini/config/GEMINI.md` | **Always active** on every turn. Plain Markdown; no YAML frontmatter required. |
| **Modular Global Rules** | `~/.gemini/config/rules/*.md` | **Conditional or on-demand**. Must include YAML frontmatter specifying a `trigger`. |
| **Shared Global Manifest** | `~/.gemini/config/rules.json` | Optional manifest used to register rule files from custom or nested paths outside flat directory scanning. |

*(Note: In the* Antigravity IDE *or desktop App, you can also create and edit these via the agent side panel under **`...` → Customizations → Rules → `+ Global.`)***

## 2. Trigger Types for Modular Rules (`~/.gemini/config/rules/*.md`)

When using modular files inside `rules/`, Antigravity requires YAML frontmatter at the top of the file (files without valid frontmatter are silently ignored):

```markdown
---
trigger: glob
globs: "*.py, *.scad"
description: "Python and CAD scripting conventions."
---
# My Conventions
- Always include unit annotations in variable names (e.g., `length_mm`).
```

- **`always_on`**. Injects the entire rule into the system prompt on every single turn.
- **`glob`**. Activates only when the agent reads, creates, or edits files matching the `globs` pattern.
- **`model_decision`**. Antigravity only shows the `description` to the model and loads the full file when the task matches.
- **`manual`**. Remains inactive until you explicitly `@`-mention the rule in chat (in the Antigravity App/IDE).

## 3. Precedence, Limits, and Best Practices

- **Cumulative Loading & Precedence**. Rules are additive—Antigravity combines global rules with workspace rules (`AGENTS.md`, `GEMINI.md`, or `.agents/rules/*.md` in your repo). If a global rule and a workspace rule conflict, the **more specific rule closer to the file wins**.
- **Size & Token Budgets.**
  - **Per-file cap.** Any single rule file exceeding 24 KB (24,000 bytes) is truncated.
  - **Aggregate budget.** All active global and `always_on` rules share a **20,000-token budget.** If exceeded, Antigravity demotes the largest rule files into lightweight file-path pointers so the agent only reads them when needed.
- **File Includes**. You can splice external Markdown files directly into a global rule using `@[label](path)` or reference paths without inlining them using `@filename`.
- **Quick Rule Capture (`/learn`)**. After correcting an agent's mistake during a session, you can run `/learn` in chat to have Antigravity draft a rule proposal that you can save globally or per-workspace.

If you'd like, tell me:

- What **languages, frameworks, or workflows** (e.g., TypeScript, Python, CAD scripts, git commits) you use across projects
- Whether you want **always-on** or **file-specific (`glob`)** rules

I can draft a clean starter `~/.gemini/AGENTS.md` or modular rule files for your setup.
