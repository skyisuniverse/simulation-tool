# Workspace agents rules

From conversation with Gemini on [antigravity workspace agents rules](https://share.google/aimode/B2RCEJV5RCtLkcbZR)

In Google Antigravity, **workspace rules are project-specific Markdown files (`AGENTS.md`, `GEMINI.md`, or `.agents/rules/*.md`) placed in your repository or workspace folder to give AI agents persistent coding standards, architectural constraints, and instructions.** Unlike global rules (which live in `~/.gemini/` and apply to every project on your machine), workspace rules only apply to that specific project and are meant to be committed to version control for team sharing.

## Workspace Rule Locations & Discovery

Antigravity automatically discovers rules from your workspace folder and any parent directories up to the repository root:

- **Always-active root files**. `<workspace>/AGENTS.md` or `<workspace>/GEMINI.md` (requires no YAML frontmatter; loaded into every session).
- **Always-active `.agents` files**. `<workspace>/.agents/AGENTS.md` or `<workspace>/.agents/GEMINI.md` (requires no YAML frontmatter).
- **Modular & triggered rules**. `<workspace>/.agents/rules/*.md` (legacy `.agent/rules/*.md` is also supported). These files require YAML frontmatter to control when and how the rule activates (e.g., always on, model-triggered, or scoped to specific file globs).
- **Custom rule manifests**. `<workspace>/.agents/rules.json` allows you to include rules from nested subdirectories (since `.agents/rules/` only scans one level deep by default) or share rules across repositories.

*(Note: Antigravity does not automatically load rules from subfolders below your active workspace folder.)*

## How to Create & Manage Them

- **Via the UI**. Open the agent side panel, click the **`...` menu > Customizations > Rules**, and select **`+ Workspace`**.
- **Via the filesystem**. Manually create AGENTS.md in your project root or add Markdown files inside `.agents/rules/`.
- **Inspecting active rules**. Check **Project Settings** (or the Customizations panel) to see which rules are currently loaded and how much of the **20,000-token combined rules budget** (24 KB ceiling per file) they consume.

## Advanced Features

- **File includes**. Use `@[Label](path/to/file.md)` inside a rule to inline another Markdown file's contents directly into the agent's context.
- **Canonical file pointers**. Use `@filename` (e.g., `@src/db/schema.ts`) to give the agent an exact path reference without bloating the rule's token count.

Check out the [Google Antigravity Rules Documentation](https://antigravity.google/docs/rules/) for exact YAML frontmatter keys and activation mode examples.

Would you like examples of **YAML frontmatter triggers** for **`.agents/rules/*.md`**, or a starter **`AGENTS.md`** **template** tailored to a specific stack (such as TypeScript/Next.js or CAD scripting)?
