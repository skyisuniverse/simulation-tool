# Git Versioning

[Simulation Tool (Github Project): Setup git-versioning for CAD-model generation](https://github.com/users/skyisuniverse/projects/4?pane=issue&itemId=340051707&issue=skyisuniverse%7Csimulation-tool%7C37)

- [ ] Study the existing reasoning & generation process for CAD-models in Antigravity
- [ ] Define, what we want to git-version (obvious for files, what about reasoning itself?)
- [ ] Define the scalable implementation of git-versioning for CAD-model generation (files & possibly reasoning?) in Antigravity (the implementation way that could be done once & applied across different dialogs within Antigravity?)

----

- Each dialog in antigravity should be a git repo by default
- Results of a text prompt (all generated files: .py, images, etc.) during a 3D CAD Model generation should be commited (the resulting overall commit, that is created as a result of a fully executed single text-prompt)
- If possible, all files generated during intermediary steps should be commited also (during generation, there are agent reasoning steps: `Worked for 7m`, `Worked for 13m`, `Worked for 1m`, `Worked for 22s`) 

As a result we could have:

- **Commit** with results **of a** (fully executed) finished **text-prompt**
- **Commits** with results **of intermediary reasoning steps**

It would also be nice if we could have a certain changelog template and changelog generation for CAD-models with clean git history.
- Changelog structure:
  - Each Release represents a certain text-prompt and contains:
  - Commit of a fully-executed text-prompt
  - Commits of each intermediary reasoning step (with summary)

----

Each design has a lot of parts (in the code). E.g. starship has 247 parts. Can those be stored separately and in assembled state?

---

Text promt:

```
When creating 3D CAD-models in Antigravity (https://antigravity.google/) with text-to-cad (https://www.texttocad.dev/) I want:

- each dialog (folder) to be a git repository 
- all generated results to be committed with a git commit and summary in commit message:
  - Commit of a fully-executed text-prompt 
  - Commits of each intermediary reasoning step (with summary) (e.g. `Worked for 7m`, `Worked for 13m`, `Worked for 1m`, `Worked for 22s`)
```
