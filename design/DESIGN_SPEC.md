# Hover Perch — Design Specification

A desk-edge C-clamp that carries headphones out past the edge of the desk and
hangs them in open air. Three printed parts, one printed thread, **no screws,
tape, glue or metal hardware of any kind**.

The name is the mechanism: the load does not sit on the desk. It hangs from an
arch that clears the desk surface completely, so the headphones appear to float
in the gap between the desk top and the arm.

---

## 1. Coordinate system

| Axis | Meaning |
|---|---|
| **+X** | out from the desk edge, under the arch (the arm direction) |
| **Y** | along the desk edge (width) |
| **Z** | up |

Desk top = `z 0`, desk edge = `x 0`, desk body occupies `x < 0`.
The clamp spine sits **outboard** of the edge (`x ≥ 0`); the jaws reach
**inboard** over and under the desk (`x < 0`); the arm cantilevers out to
`x = 150`.

---

## 2. Functional envelope

| Parameter | Value |
|---|---|
| Desk thickness range | **15 – 35 mm** (20 mm of jaw travel) |
| Upper jaw depth | 80 mm of contact on the desk top |
| Lower jaw depth | 40 mm of contact under the desk |
| Rated headphone load | 2.0 kg |
| Arm reach past the edge | 150 mm |
| Bar span | 140 mm |
| Bar drop below desk top | 28 – 40 mm |
| Overall envelope | body 236 × 140 × 183 mm; assembly 236 × 140 × 206 mm at full travel |
| Parts | 3, all printed |

The bar hangs *below* the desk top, which is what puts the headphones in the
void beside the desk rather than on it.

---

## 3. Part 1 — Body (280.7 cm³)

The body is one print and carries every fixed feature: the spine, the upper
jaw, the fixed nut, the arch, the pendant and the bar.

| Feature | Value |
|---|---|
| Spine | 26 mm wide × 24 mm thick, `z −80 → 74` |
| Upper jaw | 80 mm deep × 16 mm thick × 24 mm wide, on the desk top |
| Corbel | 10 mm × 14 mm triangular blend from jaw root into spine |
| Fixed nut boss | Ø28 cylinder, `z −78 → −50`, with a 34 mm thrust bracket below |
| Thread | **M16 × 4 trapezoidal**, 30° flank, 28 mm engagement |
| Dovetail slot | 8 mm deep, 60° flanks, 70 mm tall, open at the bottom |
| Arch | spline top `(0,74)→(35,96)→(95,102)→(150,84)` |
| Arch section | 30 mm at the root, 33 mm at the crest, 12 mm at the tip |
| Pendant neck | 16 mm strip from the arm tip down to `z −28` |
| Bar | 24 × 140 × 12 mm, ends turned down 16 mm to retain the headband |
| Fillets | R5 arm root, R4 neck/arm, R3 neck/bar |
| Chamfers | 1.5 mm arm underside, 2.0 mm bar edges |

**The air gap.** The underside of the arm is at `z 44` where it crosses the
desk edge and never comes below `z 28` anywhere outboard of it. From the side
there is nothing between the desk top and the arch — the load hangs in that
gap. The arch also does structural work: it converts the hanging load into
tension along the top fibre and compression along the bottom, which is why a
12 mm section at the tip is enough.

**Why the spine is outboard.** Putting the spine outside the edge means the
arch only has to reach *out*, never back over the desk. The clamp face stays
flush with the edge, so the clamp cannot be knocked off by a knee and the arm
starts from the strongest part of the print.

---

## 4. Part 2 — Jaw (12.2 cm³)

The moving jaw is pushed up by the screw and clamps the desk underside. It is
a plain slider, not a cam, so thread engagement is constant over the whole
20 mm range.

| Feature | Value |
|---|---|
| Clamp plate | 40 mm deep × 8 mm thick × 23 mm wide |
| Dovetail tongue | 8 mm deep, 60° flanks, 37 mm tall, 0.3 mm radial clearance |
| Thrust pad | Ø24 × 3 mm boss under the screw tip |
| Travel | 20 mm (desk 15 → 35 mm) |

The tongue is 37 mm tall but the slot is 70 mm, so at either end of the travel
the tongue is still fully captured. The jaw cannot cock or fall out.

---

## 5. Part 3 — Screw (18.7 cm³)

A printed M16 × 4 trapezoidal thumbscrew. Trapezoidal rather than a V thread
because a printed V thread at this pitch chips at the crest; the 30° flank
carries load on a face the nozzle can actually draw.

| Feature | Value |
|---|---|
| Knob | Ø34, 12 lobes (Ø26 core + 12 × R4), 12 mm tall |
| Thread | M16 × 4, 55 mm long, 30° flank, 0.4 mm radial clearance |
| Tip | flat Ø14 pad, 2 mm, seats on the jaw's thrust pad |
| Lead | 4 mm/rev → 14 turns over the full travel |

The lobes give a grip that a hand can turn without tools and that a palm can
lock. The knob is 34 mm across flats so the torque per finger force is high
enough that no tool is needed.

---

## 6. Interface & clearance budget

| Interface | Clearance |
|---|---|
| Thread, radial (nut cavity 16.8 on bolt 16.0) | 0.40 mm |
| Dovetail flank, per side | 0.30 mm |
| Jaw to spine, per side | 0.50 mm |
| Screw tip to jaw pad | 0.00 mm (contact) |
| Lower jaw to desk (nominal 25 mm desk) | 0.00 mm (contact) |
| Body to desk prop in the assembly check | 0.20 mm |

Interference check on the assembled solid: body–jaw, body–screw and jaw–screw
all measure **0.000 cm³**. The only overlap in the scene is the 0.2 mm seating
allowance between the body and the desk prop, which is intentional.

---

## 7. Print plan

| Setting | Value |
|---|---|
| Printer | 250 × 250 mm bed, 0.4 mm nozzle (Generic Marlin / P1S class) |
| Material | PLA, 215 °C / 35 °C bed |
| Layer | 0.20 mm |
| Walls | 3 |
| Top / bottom shells | 4 / 3 |
| Infill | 20 % gyroid |
| Brim | 5 mm, outer only |
| Supports | **none** |
| Sliced result | 146.7 g, 11 h 40 min, 700 layers |

**Orientation is the slicer story.** The body is printed lying on its side, so
the arch lies **in the layer plane**. Every layer of the arch is a continuous
loop of the same outline — there is no overhang to support, no bridge across
the arch, and the layer lines run *along* the bending stress instead of across
it. The jaw prints on its broad face and the screw stands upright, so its
thread is a stack of concentric rings.

That is why the plate slices with zero supports and still has no overhang
greater than 45°. The one place a support could ever be wanted — under the
dovetail slot roof — is a 60° self-supporting flank by design.

---

## 8. Assembly

1. Slide the jaw tongue up into the dovetail slot from below.
2. Thread the screw up through the nut boss until it touches the jaw pad.
3. Sit the upper jaw on the desk, slide the clamp until the spine is flush
   with the edge.
4. Turn the knob until the jaw meets the underside; a further quarter turn
   preloads the clamp.

No tools, no fasteners, no adhesives. The clamp comes apart in the same three
steps in reverse.
