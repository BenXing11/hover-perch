# Hover Perch

**A desk edge clamp that hangs your headphones in mid-air, past the edge of the desk.**

Three printed parts. One printed thread. No screws, tape, glue or metal hardware.

![Hover Perch on a desk edge](renders/hero.png)

---

## The idea

Every headphone stand obeys the same rule: the desk has to hold it up. A stand is a
post you put *on* the desk, so the headphones sit on the desk too,  exactly where
you don't want them.

Hover Perch inverts the rule. It is a C-clamp that grips the **edge**, and its arm
arches out into the empty space *beside* the desk. The headphones hang from a bar
under that arch, so the pair floats in the gap between the desk top and the arm:
the desk carries the clamp, the clamp carries the arch, and the arch carries the
headphones. Nothing is underneath them.

That gap is the whole point. From sitting height you see the desk, then a shadow,
then your headphones hanging in clear air with the floor visible behind them. The
clamp is outboard of the edge, so the arch never crosses back over the desk and
never blocks the surface you work on.

---

## How it works

Three printed parts, one moving joint, one moving thread.

| | Part | Job |
|---|---|---|
| 1 | **Body** — 280.7 cm³ | Spine gripping the edge, upper jaw on the desk top, fixed M16 nut, arched arm, pendant, hanging bar |
| 2 | **Jaw** — 12.2 cm³ | Dovetail-guided plate that presses the desk underside |
| 3 | **Screw** — 18.7 cm³ | Printed **M16 × 4 trapezoidal** thumbscrew with a 12-lobe knob |

The screw threads into a 28 mm nut printed into the fixed spine and pushes the
sliding jaw upward. Thread engagement is therefore **constant over the entire 20 mm
desk-thickness range** — the screw never runs out of thread or bottoms out, which is
why the clamp has no cam lever: a cam's clamping force collapses as the desk gets
thinner, and this one doesn't.

| Specification | Value |
|---|---|
| Desk thickness | 15 – 35 mm |
| Reach past the edge | 150 mm |
| Bar span | 140 mm |
| Bar height below desk top | 28 – 40 mm |
| Rated load | 2.0 kg |
| Envelope | body 236 × 140 × 183 mm · assembly 236 × 140 × 206 mm at full jaw travel |
| Parts / fasteners | 3 / **0** |

The clamp face is flush with the edge, so the spine sits entirely outboard: a knee
can't catch it and the arm starts from the stiffest part of the print, directly
above the clamp.

### Assembly

1. Slide the jaw's dovetail tongue up into the slot from below.
2. Thread the screw up through the nut boss until it meets the jaw's thrust pad.
3. Sit the upper jaw on the desk, slide the spine flush with the edge.
4. Turn the knob until the jaw touches the underside, then a quarter turn to preload.

Reverse to remove. No tools at any step.

---

## Engineering

Full worked numbers in [`design/CALCULATIONS.md`](design/CALCULATIONS.md).
Material allowables are deliberately conservative (12 MPa interlaminar, E = 1.8 GPa),
and every section property ignores the chamfer relief.

| Check | Result | Allowable | Factor |
|---|---|---|---|
| Arch root bending at 2 kg | 0.78 MPa | 12 MPa | **15.4** |
| Tip deflection at 2 kg | ~0.3 mm | — | — |
| Overturning: force needed / available | 35 N / 223 N | — | **6.4** |
| Thread shear (7 engaged threads) | 0.63 MPa | 20 MPa | **31.7** |
| Dovetail bearing | 0.38 MPa | 30 MPa | **79** |
| Hanging bar bending (2 kg on one cup) | 1.20 MPa | 12 MPa | **10.0** |
| Screw self-locking | λ 4.67° | φ 11.7° | **locks** |

**The failure that matters is not strength, it is tipping.** The load hangs 144 mm
outboard and tries to roll the clamp forward over the edge. The 80 mm upper jaw on
the desk top needs only 35 N of extra reaction to stay seated, against roughly
223 N of preload from a comfortable thumb-and-finger pinch — so it stays put with a
6.4× margin, and that is before friction on the desk top is counted.

The M16 × 4 thread is trapezoidal rather than V because a printed V crest chips at
this pitch; the 30° flank carries load on a face the nozzle can actually draw, and
the 4 mm lead gives 14 turns over the full travel.

---

## Print package

The printed parts are laid out on one plate, already oriented, and the plate is
sliced and saved — the `.3MF` in this repo contains the G-code for it.

![OrcaSlicer preview of the sliced plate](shots/slicer_preview.png)

| Setting | Value |
|---|---|
| Printer / bed | 250 × 250 mm, 0.4 mm nozzle (Generic Marlin, also fits P1S 256) |
| Plate extents | 236 × 226 × 140 mm |
| Material | Generic PLA |
| Layer | 0.20 mm — **700 layers** |
| Walls | **3 loops** (+ 4 top / 3 bottom shells) |
| Infill | **20 % gyroid** |
| Brim | 5 mm, outer only |
| Supports | **none** |
| Slice | **146.7 g** model filament (155.6 g with brim) · **11 h 40 min** |

### Orientation is the design decision

The body is printed **lying on its side**, so the arch lies *in the layer plane*.
Every layer of the arch is a continuous loop of the same outline: there is no
overhang to support, no bridge across the arch, and the layer lines run **along**
the bending stress instead of across it. The jaw prints on its broad face, and the
screw stands upright so its thread is a stack of concentric rings.

That is why the plate slices with **zero supports** and still has no overhang past
45°. The only place support could ever be wanted — the roof of the dovetail slot —
is a 60° self-supporting flank by design.

### Settings evidence

| Walls 3, shells 4/3 | Supports off |
|---|---|
| ![Strength panel](shots/slicer_prepare.png) | ![Support panel](shots/slicer_support.png) |

> The Preview panel's on-screen mass field is recomputed by the GUI from its own
> default profile and can disagree with the slice. The authoritative numbers are the
> ones the shipped G-code and `Metadata/slice_info.config` carry: **146.7 g,
> 700 layers, 11 h 40 min** — which is also what the Line Type breakdown adds up to.

---

## Deliverables

| Requirement | File |
|---|---|
| `.STEP` models | [`out/step/body.step`](out/step/body.step) · [`jaw.step`](out/step/jaw.step) · [`screw.step`](out/step/screw.step) · [`hover_perch_assembly.step`](out/step/hover_perch_assembly.step) |
| `.STL` models | [`out/stl/`](out/stl) — body, jaw, screw, assembly, and the pre-arranged **print plate** |
| Slicer file (sliced) | [`out/3mf/Hover_Perch_plate.3mf`](out/3mf/Hover_Perch_plate.3mf) — G-code, thumbnails and presets inside |
| Slicer screenshots | [`shots/slicer_preview.png`](shots/slicer_preview.png) · [`slicer_prepare.png`](shots/slicer_prepare.png) · [`slicer_support.png`](shots/slicer_support.png) |
| G-code | [`out/gcode/plate_1.gcode`](out/gcode/plate_1.gcode) |
| CAD renders (3) | [`renders/hero.png`](renders/hero.png) · [`renders/exploded.png`](renders/exploded.png) · [`renders/studio.png`](renders/studio.png) |
| Project thumbnail (16:9) | [`renders/thumbnail.png`](renders/thumbnail.png) — 1600 × 900, for the submission card |
| CAD feature tree | [`design/feature_tree.png`](design/feature_tree.png) |
| Write-up | this file, [`design/DESIGN_SPEC.md`](design/DESIGN_SPEC.md), [`design/CALCULATIONS.md`](design/CALCULATIONS.md) |

This write-up is also a print-ready PDF, [`Hover_Perch_writeup.pdf`](Hover_Perch_writeup.pdf),
sitting next to this file. The graded files are also packaged together —
`submission/` mirrors this layout, and `Hover_Perch_submission.zip` (24.7 MB) is
that folder ready to upload.

![Exploded view](renders/exploded.png)

The `.3MF` opens on a clean OrcaSlicer install without the Setup Wizard: it is
relabelled to stock presets (`Generic Marlin Printer` / `MyMarlin 0.4 nozzle` /
`0.20mm Standard @MyMarlin` / `Generic PLA @System`), and the project-specific
overrides live in `different_settings_to_system` so opening it re-slices to the same
146.7 g result.

---

## How it was made

All geometry is **procedural** — no manual modelling, no downloaded models, nothing
carried into the hack window.

| Stage | Tool |
|---|---|
| Solid model | **build123d 0.13** + **bd_warehouse 0.4** (`cad/hover_perch.py`) — one script builds body, jaw, screw, assembly, STEP and STL |
| Plate layout | `cad/make_plate.py` — lays the three parts out on the 250 mm bed and exports the plate STL |
| Slicing | OrcaSlicer 2.5 **CLI** with a generated self-contained vendor bundle (`slicer/make_vendor.py`) — deterministic, no GUI automation |
| Portability pass | `slicer/finalize_3mf.py` — relabels to stock presets, injects overrides |
| Renders | Headless **Blender 5.3, Cycles on CPU** (`renders/render.py`) — no GPU required |

Every dimension is a named constant at the top of `cad/hover_perch.py`, so the model
is one edit away from a thicker desk range, a longer reach, or a wider bar. The
feature tree in [`design/feature_tree.png`](design/feature_tree.png) lists each
build step with its sketch and its volume.

### Rebuild

```bash
python cad/hover_perch.py            # STEP + STL, with a clearance report
python cad/make_plate.py             # 250 mm plate STL
python slicer/make_vendor.py         # printer/process/filament bundle
orca-slicer --load-settings ... --slice 0 --export-3mf plate.3mf
python slicer/finalize_3mf.py        # relabel to stock presets
blender -b -P renders/render.py      # hero / exploded / studio
```

The script also runs an interference check on the assembly: body–jaw, body–screw and
jaw–screw all measure **0.000 cm³**, and the only overlap anywhere is a 0.2 mm
seating allowance between the upper jaw and the desk prop, which is intentional.

---

## Honest limits

- **Not printed yet.** The slice is complete and self-consistent, but there is no
  physical printer in this build. The 0.4 mm thread clearance and the 0.3 mm dovetail
  clearance are chosen for a well-tuned FDM machine; a loose machine may want +0.1 mm
  on the thread.
- **Plastic on plastic.** The clamp force and self-locking figures assume PLA on PLA
  at µ = 0.20. Wet or dusty hands, or a PETG reprint with a slicker surface, will
  change the feel but not the locking (λ is well below φ).
- **Desk edges only.** Thin hollow-core and glass tops are outside the clamp's
  comfort zone,  the same caveat as any C-clamp.
