"""Lay the three printed parts out on one 250 x 250 build plate.

The body prints on its side (old Y face down) so every layer is a full
outline of the arch: the arm's layers run along its length and the part
needs no support. The jaw prints on its broad face and the thumbscrew
prints upright. All coordinates are millimetres.
"""

from __future__ import annotations

import numpy as np
import trimesh
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STL = ROOT / "out/stl"

BED = 250.0
GAP = 7.0


def load(name: str) -> trimesh.Trimesh:
    mesh = trimesh.load(STL / f"{name}.stl", force="mesh")
    if not isinstance(mesh, trimesh.Trimesh):
        raise SystemExit(f"{name}: expected a single mesh")
    return mesh


def lay_on_x(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    """Rotate +90 deg about X: old Y becomes height, old Z becomes depth."""
    m = mesh.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    return m


def place(mesh: trimesh.Trimesh, x: float, y: float) -> trimesh.Trimesh:
    m = mesh.copy()
    b = m.bounds
    m.apply_translation([x - b[0][0], y - b[0][1], -b[0][2]])
    return m


body = lay_on_x(load("body"))
jaw = lay_on_x(load("jaw"))
screw = load("screw")

# Body fills the back of the plate; jaw and screw fill the strip in front.
parts = [
    ("body", place(body, GAP, GAP)),
    ("jaw", place(jaw, GAP, GAP + body.extents[1] + 6)),
    ("screw", place(screw, GAP + jaw.extents[0] + 8, GAP + body.extents[1] + 8)),
]

plate = trimesh.util.concatenate([p for _, p in parts])
plate.merge_vertices()

out = STL / "hover_perch_plate.stl"
plate.export(out)

print("plate bounds (mm):")
print("  min", np.round(plate.bounds[0], 1), "max", np.round(plate.bounds[1], 1))
print("  size", np.round(plate.extents, 1), "on", BED, "mm bed")
for name, p in parts:
    b = p.bounds
    print(
        f"  {name:6s} footprint {p.extents[0]:6.1f} x {p.extents[1]:6.1f}  "
        f"height {p.extents[2]:5.1f}  at ({b[0][0]:5.1f},{b[0][1]:5.1f})"
    )
print("wrote", out, f"{out.stat().st_size/1024:.0f} KB")
