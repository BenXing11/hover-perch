"""
Hover Perch — desk-edge cantilever clamp for headphones.

Three printed parts, no fasteners:
  body  — C-clamp spine with a fixed M16 nut, arched arm, hanging bar
  jaw   — dovetail-guided clamp plate; the screw pushes it up
  screw — printed M16x4 trapezoidal thumbscrew

Coordinates: desk top = z 0, desk edge = x 0, desk occupies x < 0.
The clamp spine sits outboard of the edge (x >= 0); the jaws reach in
over/under the desk (x < 0); the arm cantilevers out to x = 150.

The screw threads into a 28 mm nut printed into the fixed spine and pushes
the sliding jaw, so thread engagement stays constant over the full 20 mm
desk-thickness range.

Run:  python cad/hover_perch.py            build + export STEP/STL
      python cad/hover_perch.py --metrics  build + report only
"""

from __future__ import annotations

import sys
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Cylinder,
    GeomType,
    Line,
    Location,
    Locations,
    Mode,
    Plane,
    PolarLocations,
    Polyline,
    Spline,
    insert,
    chamfer,
    export_step,
    export_stl,
    extrude,
    fillet,
    make_face,
)
from bd_warehouse.thread import TrapezoidalThread

# --------------------------------------------------------------------------
# Parameters (mm)
# --------------------------------------------------------------------------
T = 24.0          # extrusion thickness (Y)
HT = T / 2

# --- clamp spine, outboard of the desk edge -------------------------------
POST_X0, POST_X1 = 0.0, 26.0
POST_BOTTOM, POST_TOP = -80.0, 74.0

# --- fixed upper jaw (sits on the desk top) -------------------------------
UPPER_X0, UPPER_X1 = -80.0, 0.0
UPPER_Z0, UPPER_Z1 = 0.0, 16.0

# --- moving lower jaw (slides up under the desk) --------------------------
JAW_X0, JAW_X1 = -40.0, 0.0
JAW_Z0, JAW_Z1 = -33.0, -25.0
TONGUE_Z0, TONGUE_Z1 = -62.0, -25.0
PAD_Z0, PAD_Z1 = -36.0, -33.0

# --- printed M16 x 4 trapezoidal screw ------------------------------------
SCREW_X = -20.0
SCREW_D = 16.0
NUT_D = 16.8
PITCH = 4.0
THREAD_ANGLE = 30.0
SCREW_TOP = -36.0
SCREW_BOT = -91.0
KNOB_D = 34.0
KNOB_TOP = -91.0
KNOB_BOT = -103.0

# --- fixed nut boss, integral to the spine --------------------------------
NUT_BOSS_D = 28.0
NUT_Z0, NUT_Z1 = -78.0, -50.0
BRACKET_X0, BRACKET_X1 = -34.0, 0.0
BRACKET_Z0, BRACKET_Z1 = -78.0, -70.0

# --- cantilever arm + pendant ---------------------------------------------
TIP_X = 150.0
NECK_BOT, NECK_TOP = -28.0, 84.0
BAR_X0, BAR_X1 = 132.0, 156.0
BAR_Z0, BAR_Z1 = -40.0, -28.0
BAR_Y = 70.0

DESK_NOMINAL = 25.0

OUT_STEP = Path("out/step")
OUT_STL = Path("out/stl")


# --------------------------------------------------------------------------
def _thread(diameter: float, length: float, z0: float) -> TrapezoidalThread:
    t = TrapezoidalThread(
        diameter=diameter,
        pitch=PITCH,
        thread_angle=THREAD_ANGLE,
        length=length,
        external=True,
        end_finishes=("raw", "raw"),
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    return t.moved(Location((SCREW_X, 0, z0)))


def _core(diameter: float, length: float, z0: float):
    c = Cylinder(
        radius=diameter / 2,
        height=length + 8.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    return c.moved(Location((SCREW_X, 0, z0 - 4.0)))


def nut_solid(diameter: float, length: float, z0: float):
    """Nut cavity: thread shell at +0.8 mm diameter plus its core, so the
    mating bolt lands with a uniform 0.4 mm radial clearance."""
    return _thread(diameter, length, z0) + _core(diameter - 4.0, length, z0)


def bolt_solid(diameter: float, length: float, z0: float):
    return _thread(diameter, length, z0) + _core(diameter - 4.0, length, z0)


# --------------------------------------------------------------------------
# 1. Body
# --------------------------------------------------------------------------
def build_body():
    with BuildPart() as body:
        # --- spine at the desk edge --------------------------------------
        with Locations(
            ((POST_X0 + POST_X1) / 2, 0, (POST_BOTTOM + POST_TOP) / 2)
        ):
            Box(POST_X1 - POST_X0, T, POST_TOP - POST_BOTTOM)

        # --- fixed upper jaw on the desk top ------------------------------
        with Locations(
            ((UPPER_X0 + UPPER_X1) / 2, 0, (UPPER_Z0 + UPPER_Z1) / 2)
        ):
            Box(UPPER_X1 - UPPER_X0, T, UPPER_Z1 - UPPER_Z0)

        # --- corbel blending the jaw root into the spine -------------------
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (0, UPPER_Z1),
                    (-10, UPPER_Z1),
                    (0, UPPER_Z1 + 14),
                    close=True,
                )
            make_face()
        extrude(amount=HT, both=True)

        # --- fixed nut boss + thrust base ---------------------------------
        with Locations(
            ((BRACKET_X0 + BRACKET_X1) / 2, 0, (BRACKET_Z0 + BRACKET_Z1) / 2)
        ):
            Box(BRACKET_X1 - BRACKET_X0, T, BRACKET_Z1 - BRACKET_Z0)
        with Locations((SCREW_X, 0, (NUT_Z0 + NUT_Z1) / 2)):
            Cylinder(radius=NUT_BOSS_D / 2, height=NUT_Z1 - NUT_Z0)

        # --- arched arm ----------------------------------------------------
        arm_top = [(0, 74), (35, 96), (95, 102), (TIP_X, 84)]
        arm_bot = [(TIP_X, 72), (95, 80), (35, 68), (0, 44)]
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Spline(*arm_top)
                Line(arm_top[-1], arm_bot[0])
                Spline(*arm_bot)
                Line(arm_bot[-1], arm_top[0])
            make_face()
        extrude(amount=HT, both=True)

        # --- pendant neck --------------------------------------------------
        neck = [(150, NECK_TOP), (134, NECK_TOP), (141, NECK_BOT), (150, NECK_BOT)]
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*neck, close=True)
            make_face()
        extrude(amount=HT, both=True)

        # --- hanging bar -----------------------------------------------------
        with Locations(((BAR_X0 + BAR_X1) / 2, 0, (BAR_Z0 + BAR_Z1) / 2)):
            Box(BAR_X1 - BAR_X0, BAR_Y * 2, BAR_Z1 - BAR_Z0)
        # turned-down ends so the headband cannot slide off
        for sy in (-1, 1):
            with Locations(
                ((BAR_X0 + BAR_X1) / 2, sy * (BAR_Y - 3), (BAR_Z0 + BAR_Z1) / 2 - 8)
            ):
                Box(BAR_X1 - BAR_X0, 6, 16)

        # --- vertical dovetail slot in the spine ----------------------------
        with BuildSketch(Plane.XY.offset(-80)):
            with BuildLine():
                Polyline(
                    (POST_X0, 5), (POST_X0 + 8, 8),
                    (POST_X0 + 8, -8), (POST_X0, -5), close=True,
                )
            make_face()
        extrude(amount=70.0, mode=Mode.SUBTRACT)

        # --- M16 x 4 nut through the fixed boss ------------------------------
        # Same z-origin as the screw so the helix phase matches; the cavity
        # runs below the boss into open air, which is harmless.
        nut = nut_solid(NUT_D, NUT_Z1 - SCREW_BOT, SCREW_BOT)
        insert(
            nut,
            mode=Mode.SUBTRACT,
        )

        # --- concave fillets at the visible junctions -----------------------
        for label, selector, radius in (
            (
                "arm root",
                lambda e: abs(e.center().X - POST_X1) < 0.5
                and 60 < e.center().Z < 66,
                5.0,
            ),
            (
                "neck / arm",
                lambda e: 130 < e.center().X < 142 and 68 < e.center().Z < 76,
                4.0,
            ),
            (
                "neck / bar",
                lambda e: abs(e.center().Z - NECK_BOT) < 0.5
                and 138 < e.center().X < 152,
                3.0,
            ),
        ):
            try:
                edges = [e for e in body.edges() if selector(e)]
                print(f"  {label} edges: {len(edges)}")
                if edges:
                    fillet(edges, radius=radius)
            except Exception as exc:  # noqa: BLE001
                print(f"  ! {label} fillet skipped: {exc}")

        # --- soften the arm underside ---------------------------------------
        try:
            edges = [
                e
                for e in body.edges().filter_by(GeomType.BSPLINE)
                if e.center().Z < 85
                and e.length > 60
                and abs(abs(e.center().Y) - HT) < 0.5
            ]
            print(f"  arm chamfer edges: {len(edges)}")
            if edges:
                chamfer(edges, length=1.5)
        except Exception as exc:  # noqa: BLE001
            print(f"  ! arm chamfer skipped: {exc}")

        # --- soften the bar ---------------------------------------------------
        try:
            edges = [
                e
                for e in body.edges().filter_by(Axis.Y).filter_by(GeomType.LINE)
                if e.length > 50
            ]
            print(f"  bar chamfer edges: {len(edges)}")
            if edges:
                chamfer(edges, length=2.0)
        except Exception as exc:  # noqa: BLE001
            print(f"  ! bar chamfer skipped: {exc}")

    return body.part


# --------------------------------------------------------------------------
# 2. Jaw
# --------------------------------------------------------------------------
def build_jaw():
    with BuildPart() as jaw:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(
                    (JAW_X0, JAW_Z0),
                    (JAW_X1, JAW_Z0),
                    (JAW_X1, JAW_Z1),
                    (JAW_X0, JAW_Z1),
                    close=True,
                )
            make_face()
        extrude(amount=HT - 0.5, both=True)

        # dovetail tongue into the spine slot
        with BuildSketch(Plane.XY.offset(TONGUE_Z0)):
            with BuildLine():
                Polyline(
                    (JAW_X1, 4.7), (JAW_X1 + 7.7, 7.7),
                    (JAW_X1 + 7.7, -7.7), (JAW_X1, -4.7), close=True,
                )
            make_face()
        extrude(amount=TONGUE_Z1 - TONGUE_Z0)

        # thrust pad for the screw tip
        with Locations((SCREW_X, 0, PAD_Z0)):
            Cylinder(
                radius=12.0,
                height=PAD_Z1 - PAD_Z0,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

    return jaw.part


# --------------------------------------------------------------------------
# 3. Screw
# --------------------------------------------------------------------------
def build_screw():
    with BuildPart() as screw:
        with Locations((SCREW_X, 0, KNOB_BOT)):
            Cylinder(
                radius=13.0,
                height=KNOB_TOP - KNOB_BOT,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )
            with PolarLocations(radius=13.0, count=12):
                Cylinder(
                    radius=4.0,
                    height=KNOB_TOP - KNOB_BOT,
                    align=(Align.CENTER, Align.CENTER, Align.MIN),
                )
        # flat tip pad under the jaw
        with Locations((SCREW_X, 0, SCREW_TOP - 2.0)):
            Cylinder(
                radius=7.0,
                height=2.0,
                align=(Align.CENTER, Align.CENTER, Align.MIN),
            )

    part = screw.part + bolt_solid(SCREW_D, SCREW_TOP - SCREW_BOT, SCREW_BOT)
    # trim the thread's start fade so the tip is a clean flat face
    trim = Box(80, 80, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
    trim = trim.moved(Location((SCREW_X, 0, SCREW_TOP)))
    return part - trim


# --------------------------------------------------------------------------
def main() -> None:
    metrics_only = "--metrics" in sys.argv
    parts = {
        "body": build_body(),
        "jaw": build_jaw(),
        "screw": build_screw(),
    }

    for name, part in parts.items():
        bb = part.bounding_box()
        print(
            f"{name:6s} vol={part.volume / 1000:7.1f} cm3  "
            f"bbox={bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm"
        )

    if metrics_only:
        return

    OUT_STEP.mkdir(parents=True, exist_ok=True)
    OUT_STL.mkdir(parents=True, exist_ok=True)
    for name, part in parts.items():
        export_step(part, str(OUT_STEP / f"{name}.step"))
        export_stl(part, str(OUT_STL / f"{name}.stl"), tolerance=0.01)
    asm = parts["body"] + parts["jaw"] + parts["screw"]
    export_step(asm, str(OUT_STEP / "hover_perch_assembly.step"))
    export_stl(asm, str(OUT_STL / "hover_perch_assembly.stl"), tolerance=0.01)
    print("  exported")


if __name__ == "__main__":
    main()
