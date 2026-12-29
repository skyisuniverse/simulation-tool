# Swarm (Antigravity)

## Swarm

From conversation with Gemini on [swarm in antigravity](https://share.google/aimode/rN99hY6xAERCKUZ7c)

**Swarm (`/swarm`)** is **a parallel multi-agent orchestration feature** in [Google Antigravity](https://antigravity.google/docs/swarm/) that turns a single prompt into a coordinated team of specialized AI agents working simultaneously across isolated Git worktrees.

Instead of one agent working sequentially—which often causes context bloat and slow execution on large codebases—`/swarm` splits independent parts of a task across separate context windows and verifies the results before merging.

### How a Swarm Works

- **Coordinator**. Your main conversation becomes the coordinator. It breaks down your goal, assigns strict file or directory ownership so edits never collide, and spawns workers.

- **Parallel Workers**. Named worker agents execute sub-tasks simultaneously in their own isolated copies of the repository.

- **Adversarial Verifier (`@verifier`)**. Dedicated verifier agents audit diffs, challenge assumptions, and run test suites before changes are finalized.

- **Shared Message Board**. All agents communicate via @mentions on an append-only board. Idle agents sleep on the board at **zero token cost** and wake up immediately when tagged.

- **Mix-and-Match Models**. You can pin different models to different roles—for example, using a heavy reasoning model like Gemini 4 Carbon for the coordinator and `@verifier`, while assigning faster models like Gemini Helium or Hydrogen to routine worker edits.

### Live Monitoring & Controls

- **Swarm UI & CLI Board**. In the Antigravity desktop app, you can open the Swarm side pane; in the CLI, you can view the live full-screen terminal board using `/swarm board` or `Alt+S`.

- **Interactive Views**. You can read agent debates in the **Board** feed, inspect live tool calls or steer individual agents in the **Members** roster, and scrub through the execution timeline in the **Graph** tab.

### When to Use `/swarm` vs. Other Modes

| Command / Mode | Execution Style | Best Used For |
| :--- | :--- | :--- |
| `/swarm` | Parallel workers + shared board | Independent tasks across files/packages (e.g., multi-package migrations, writing tests across modules, parallel debugging) |
| **Orchestrator** | Sequential planner + executor pair | Dependent, step-by-step changes where deep reasoning and lower quota usage matter |
| `/teamwork` | Milestone pipeline (Critic, Challenger, Auditor) | Long-horizon, multi-day projects requiring upfront scoping and formal audit gates |
| `/boost` | Layered hypothesis hierarchy | Hard algorithmic bugs or tricky single-area refactors |

*Note on usage*: Because multiple agent loops run concurrently, `/swarm` consumes your plan's quota significantly faster than a standard single-agent chat.

Would you like to see **example `/swarm` prompts** for structuring parallel tasks, or tips on **optimizing model assignments** to minimize quota burn on your plan?

## Swarm workflow

From conversation with Gemini on [swarm workflow](https://share.google/aimode/equiRXWNZJvDkZYQT)

> Describe a workflow for using swarm in Antigravity

A typical `/swarm` workflow in [Google Antigravity](https://antigravity.google/) moves through

- **decomposition**, 
- **isolated parallel execution**, 
- **cross-agent verification**, 
- and **clean merge**

—keeping your main branch untouched until the entire team passes checks.

Here is how a session flows from start to finish:

### 1. Define Clear Boundaries in Your Prompt

Because `/swarm` thrives on parallel independence, start by specifying non-overlapping modules, directories, or roles.

- **Run the command**: Type `/swarm` followed by your goal and explicit boundaries.
- *Example:* `/swarm Refactor our codebase to modularize the FEA, CFD, and Thermal pipelines into independent packages under /engines/, add unit tests for each, and verify all interfaces against shared/schema.ts.`

### 2. Coordinator Decomposition & Role Assignment

Your primary chat session becomes the Coordinator. Before any code is written, it:

- Maps out the dependency graph and assigns **strict file/directory ownership** so workers never overwrite each other's changes.

- Spawns named workers (e.g., `@fea-worker`, `@cfd-worker`, `@thermal-worker`) and an adversarial `@verifier` in separate, isolated Git worktrees.

- Assigns models by role if configured (e.g., using a heavier reasoning model for the Coordinator and `@verifier`, and fast models for the workers).

### 3. Parallel Execution & Board Coordination

Workers begin coding simultaneously in their isolated worktrees while communicating on the append-only **Shared Message Board**:

- **Zero-Cost Sleep**: When a worker finishes a step or waits on an interface spec, it sleeps at zero token cost until `@mentioned`.

- **Interface Syncing**: If `@fea-worker` updates a shared type or API signature, it posts an update tagging `@cfd-worker` and `@thermal-worker` so they wake up and adapt immediately.

- **Live Steering**: You can open the Swarm side pane (or press `Alt+S` / run `/swarm board` in CLI) to watch the **Board** feed, inspect live tool calls in **Members**, or send a direct message to steer a specific worker mid-run.

### 4. Adversarial Verification (`@verifier`)

Once workers mark their sub-tasks complete, `@verifier` wakes up to audit the combined work:

- Inspects all worktree diffs against your original prompt and architectural rules.

- Runs build scripts, linters, and test suites across the isolated branches.

- If a test fails or an edge case is missed, `@verifier` tags the responsible worker on the board with the failure log. That worker wakes up, fixes the issue, and re-submits.


### 5. Review & Merge

After `@verifier` signs off:

- The Coordinator summarizes all changes, test results, and any unresolved warnings.
- You review the unified diff in the Antigravity review pane and merge the validated worktrees back into your main working branch.

Would you like a **ready-to-use `/swarm` prompt template** tailored for multi-file engineering or CAD-to-code repositories, or a breakdown of how to **configure model routing** per agent role?
