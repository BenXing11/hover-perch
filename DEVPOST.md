# Hover Perch — Devpost write-up

![Hover Perch on a desk edge](renders/hero.png)

## Inspiration

Every desk has the same small annoyance: headphones have nowhere to go. On the
desk they eat the space you actually work in and get knocked over; on a chair or a
monitor arm they swing, scratch, and eventually fall. Every stand we looked at
makes the same assumption — that the desk top is where things belong.

The theme was "defying gravity", and the honest version of that for a desk
accessory isn't a floating shelf. It's using the desk as an anchor and hanging the
load *past* the edge, so what you see is a pair of headphones suspended over the
floor with the desk above them. The first sketch was a perch you hover the
headphones onto, and the name stuck.

## What it does

Hover Perch is a 3D-printed C-clamp that grips the edge of a desk and carries
headphones out into the empty air beside it.

The spine sits flush with the edge, entirely outboard, and an arched arm reaches
150 mm past it. A 140 mm bar hangs 28–40 mm below the desk top, so the headphones
float in the gap with nothing underneath them. A printed **M16 × 4 trapezoidal
thumbscrew** pushes a dovetail-guided jaw against the desk underside; it grips tops
from 15 to 35 mm thick and self-locks, so it doesn't back out under load.

Three printed parts, no screws, tape, glue or metal hardware. Rated for 2 kg, and
the whole plate prints in **11 h 40 min, 146.7 g, with zero supports**.

## How we built it

Everything is procedural. One build123d script builds the body, jaw and screw from
named constants, generates the threads, exports STEP and STL, and runs an
interference check that reports overlapping volume between parts — so a bad
clearance shows up as a number, not as a surprise in the render.

The plate layout is a second script: it lays the three parts on a 250 × 250 mm bed
in the orientation they should print, and exports the plate STL. Slicing runs
through OrcaSlicer's **CLI** with a generated, self-contained vendor bundle
(machine, process and filament JSON), then a small post-step relabels the finished
3MF to stock presets so it opens on a clean install without the Setup Wizard.

Renders are headless Blender with Cycles on the CPU — the machine has no discrete
GPU — from three fixed presets: hero, exploded, and a neutral studio shot that
feeds the CAD feature-tree sheet.

## Challenges we ran into

**The first clamp mechanism didn't survive contact with reality.** It was a cam
lever with a sawtooth jaw: clever on paper, but clamping force collapses as the
desk gets thinner, and the jaw only engaged properly at one thickness. We replaced
it with a screw running through a nut printed into the spine, which keeps thread
engagement constant across the whole 20 mm range. That change is why the final
part has no lever at all.

**The governing failure is tipping, not strength.** Two kilos hanging 144 mm
outboard tries to roll the clamp off the edge, and every structural member turned
out to be 6–30× inside its allowable. Fixing the real problem meant moving the
spine outboard and extending the upper jaw to 80 mm, which bought a 6.4× margin
against overturning.

**Supports.** In its natural orientation the arch would have needed support
underneath. Laying the body on its side puts the arch in the layer plane, so every
arch layer is a continuous loop: nothing to support, and the layer lines run along
the bending stress instead of across it.

**Headless slicing was the longest fight.** The CLI refused to slice until the
filament had a valid id and the compatible-printer lists matched, and it returned a
bare `-17` when they didn't. The sliced 3MF then wouldn't open on a clean install
without the Setup Wizard until we relabelled its presets. We spent hours first
trying to drive the GUI with synthetic input — modal recovery dialogs, a settings
panel with a 112 px hit-test offset — before giving up and making the CLI the
single source of truth.

## Accomplishments that we're proud of

- **Zero supports by geometry, not by a slicer trick.** No overhang past 45°, and
  the only candidate (the dovetail roof) is a 60° self-supporting flank by design.
- **0.000 cm³ interference** between body, jaw and screw, verified in the model
  script on every build.
- **A slice that agrees with itself.** 146.7 g, 700 layers, 11 h 40 min, and the
  3MF contains exactly that G-code — checked by hashing the embedded file against
  the exported one.
- **Three printed parts, no hardware, no tools.** It assembles in four steps and
  comes apart in reverse.
- **Everything reproduces from scripts**: geometry, plate, slice, renders, and the
  feature-tree sheet.

## What we learned

Print orientation is a design decision, not a slicer afterthought — the same solid
went from "needs support" to "prints clean" by rotating it, and the part got
stronger in the direction that matters at the same time.

We also learned that automating a GUI is not the same as automating a slicer. A CLI
with generated presets is deterministic and reviewable; clicking a window is
neither. And 3MF portability is a data problem — preset names and ids — not a
file-format one.

Finally: an interference check in the model script catches mistakes that a render
never will. It is the cheapest QA in the whole pipeline.

## What's next for Hover Perch

First, print it. The slice is finished but there's no printer in this build, so the
next step is a real part on a tuned machine, then a week under 2 kg to watch for
creep in the arch and wear in the printed thread.

After that, small revisions rather than a redesign: felt or TPU pads on the jaws so
it can't mark a veneer, a cable channel through the bar, a wider bar for large
over-ear pairs, and a PETG option for warmer rooms. The parametric script is the
real product — the desk range, reach and bar width are all constants, so a narrow
desk or a thicker top is one edit away. Longer term we'd like to publish it so
other people can retune it, and maybe a two-perch version for two pairs on one
desk.
