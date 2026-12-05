# Hover Perch — project summary

**A desk-edge clamp that hangs your headphones in mid-air, past the edge of the
desk.** Three printed parts, one printed thread, no screws, tape, glue or metal
hardware.

![Hover Perch on a desk edge](renders/hero.png)

## The idea

A headphone stand normally sits *on* the desk, so the headphones do too. Hover
Perch grips the desk **edge** instead, and its arm arches out over the drop. The
headphones hang from a bar under that arch, in the empty air beside the desk: the
desk carries the clamp, the clamp carries the arch, the arch carries the
headphones — nothing is underneath them. The clamp sits entirely outboard, so the
arch never crosses back over the working surface.

## How it works

| Part | Volume | Job |
|---|---|---|
| Body | 280.7 cm³ | Spine, upper jaw, fixed M16 nut, arched arm, hanging bar |
| Jaw | 12.2 cm³ | Dovetail-guided plate pressing the desk underside |
| Screw | 18.7 cm³ | Printed M16 × 4 trapezoidal thumbscrew, 12-lobe knob |

The screw threads through a 28 mm nut printed into the fixed spine and pushes the
sliding jaw up, so thread engagement stays constant across the whole 20 mm
desk-thickness range. No tools to assemble, no fasteners to lose.

| | |
|---|---|
| Desk thickness | 15 – 35 mm |
| Reach past the edge | 150 mm |
| Bar span / height below top | 140 mm / 28 – 40 mm |
| Rated load | 2.0 kg |
| Envelope | body 236 × 140 × 183 mm; assembly 206 mm tall at full travel |

## Engineering

Every member sits at least **6× inside** its allowable at rated load (arch root
0.78 MPa vs 12 MPa, bar 1.20 MPa, thread shear 0.63 MPa). The real check is
tipping: the 144 mm outboard load needs 35 N of extra reaction to lift the upper
jaw, against ~223 N of preload from a thumb-and-finger pinch — a 6.4× margin. The
4.67° lead angle is below the 11.7° friction angle, so the clamp self-locks.

## Print package

Sliced and shipped: **0.20 mm layers, 3 walls, 20 % gyroid, 5 mm outer brim, no
supports — 146.7 g, 700 layers, 11 h 40 min** on a 250 × 250 mm bed. The body
prints on its side so the arch lies in the layer plane: every arch layer is a
continuous loop, there is nothing to support, and the layer lines run along the
bending stress. The `.3MF` contains that G-code and opens on a clean OrcaSlicer
install using stock presets.

## Files

`out/step/` and `out/stl/` (parts, assembly, print plate) · `out/3mf/Hover_Perch_plate.3mf`
(sliced) · `out/gcode/plate_1.gcode` · `renders/hero|exploded|studio.png` ·
`shots/slicer_preview|prepare|support.png` · `design/feature_tree.png` ·
`README.md`, `design/DESIGN_SPEC.md`, `design/CALCULATIONS.md` ·
`Hover_Perch_writeup.pdf` · `Hover_Perch_submission.zip`.

## Made with

Geometry is fully procedural: **build123d 0.13** (+ bd_warehouse) builds body,
jaw, screw, assembly and both exports from one script; **OrcaSlicer 2.5** CLI with
a generated vendor bundle does the slicing deterministically; **Blender 5.3
Cycles on CPU** renders the images. Every dimension is a named constant, so the
model is one edit from a thicker desk range or a longer reach.

## Limits

Not physically printed — clearances (0.4 mm thread, 0.3 mm dovetail) target a
well-tuned FDM machine. Clamp force assumes PLA on PLA; and like any C-clamp it
wants a solid desk edge, not hollow-core or glass.
