import hashlib
import zipfile
from pathlib import Path

p = Path("out/3mf/Hover_Perch_plate.3mf")
print("3mf mtime:", p.stat().st_mtime, "size", p.stat().st_size)

z = zipfile.ZipFile(p)
print("zip test:", z.testzip())

embedded = z.read("Metadata/plate_1.gcode")
print("embedded md5:", hashlib.md5(embedded).hexdigest())
print("stored md5  :", z.read("Metadata/plate_1.gcode.md5").decode().strip()[:32])

disk = Path("out/gcode/plate_1.gcode").read_bytes()
print("disk md5    :", hashlib.md5(disk).hexdigest(), len(disk))
print("same bytes  :", embedded == disk)
