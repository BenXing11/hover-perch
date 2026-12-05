import zipfile

z = zipfile.ZipFile("out/3mf/Hover_Perch_plate.3mf")
head = z.read("Metadata/plate_1.gcode")[:4000].decode("ascii", "ignore")
for line in head.splitlines():
    if line.startswith(";"):
        low = line.lower()
        if any(k in low for k in ("filament", "time", "layer", "orcaslicer", "model")):
            print(line)
