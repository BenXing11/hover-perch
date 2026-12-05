"""Make the sliced Hover Perch project portable.

The CLI slice is produced with a private 250 mm Marlin machine so it can
run fully offline. This script relabels that project onto the stock
"Generic Marlin Printer / MyMarlin 0.4 nozzle" preset that every
OrcaSlicer install ships under Other Vendors > Custom, so the .3mf opens
without a setup wizard on a clean machine. The already-sliced toolpaths
are left untouched.
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out/gcode/Hover_Perch_plate.3mf"
DST = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "out/3mf/Hover_Perch_plate.3mf"

STOCK = {
    "printer_model": "Generic Marlin Printer",
    "printer_settings_id": "MyMarlin 0.4 nozzle",
    "printer_variant": "0.4",
    "nozzle_diameter": ["0.4"],
    "print_settings_id": "0.20mm Standard @MyMarlin",
    "filament_settings_id": ["Generic PLA @System"],
    "filament_ids": ["OFDSrzZ8"],
    "filament_vendor": ["Generic"],
    "compatible_printers": [],
    "compatible_printers_condition": "",
    "print_compatible_printers": ["MyMarlin 0.4 nozzle"],
    "default_materials": "",
    "printable_area": ["0x0", "250x0", "250x250", "0x250"],
    "printable_height": "250",
    "gcode_flavor": "marlin2",
    "use_relative_e_distances": "1",
}

with zipfile.ZipFile(SRC) as zin:
    entries = {n: zin.read(n) for n in zin.namelist()}

cfg = json.loads(entries["Metadata/project_settings.config"])
cfg.update(STOCK)
# Tell OrcaSlicer which keys are project overrides. Without this it treats
# the stock preset as unmodified and silently discards the values below.
cfg["different_settings_to_system"] = [
    "wall_loops;top_shell_layers;bottom_shell_layers;sparse_infill_density;"
    "sparse_infill_pattern;fill_angle;support_material;support_material_auto;"
    "support_type;support_threshold_angle;support_interface_top_layers;"
    "brim_type;brim_width;brim_object_gap;seam_position;elefant_foot_compensation",
    "",
    "",
]
entries["Metadata/project_settings.config"] = json.dumps(cfg, indent=4).encode()

DST.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as zout:
    for name, data in entries.items():
        zout.writestr(name, data)

print(f"wrote {DST}  ({DST.stat().st_size/1024/1024:.1f} MB)")
print("printer:", cfg["printer_settings_id"], "| process:", cfg["print_settings_id"])
print("filament:", cfg["filament_settings_id"], "| bed:", cfg["printable_area"])
