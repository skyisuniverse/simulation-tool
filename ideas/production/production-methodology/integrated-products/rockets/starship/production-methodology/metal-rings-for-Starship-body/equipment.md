# Equipment for production of Starship Metal Rings

From conversation with Gemini on [Equipment for Starship Metal Rings](https://share.google/aimode/3YpN3aouLLyPzBoxw)

> > Yes, SpaceX bends—specifically roll-forms—flat stainless steel sheets into 9-meter-diameter cylindrical rings for the Starship body.
>
> What equipment do they use for it?

To produce the 9-meter-diameter Starship rings, SpaceX uses **commercial-off-the-shelf (COTS) industrial plate rolling and coil-processing machinery**—primarily from Italian manufacturer [IMCAR](https://imcar.it/en/who-we-are/)—combined with custom automated welding and handling jigs.

Instead of commissioning bespoke aerospace tooling, SpaceX adapted heavy-duty tank and silo fabrication equipment used in the dairy, brewing, and industrial storage industries.

## 1. Coil Unrolling, Leveling & Shearing Line

Before bending, the raw 304L stainless steel coil (approx. 1.83 meters wide and ~4 mm thick) passes through an integrated coil-processing line:

- **[Motorized Decoiler / Mandrel](./Motorized-Decoiler-(Mandrel).md)**: Holds the multi-ton steel roll and feeds it into the line.
- **[Multi-Roll Straightener / Leveler](./Multi-Roll-Straightener-(Leveler).md)**: Flattens the steel strip to remove "coil set" (the natural curvature from being wound into a roll) so it feeds accurately.
- **[Industrial Guillotine Shear](./Industrial-Guillotine-Shear.md)**: Cuts the flattened sheet cleanly to the exact ~28.3-meter circumference length needed for a 9-meter ring.

## 2. Plate Rolling Machine (The Bender)

- **[IMCAR](https://imcar.it/en/) 3-Roll / 4-Roll Plate Bending Machine**: SpaceX utilizes heavy-duty hydraulic plate rollers (such as IMCAR vertical and horizontal rolling systems).

- **How it works**: The flat sheet is fed between hardened steel pinch and bending rolls. By adjusting the hydraulic position of the side/bottom rolls, the machine induces a uniform, continuous curve along the entire 28.3-meter strip. Because 9 meters is massive compared to standard industrial tanks, the machine uses overhead or side support arms/scaffolding to prevent the thin ~4 mm steel ring from collapsing or ovalizing under its own weight as it exits the rollers.

## 3. Automated Seam & Girth Welding Equipment

Once rolled into a circle, the ring moves to specialized welding stations:

- **Longitudinal Seam Welder**: Clamps the two ends of the rolled sheet together in a rigid copper-backed jig and uses automated **Tip TIG / Laser-Hybrid welding** to fuse the vertical butt joint.

- **Planishing / Seam Roller**: Flattens and cold-works the vertical weld bead so the ring has uniform thickness and strength.

- **Automated Girth-Welding Turntables & Robotic Arms**: Stacked rings (3 to 5 high) are placed on motorized rotating turntables (positioners). As the stack rotates, stationary or robot-mounted welding heads (such as FANUC robotic arms) lay down continuous horizontal welds to join the rings together.

(Note: For non-cylindrical parts like stringers, brackets, and nose cone petals, SpaceX also uses **[AMADA](https://www.amada.com/america/) press brakes** and large **hydraulic stamping/stretch-forming presses**.)

If you're exploring this for your own fabrication or CAD modeling workflows, we can dive into:

- **Vertical vs. horizontal plate rolling** (how vertical rolling avoids gravity distortion on large-diameter thin rings)
- **DIY or scaled-down roll-forming setups** for smaller cylindrical tanks
- **Fixturing and tack-welding jigs** used to keep thin-walled rings perfectly circular before final welding
