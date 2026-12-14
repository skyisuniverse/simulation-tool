# OMP

https://omp.sh/

https://github.com/can1357/oh-my-pi

---

From converastion with Gemini on [what is omp](https://share.google/aimode/eTt5l30e9TFhaoU8h)

[omp](https://omp.sh/) (short for **Oh My Pi**) is **an open-source, terminal-based AI coding agent developed by Can Bölük and [Stencil Labs](https://stencil.so/)**. Originally forked from Mario Zechner's minimal coding agent [Pi](https://pi.dev/), `omp` takes a "batteries-included" approach by wiring full IDE capabilities directly into a command-line agentic harness.

## Core Architecture & Features

- **Native Rust Core**. Unlike agents that shell out to dozens of external CLI utilities, omp runs on an ~80,000-line native Rust engine paired with a TypeScript extension layer for fast execution across macOS, Linux, and Windows.
- **IDE-Grade Tooling (LSP & DAP)**. It natively integrates the Language Server Protocol (14 LSP operations) for accurate symbol definitions, cross-file refactoring, and live diagnostics, alongside the Debug Adapter Protocol (28 DAP operations) to attach to binaries and inspect stack traces.
- **Hash-Anchored & AST Edits**. Instead of fragile text replacement, omp uses hash-anchored edits (which reject stale patches and cut output token usage) and tree-sitter AST editing to apply atomic, verified file changes.
- **Multi-Provider & Role Routing**. It connects to over 60 LLM providers—including OpenAI, Anthropic, Google, DeepSeek, Groq, OpenRouter, GitHub Copilot, and local runners like Ollama—and lets you assign different models to specific roles such as planning, execution, and code review.
- **Built-In Subagents & Automation**. It ships with over 30 built-in tools, including parallel subagents for fanning out tasks, persistent Python/JavaScript execution environments, native browser automation, and cross-session memory ("Hindsight").

## Installation

You can install the CLI on macOS or Linux via the [official omp.sh installer](https://omp.sh/) or common package managers:

- **Shell script**: `curl -fsSL https://omp.sh/install | sh`
- **Homebrew**: `brew install can1357/tap/omp`
- **Bun**: `bun install -g @oh-my-pi/pi-coding-agent`
- **Windows (PowerShell)**: `irm https://omp.sh/install.ps1 | iex`

If you'd like to explore further, I can help with:

- **Model & provider configuration** (connecting API keys, subscriptions, or local Ollama models)
- **Comparison with other CLI agents** (such as Claude Code, Pi, or OpenCode)
- **Workflow setup** (using LSPs, subagents, or importing rules from Cursor/Claude)

Let me know which area you want to dive into!
