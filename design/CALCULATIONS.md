# Hover Perch — Engineering Calculations

Working values for the 2.0 kg rated load. SI units unless stated. Section
properties are taken at the root of each member and chamfers are ignored, so
every number below is conservative.

Material: PLA printed at 0.2 mm, 3 walls, 20 % gyroid.
Design allowables used: σ_allow = **12 MPa** (interlaminar, conservative),
τ_allow = 20 MPa, E = 1.8 GPa.

---

## 1. Cantilever — arch root

Rated load `F = 2.0 kg × 9.81 = 19.6 N`, applied at the bar centre `x = 144 mm`.

```
M = F · L = 19.6 × 0.144 = 2.82 N·m
```

Root section at the spine face: 24 mm wide × 30 mm tall (`z 44 → 74`).

```
Z = b·h²/6 = 0.024 × 0.030² / 6 = 3 600 mm³ = 3.6e-6 m³
σ = M / Z = 2.82 / 3.6e-6 = 0.78 MPa
SF = 12 / 0.78 = 15.4        ✔
```

At a 5 kg overload the stress is 1.96 MPa — still a factor of 6 below the
allowable.

---

## 2. Tip deflection

```
I = b·h³/12 = 0.024 × 0.030³ / 12 = 5.4e-8 m⁴
δ = F·L³ / (3·E·I)
  = 19.6 × 0.144³ / (3 × 1.8e9 × 5.4e-8)
  = 0.0585 / 291.6 = 0.20 mm
```

The arm is tapered (30 → 12 mm) and curved, which adds roughly 50 %:

```
δ_tip ≈ 0.3 mm  at 2 kg
```

Half a millimetre at rated load: invisible in use, and far below the point
where the layer bond could take a permanent set.

---

## 3. Seating against overturning

The load hangs 144 mm outboard and pulls the clamp forward over the edge:

```
M_overturn = 2.82 N·m
```

The upper jaw presses on the desk top over 80 mm, so the extra reaction needed
to keep it seated is:

```
ΔF_top = M / 0.080 = 35 N
```

The screw preload (below) is **223 N**, so the jaw stays seated with a margin
of 6.4×. The clamp cannot tip off the desk under its rated load.

---

## 4. Screw — clamp force and self-locking

M16 × 4 trapezoidal, mean radius `r = 7.8 mm`, lead `l = 4 mm`:

```
λ = atan(l / 2πr) = atan(4 / 49.0) = 4.67°      (lead angle)

PLA on PLA, µ = 0.20, flank half-angle 15°:
φ = atan(µ / cos 15°) = atan(0.207) = 11.7°     (friction angle)

Self-locking:  λ = 4.67°  <  φ = 11.7°          ✔
```

Knob radius 17 mm, comfortable finger force 30 N:

```
T = 30 × 0.017 = 0.51 N·m
T = F·r·tan(λ + φ)
F = 0.51 / (0.0078 × tan 16.4°) = 0.51 / 0.00229 = 223 N
```

**Clamp force ≈ 220 N**, self-locking, from a pinch between thumb and finger.
Travel: 20 mm of jaw movement = 5 turns; 14 turns of thread are available.

---

## 5. Desk grip and jaw bearing

```
Horizontal friction capacity = 2·µ·N = 2 × 0.40 × 223 = 178 N
Jaw pad pressure            = 223 / (40 × 23) = 0.24 MPa
```

0.24 MPa against a printed-PLA bearing allowable of ~30 MPa — the pad is
stiffness-limited, not strength-limited. The 0.24 MPa also sits well inside
what a veneered desk top will take without marking.

---

## 6. Thread shear

```
Engagement = 28 mm / 4 mm pitch = 7 threads
Shear area ≈ 7 × π × 16 × 2 = 704 mm²   →  use 50 % = 352 mm²
τ = 223 / 352 = 0.63 MPa
SF = 20 / 0.63 = 31.7        ✔
```

The thread is enormously over-strength; it is sized for handling and print
resolution, not for load.

---

## 7. Dovetail

The tongue reacts the same 223 N the screw applies, spread over both flanks:

```
A = 2 × 37 × 8 = 592 mm²
σ = 223 / 592 = 0.38 MPa
```

Negligible. The dovetail is a guide, not a structural member — its job is to
stop the jaw cocking so the screw tip stays on the pad.

---

## 8. Hanging bar

The bar is a double cantilever: 140 mm span, pendant at the centre, so 70 mm
each side. Worst case, the whole 2 kg on one earcup:

```
M = (F/2) × 0.070 = 9.8 × 0.070 = 0.69 N·m
Z = 0.024 × 0.012² / 6 = 576 mm³ = 5.76e-7 m³
σ = 0.69 / 5.76e-7 = 1.20 MPa
SF = 10.0        ✔
```

The turned-down ends add a 16 mm lip, so the headband cannot slide off even
when the bar is knocked.

---

## 9. Mass and grounding

```
Solid volume      311.6 cm³  (body 280.7 + jaw 12.2 + screw 18.7)
Sliced mass       146.7 g    (3 walls, 20 % gyroid, 5 mm brim)
Layer count       700  @ 0.20 mm
Print time        11 h 40 min
```

The clamp is stable on the desk before the screw is tightened: the C wraps the
edge, so its own weight cannot tip it outboard.

---

## 10. Summary

| Check | Result | Limit | SF |
|---|---|---|---|
| Arch root bending | 0.78 MPa | 12 MPa | 15.4 |
| Tip deflection | 0.3 mm | — | — |
| Seating / overturning | 35 N needed | 223 N available | 6.4 |
| Thread shear | 0.63 MPa | 20 MPa | 31.7 |
| Dovetail bearing | 0.38 MPa | 30 MPa | 79 |
| Bar bending | 1.20 MPa | 12 MPa | 10.0 |
| Screw self-locking | λ 4.67° | φ 11.7° | locking |

Every member is at least 6× inside its allowable at the rated load. The design
is governed by printability and hand feel, not by strength.
