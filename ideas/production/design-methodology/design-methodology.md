# Design methodology

## Combining integrated products (CAD Models) with/from components

From conversation with Gemini on [combining CAD models in Antigravity with a prompt](https://share.google/aimode/6T4kEVyHIpaYwV50t)

> I have two CAD models generated in Antigravity with text-to-cad - of a Starship (booster) and of a Raptor 3 engine. The CAD model of Booster has somewhat simplified raptor 3 components, while the separate Raptor 3 CAD model is much more complex and has more and better details. Is it possible to import the separate Raptor 3 CAD model into the CAD model of a Booster and compose all booster's engines of it? By running a prompt? If not, how?

Yes, you can do this directly with a prompt in Antigravity.

Because the **text-to-cad** skill works by writing Python scripts (using the `build123d` library) for each model in your workspace, Antigravity can import your detailed Raptor 3 script as a Python module inside your Booster assembly script and arrange all 33 engines.

### How to do it via Prompt

In your Antigravity chat, reference both existing files (using `@` or by naming their paths) and tell the agent to swap the parts:

> *"Look at @raptor3.py and @booster.py. Import the detailed Raptor 3 model function from @raptor3.py into @booster.py, remove the simplified engines, and replace all 33 Booster engines with instances of the detailed Raptor 3 model (3 central gimbaled, 10 inner ring, and 20 outer ring)."*

### Important Caveats & Tips

- **Scale and Origin Alignment**: Your Raptor 3 model and Booster model might have different coordinate origins (e.g., Z=0 at the nozzle exit vs. the injector dome) or slightly different scales. If the engines appear floating or upside down in the viewer, follow up with a prompt telling Antigravity to check the bounding boxes and align the Raptor 3 mounting plane to the Booster's aft thrust dome.

- **Performance & Memory**: Duplicating a complex B-rep model 33 times in `build123d` can take a bit of time to compute and render. If the viewer becomes sluggish or times out, ask Antigravity to:
	- Reuse a single compiled solid instance (`copy()` or `Pos(...) * raptor_solid`) rather than recalculating the Raptor 3 geometry 33 separate times in a loop.
	- Keep a toggle parameter at the top of `booster.py` (e.g., `HIGH_DETAIL_ENGINES = True`) so you can switch back to fast placeholders while editing other parts of the rocket.

### Alternative: External CAD Assembly

If the combined 33-engine script becomes too heavy for the local `text-to-cad` server to render smoothly, you can ask Antigravity to export both models as **STEP** files (`cad model export`) and assemble them using circular patterns in dedicated CAD software like Fusion, FreeCAD, or SolidWorks.

If you run into issues, let me know:

- The **exact filenames** or code structure of your two models
- Any **alignment or performance errors** you see in the viewer

I can help write the exact Python assembly snippet to position the 33 engines cleanly.

## [Antigravity & Text-to-cad] Workflow for composing integrated products’ CAD models with separate components’ CAD models

From conversation with Gemini on [Antigravity & Text-to-cad workflow for composing integrated products’ CAD models with separate components’ CAD models](https://share.google/aimode/6T4kEVyHIpaYwV50t)

> I want a workflow with antigravity and text-to-cad for composing integrated products’ CAD models with separate components’ CAD models. What would be the best way to do it?

**The best workflow is a modular "Bottom-Up Assembly" architecture using a shared parameters file and standardized mounting interfaces.**

Because Antigravity executes code in a local workspace and `text-to-cad` builds geometry via Python (`build123d`), treating your CAD project like a modular software repository prevents alignment bugs, keeps rendering fast, and lets you swap high- and low-detail parts seamlessly.

### 1. Organize Your Workspace Structure

Set up a clean directory structure so Antigravity always knows where parts live and how they connect:

```
project_root/
├── params.py          # Single source of truth for dimensions & mounting coordinates
├── components/        # Individual sub-models
│   ├── raptor3.py
│   └── grid_fin.py
└── assembly.py        # Top-level product combining the components
```

### 2. Establish a Shared `params.py` File

Before generating components, have Antigravity create a `params.py` file containing shared dimensions (e.g., `BOOSTER_DIAMETER`, `ENGINE_MOUNT_RADIUS`, `NOZZLE_HEIGHT`).

- **Why it helps**: When both `raptor3.py` and `assembly.py` import values from `params.py`, a component will never accidentally outgrow its mounting bay.

### 3. Enforce a "Datum Interface" Rule for Every Component

When prompting Antigravity to generate a standalone component (like an engine, valve, or wheel), give it a strict origin rule:

> *"Generate @components/raptor3.py. Ensure the top mounting flange is 
centered at (0, 0, 0) facing +Z, and expose a 
build_raptor3(detail='high') function that returns a single 
build123d Compound or Solid."*

- **Standardized Origin (0, 0, 0)**: Placing the mating face at the origin means assembly.py only needs to move the part to the mounting point—no bounding-box math or guesswork required.

- **Level of Detail (detail='low' | 'high')**: Having every component function accept a `detail` flag lets you build the main assembly quickly using lightweight proxy shapes (`detail='low'`), and only flip to `detail='high'` for final inspection or export.

### 4. Build the Top-Level `assembly.py`

Once your components are verified individually in the text-to-cad viewer, prompt Antigravity to wire them together:

> *"In @assembly.py, import build_raptor3 from @components/raptor3.py. Instantiate the geometry once, then place copies at the mounting coordinates defined in @params.py using Pos() and Rot() transformations."*

- **Compute Once, Place Many**: Always instruct Antigravity to call `part = build_component()` **once** outside of loops, and use lightweight spatial transformations (`Location` / `Pos`) to array it. Re-running boolean operations inside a 33-iteration loop will stall the kernel.

### 5. Use Antigravity Rules to Automate This

To avoid repeating these instructions in every prompt, save a `.antigravity/rules.md` (or workspace rule) in your project folder:

- *"All CAD components must be placed in components/ and expose a build_<name>(detail='high') function."*
- *"Every component's primary mating face must sit at (0, 0, 0)."*
- *"Assemblies must instantiate a component once and use Location transforms for repeated instances."*

If you'd like, tell me:

- The **type of product** you are designing (robotics, aerospace, consumer electronics, etc.)
- How many **sub-assemblies** you plan to include

I can generate a starter `params.py` and **workspace rule template** tailored to your project.

## Versioning CAD models with Text-to-cad & Antigravity

From conversation with Gemini on [versioning CAD models](https://share.google/aimode/6T4kEVyHIpaYwV50t)

> - I don’t want to mess up the existing CAD models. Ideally, it’d be nice to have them versioned and be able to roll back to any specific point in AI chat in antigravity
> - In order to keep things safe, I thought of making a copy of the CAD-model folder before making any changes, and trying things out in a newly copied folders imported to antigravity. What would be the best way to do it?
>
> existing folder structure:
>
> - test-text-to-cad-starship/
>   - test-text-to-cad-starship/src
>   - test-text-to-cad-starship/tmp
>
> - test-text-to-cad-raptor-3-sea-level/
>   - test-text-to-cad-raptor-3-sea-level/src
>   - test-text-to-cad-raptor-3-sea-level/tmp
>
> - test-text-to-cad-raptor-3-rvac/
>   - test-text-to-cad-raptor-3-rvac/src
>   - test-text-to-cad-raptor-3-rvac/tmp

**Use Git inside a single unified workspace folder instead of manually copying directories.**

Manually copying folders breaks Python import paths, duplicates temporary build files (`tmp/`), and forces you to re-context Antigravity every time. Because `text-to-cad` models are pure Python code, **Git** lets you snapshot, branch, and roll back to any exact point in your chat history while keeping your original three folders completely untouched.

### Step 1: Create a Safe Assembly Workspace (Keeping Originals Untouched)

Create one new parent folder for your integrated Starship project and copy only the `src/` code from your three existing projects into it:

```
starship-integrated/              <-- Open THIS folder in Antigravity
├── .gitignore                    <-- Ignores tmp/ and CAD exports
├── components/
│   ├── raptor3_sl.py             <-- Copied from test-text-to-cad-raptor-3-sea-level/src/
│   └── raptor3_rvac.py           <-- Copied from test-text-to-cad-raptor-3-rvac/src/
├── starship.py                   <-- Copied from test-text-to-cad-starship/src/
└── tmp/                          <-- Fresh scratch folder for viewer renders
```

- Your original `test-text-to-cad-*` folders stay completely untouched as cold backups.
- All components now live in one workspace, so Antigravity can import `components.raptor3_sl` directly without cross-folder path hacks.

### Step 2: Initialize Git & Automate Checkpoints via Antigravity

Once you open `starship-integrated/` in Antigravity, ask the agent to set up version control and commit after every successful generation:

> *"Initialize a Git repository in this workspace. Add tmp/, __pycache__/, \*.step, and \*.stl to .gitignore so we only version our clean Python CAD code. Make an initial commit called baseline: imported standalone models."*

### Step 3: How to Roll Back to Any Point in Chat

With Git active, you have two ways to experiment safely and undo mistakes:

1. **Prompt-Driven Checkpoints (Easiest)**:

    Add this rule to your Antigravity instructions or prompt:

    > *"After every successful CAD modification that renders cleanly, run git add -A && git commit -m '<short summary>'."*

    If a prompt messes up your geometry three steps later, simply tell Antigravity:

    > *"Show me the git log --oneline and revert the workspace back to the commit where the 33 sea-level engines were aligned."*

2. **Experimental Branches for Risky Changes**:

    Before trying a major refactor (like swapping all 33 engines or adding gimbal mounts), tell Antigravity:

    > *"Create and switch to a new git branch called feat/detailed-raptors before editing starship.py."*

    If the experiment fails, switch back to `main` and your working model is instantly restored.

### Quick Summary of Why This Beats Folder Copying


| Approach | Rollback Granularity | Disk Space | Import Paths |
| :--- | :--- | :--- | :--- |
| **Copying Folders** | Only between manual copies | Bloated (`tmp/` meshes copied) | Fragile relative paths (`../../`) |
| **Unified Folder + Git** | Every single prompt/turn | Tiny (tracks `.py` text only) | Clean local imports (`components/...`) |

If you'd like, share the **filenames inside each `src/` folder** (or paste the main build function names), and I can give you the exact single prompt to set up `starship-integrated/`, initialize Git, and wire the first assembly together.

----

## Considerations

> ### 3. Enforce a "Datum Interface" Rule for Every Component

This looks too complex and requires micro-control. I’d like to keep the workflow simple so that any user can compose integrated products from components CAD models just with text prompt. Consider something like:

1. Generating a design of the entire product (e.g. a car, a rocket, etc.)
2. Generating designs of components
3. Combining CAD models of the components into the CAD model of the integrated product (preferably, with a script)


...

- [ ] Analyze the above described, define dos and donts, test

---

## ToDoS

- [ ] The above described can serve as a starting point for considerations and analysis. What we need is a c
  - [ ] First implement Git with text-to-cad & antigravity (with checkpoints & easy rollbacks)
  - [ ] Define, what to implement next
  - [ ] Iterate until proper programmatic version-controlled text-prompt based integration of components CAD into integrated products CAD
