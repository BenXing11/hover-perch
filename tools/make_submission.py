"""Assemble submission/ — the graded files only, mirroring the repo layout so
every relative link in README.md still resolves — and zip it for upload.

    python tools/make_submission.py
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission"
ZIP = ROOT / "Hover_Perch_submission.zip"

# (source relative to ROOT, destination relative to submission/)
FILES = [
    "README.md",
    "SUMMARY.md",
    "DEVPOST.md",
    "Hover_Perch_writeup.pdf",
    # models
    "out/step/body.step",
    "out/step/jaw.step",
    "out/step/screw.step",
    "out/step/hover_perch_assembly.step",
    "out/stl/body.stl",
    "out/stl/jaw.stl",
    "out/stl/screw.stl",
    "out/stl/hover_perch_assembly.stl",
    "out/stl/hover_perch_plate.stl",
    # slicer
    "out/3mf/Hover_Perch_plate.3mf",
    "out/gcode/plate_1.gcode",
    "shots/slicer_preview.png",
    "shots/slicer_prepare.png",
    "shots/slicer_support.png",
    # renders
    "renders/hero.png",
    "renders/exploded.png",
    "renders/studio.png",
    "renders/thumbnail.png",
    # design
    "design/feature_tree.png",
    "design/DESIGN_SPEC.md",
    "design/CALCULATIONS.md",
]

# source files that reproduce the result (no build output)
CODE = [
    "cad/hover_perch.py",
    "cad/make_plate.py",
    "renders/render.py",
    "slicer/make_vendor.py",
    "slicer/finalize_3mf.py",
    "design/make_feature_tree.py",
]


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    missing = []
    for rel in FILES + CODE:
        src = ROOT / rel
        if not src.exists():
            missing.append(rel)
            continue
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    # the vendor bundle lets the .3mf be re-sliced without a GUI
    vendor_src = ROOT / "slicer" / "vendor"
    if vendor_src.exists():
        shutil.copytree(vendor_src, OUT / "slicer" / "vendor")

    if missing:
        raise SystemExit("missing sources: " + ", ".join(missing))

    total = 0
    print(f"{'file':<46}{'size':>10}")
    for path in sorted(OUT.rglob("*")):
        if path.is_file():
            size = path.stat().st_size
            total += size
            print(f"{str(path.relative_to(OUT)):<46}{size / 1048576:>9.2f}M")
    print(f"\n{sum(1 for p in OUT.rglob('*') if p.is_file())} files, {total / 1048576:.1f} MB total")

    # Entry names must use forward slashes: ZIP readers on macOS and Linux keep
    # a backslash as part of the filename, so a Windows-built archive extracts
    # as a flat pile instead of the tree the README's links expect.
    ZIP.unlink(missing_ok=True)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in sorted(OUT.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(OUT).as_posix())
    print(f"wrote {ZIP.name} ({ZIP.stat().st_size / 1048576:.1f} MB)")


if __name__ == "__main__":
    main()
