"""Compose the CAD feature-tree sheet: studio render + build123d history.

Output: design/feature_tree.png  (2000 x 1250)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BG = (16, 19, 15)
PANEL = (22, 27, 22)
INK = (232, 236, 228)
DIM = (140, 152, 138)
ACCENT = (110, 190, 160)
ORANGE = (232, 138, 92)

W, H = 2000, 1250
RENDER_W = 1000

FONT_DIR = Path("C:/Windows/Fonts")
def font(name, size):
    try:
        return ImageFont.truetype(str(FONT_DIR / name), size)
    except OSError:
        return ImageFont.load_default()

f_title = font("segoeuib.ttf", 46)
f_sub = font("segoeui.ttf", 22)
f_part = font("segoeuib.ttf", 26)
f_mono = font("consola.ttf", 21)
f_mono_b = font("consolab.ttf", 21)
f_foot = font("segoeui.ttf", 20)


def main():
    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)

    # ---- left: studio render -------------------------------------------
    render = Image.open(ROOT / "renders" / "studio.png").convert("RGB")
    render = render.resize((RENDER_W, H), Image.LANCZOS)
    canvas.paste(render, (0, 0))
    # soften the seam
    for x in range(84):
        a = (x / 83) ** 1.6
        for y in range(0, H, 4):
            px = render.getpixel((RENDER_W - 1 - x, y))
            col = tuple(int(px[i] * (1 - a) + BG[i] * a) for i in range(3))
            draw.line([(RENDER_W - 1 - x, y), (RENDER_W - 1 - x, y + 3)], fill=col)

    # ---- right: panel ---------------------------------------------------
    x0 = RENDER_W + 70
    y = 64
    draw.text((x0, y), "CAD FEATURE TREE", font=f_title, fill=INK)
    y += 60
    draw.text((x0, y), "build123d 0.13 procedural history  ·  cad/hover_perch.py",
              font=f_sub, fill=DIM)
    y += 22
    draw.line([(x0, y + 26), (W - 60, y + 26)], fill=(52, 60, 50), width=2)
    y += 56

    body = [
        ("body", "280.7 cm³", [
            ("spine", "Box  x 0→26,  z −80→74"),
            ("upper jaw", "Box  x −80→0,  z 0→16  (rests on desk top)"),
            ("corbel", "Polyline → extrude, blends jaw root into spine"),
            ("nut boss", "Box + Cylinder Ø28,  z −78→−50"),
            ("arched arm", "Spline top/bottom → extrude 24,  30→12 mm section"),
            ("pendant neck", "Polyline → extrude,  x 134→150"),
            ("hanging bar", "Box 24 × 140 × 12  +  turned-down ends"),
            ("dovetail slot", "Polyline → subtract,  70 mm deep"),
            ("M16 × 4 nut", "TrapezoidalThread 16.8 + core → subtract"),
            ("fillets", "R5 arm root · R4 neck/arm · R3 neck/bar"),
            ("chamfers", "1.5 arm underside · 2.0 bar edges"),
        ]),
        ("jaw", "12.2 cm³", [
            ("clamp plate", "Polyline 40 × 8 → extrude 23"),
            ("dovetail tongue", "60° flanks,  37 mm tall,  0.3 mm clearance"),
            ("thrust pad", "Cylinder Ø24 × 3 under the screw tip"),
        ]),
        ("screw", "18.7 cm³", [
            ("knob", "Cylinder Ø26  +  12 lobes R4  →  Ø34"),
            ("thread", "M16 × 4 trapezoidal,  55 mm,  30°"),
            ("tip", "flat Ø14 face trimmed from the thread fade"),
        ]),
        ("assembly", "311.6 cm³", [
            ("envelope", "body 236 × 140 × 183 · assembly 236 × 140 × 206"),
            ("plate fit", "236 × 226 × 140 mm on a 250 × 250 bed"),
            ("clearance", "dovetail 0.3 · thread 0.4 · desk prop 0.2"),
            ("interference", "body/jaw/screw: 0.000 cm³"),
        ]),
    ]

    for part, vol, rows in body:
        draw.rectangle([x0, y + 9, x0 + 11, y + 20], fill=ACCENT)
        draw.text((x0 + 26, y), part, font=f_part, fill=ACCENT)
        vw = draw.textlength(part, font=f_part)
        draw.text((x0 + 26 + vw + 18, y + 5), vol, font=f_mono, fill=ORANGE)
        y += 36
        for i, (name, detail) in enumerate(rows):
            last = i == len(rows) - 1
            draw.text((x0 + 14, y), "└─" if last else "├─", font=f_mono, fill=(70, 82, 70))
            draw.text((x0 + 60, y), name, font=f_mono_b, fill=INK)
            nw = draw.textlength(name, font=f_mono_b)
            draw.text((x0 + 60 + nw + 22, y), detail, font=f_mono, fill=DIM)
            y += 30
        y += 18

    # ---- footer ---------------------------------------------------------
    fy = H - 78
    draw.line([(x0, fy - 18), (W - 60, fy - 18)], fill=(52, 60, 50), width=2)
    draw.text((x0, fy), "3 printed parts   ·   0 screws, tape or glue   ·   0 supports",
              font=f_mono_b, fill=ACCENT)
    draw.text((x0, fy + 32), "311.6 cm³ solid   ·   146.7 g sliced   ·   700 layers   ·   250 × 250 bed",
              font=f_foot, fill=DIM)

    out = ROOT / "design" / "feature_tree.png"
    canvas.save(out, optimize=True)
    print("wrote", out, canvas.size)


if __name__ == "__main__":
    main()
