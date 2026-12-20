# atopile

https://shop.atopile.io/

https://shop.atopile.io/products/cellsim

https://github.com/atopile/cell-sim

---

## what is atopile

From conversation with Gemini on [what is atopile](https://share.google/aimode/QYFBDRFMbyffJVUYn)

atopile is a code-first hardware design language, compiler, and toolchain that lets you design circuit boards (PCBs) using declarative `.ato` files instead of starting from graphical schematics. Its core compiler is open-source (MIT license), and it pairs with an editor extension/CLI (`ato`) and layout workflows that integrate with KiCad and enterprise/Altium-adjacent pipelines.

### What It Actually Does

- **Declarative circuit definitions**: Describe modules, interfaces (like I2C, SPI, or power rails), and connections in plain text.

- **Constraints & validation**: Capture engineering intent with equations and assertions (e.g., electrical constraints) that get checked at compile time.

- **Parametric component picking & packages**: Pull modules from a package registry and select/generate discrete components and footprints automatically.

- **Software-style workflows**: Use Git diffs, branches, CI checks, and AI coding agents on text-based hardware sources, outputting BOMs, netlists, and layout/manufacturing files.

### How People Use It

- **Reusable subsystems**: Wrap power stages, sensors, or buses into modules so you don't redraw proven blocks every board.

- **Prototyping & open hardware**: Build boards via the VS Code/Cursor extension or `ato build` CLI—examples from the repo include DSP boards, smart speakers, and display drivers.

- **Team & enterprise migration**: Pair code-driven modules with existing EDA tools (KiCad for layout; enterprise workflows designed to sit alongside Altium).

For details on the platform and importing existing designs, see the [atopile — Hardware as code](https://atopile.io/) site.

If you tell me **what kind of board you're building** and **your current EDA setup** (e.g., KiCad, Altium, or agent-driven workflows), I can map out how a module would be structured and where atopile fits versus staying purely schematic-based.

## atopile vs text-to-cad for PCB design

[ideas/techstack/text-to-cad/text-to-cad-vs-atopile-for-PCB-design.md](ideas/techstack/text-to-cad/text-to-cad-vs-atopile-for-PCB-design.md)
