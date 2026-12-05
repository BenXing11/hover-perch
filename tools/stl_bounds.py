"""Quick binary-STL bounding-box / solid check for the shipped meshes."""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

for path in sorted((ROOT / "out" / "stl").glob("*.stl")):
    raw = path.read_bytes()
    n = struct.unpack("<I", raw[80:84])[0]
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for i in range(n):
        off = 84 + i * 50 + 12
        for v in range(3):
            x, y, z = struct.unpack_from("<3f", raw, off + v * 12)
            for k, val in enumerate((x, y, z)):
                lo[k] = min(lo[k], val)
                hi[k] = max(hi[k], val)
    size = [hi[k] - lo[k] for k in range(3)]
    print(f"{path.name:28s} tris={n:7d}  "
          f"bbox={size[0]:6.1f} x {size[1]:6.1f} x {size[2]:6.1f} mm  "
          f"min=({lo[0]:.1f},{lo[1]:.1f},{lo[2]:.1f})")
