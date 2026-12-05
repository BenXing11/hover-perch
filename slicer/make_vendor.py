"""Create a self-contained OrcaSlicer vendor bundle for headless slicing.

OrcaSlicer 2.5.3 only accepts --load-settings files that resolve inside a
vendor bundle (a <Vendor>.json manifest next to a <Vendor>/ folder). We pull
the two generic FFF base presets from the OrcaSlicer repo and add a 400 mm
Cartesian machine, a 0.20 mm strength process and a PLA filament.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "slicer/vendor"
NAME = "HoverPerch"
DIR = VENDOR / NAME
RAW = "https://raw.githubusercontent.com/OrcaSlicer/OrcaSlicer/master/resources/profiles/Custom/"

BASES = {
    "machine/fdm_machine_common.json": "machine/fdm_machine_common.json",
    "process/fdm_process_common.json": "process/fdm_process_common.json",
    "process/fdm_process_marlin_common.json": "process/fdm_process_marlin_common.json",
}


def fetch(rel: str) -> dict:
    req = urllib.request.Request(RAW + rel, headers={"User-Agent": "hover-perch/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def write(rel: str, data: dict) -> None:
    path = DIR / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


for rel in BASES:
    write(rel, fetch(rel))
    print("base:", rel)

model = {
    "type": "machine_model",
    "name": "Hover Perch 250",
    "model_id": "hover-perch-250",
    "nozzle_diameter": "0.4",
    "machine_tech": "FFF",
    "family": "HP",
    "bed_model": "",
    "bed_texture": "",
    "hotend_model": "",
    "default_materials": "HP PLA",
}

machine = {
    "type": "machine",
    "name": "HP 250 0.4 nozzle",
    "inherits": "fdm_machine_common",
    "from": "system",
    "instantiation": "true",
    "setting_id": "HPMACHINE250",
    "printer_model": "Hover Perch 250",
    "printer_variant": "0.4",
    "nozzle_diameter": ["0.4"],
    "printable_area": ["0x0", "250x0", "250x250", "0x250"],
    "printable_height": "250",
    "gcode_flavor": "marlin2",
    "use_relative_e_distances": "1",
    "default_materials": "HP PLA",
    "machine_start_gcode": (
        "G90\nM83\nM104 S[first_layer_temperature]\n"
        "M140 S[first_layer_bed_temperature]\nM190 S[first_layer_bed_temperature]\n"
        "M109 S[first_layer_temperature]\nG28\nG92 E0\n"
        "G1 Z5 F600\nG1 X5 Y5 F6000\nG92 E0"
    ),
    "machine_end_gcode": (
        "M104 S0\nM140 S0\nG91\nG1 Z5 F600\nG90\n"
        "G1 X0 Y380 F6000\nM84"
    ),
}

process = {
    "type": "process",
    "name": "HP 0.20 Strength",
    "inherits": "fdm_process_marlin_common",
    "from": "system",
    "instantiation": "true",
    "setting_id": "HPPROCESS020",
    "layer_height": "0.2",
    "initial_layer_print_height": "0.2",
    "perimeters": "3",
    "top_shell_layers": "4",
    "bottom_shell_layers": "3",
    "sparse_infill_density": "20%",
    "sparse_infill_pattern": "gyroid",
    "fill_angle": "45",
    "support_material": "1",
    "support_material_auto": "1",
    "support_type": "tree(auto)",
    "support_threshold_angle": "35",
    "support_interface_top_layers": "3",
    "brim_type": "outer_only",
    "brim_width": "5",
    "brim_object_gap": "0.1",
    "seam_position": "aligned",
    "elefant_foot_compensation": "0.15",
    "compatible_printers": ["HP 250 0.4 nozzle"],
}

filament = {
    "type": "filament",
    "name": "HP PLA",
    "from": "system",
    "instantiation": "true",
    "setting_id": "HPFILAMENTPLA",
    "filament_id": "HPPLA01",
    "filament_vendor": ["Hover Perch"],
    "filament_type": ["PLA"],
    "filament_diameter": ["1.75"],
    "filament_density": ["1.24"],
    "filament_cost": ["20"],
    "nozzle_temperature": ["215"],
    "nozzle_temperature_initial_layer": ["215"],
    "bed_temperature": ["60"],
    "bed_temperature_initial_layer": ["60"],
    "filament_flow_ratio": ["0.98"],
    "filament_max_volumetric_speed": ["12"],
    "cooling": "1",
    "fan_min_speed": "30",
    "fan_max_speed": "100",
    "slow_down_layer_time": "8",
    "compatible_printers": ["HP 250 0.4 nozzle"],
}

write("machine/HP 250.json", model)
write("machine/HP 250 0.4 nozzle.json", machine)
write("process/HP 0.20 Strength.json", process)
write("filament/HP PLA.json", filament)

manifest = {
    "name": NAME,
    "version": "01.00.00.00",
    "force_update": "0",
    "description": "Hover Perch competition slice profile",
    "machine_model_list": [{"name": "Hover Perch 250", "sub_path": "machine/HP 250.json"}],
    "machine_list": [
        {"name": "fdm_machine_common", "sub_path": "machine/fdm_machine_common.json"},
        {"name": "HP 250 0.4 nozzle", "sub_path": "machine/HP 250 0.4 nozzle.json"},
    ],
    "process_list": [
        {"name": "fdm_process_common", "sub_path": "process/fdm_process_common.json"},
        {"name": "fdm_process_marlin_common", "sub_path": "process/fdm_process_marlin_common.json"},
        {"name": "HP 0.20 Strength", "sub_path": "process/HP 0.20 Strength.json"},
    ],
    "filament_list": [{"name": "HP PLA", "sub_path": "filament/HP PLA.json"}],
}
(VENDOR / f"{NAME}.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

print("wrote", VENDOR / f"{NAME}.json")
for p in sorted(DIR.rglob("*.json")):
    print("  ", p.relative_to(VENDOR))
