"""
Headless studio renders for the Hover Perch.

blender -b -P renders/render.py -- <assembly.stl> <out.png> [hero|exploded|studio]

  hero      product in use: desk, headphones, desk-edge clamp
  exploded  the three printed parts separated along the screw axis
  studio    body only, neutral background (for the feature-tree sheet)
  thumb     16:9 card image, 1600 x 900 (for the submission thumbnail)
"""

import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1 :]
STL, OUT = argv[0], argv[1]
PRESET = argv[2] if len(argv) > 2 else "hero"

# ---------------------------------------------------------------- scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def add_material(obj, material):
    obj.data.materials.clear()
    obj.data.materials.append(material)
    for poly in obj.data.polygons:
        poly.material_index = 0


def make_mat(name, colour, rough, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = 0.0
    if coat and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.18
    return m


def smooth_sides(obj, axis=2):
    """Smooth the barrel of a cylinder but keep its caps flat.

    Shading a capped cylinder fully smooth turns it into a sphere; the caps
    are the faces whose normal runs along the axis.
    """
    for poly in obj.data.polygons:
        poly.use_smooth = abs(poly.normal[axis]) < 0.9


def rim_bevel(obj, width=0.0028, segments=3):
    """Round the rim of a puck so a highlight wraps around it."""
    m = obj.modifiers.new("bev", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(30)


perch_mat = make_mat("petg", (0.026, 0.052, 0.044), 0.40, 0.25)
jaw_mat = make_mat("petg_jaw", (0.045, 0.080, 0.066), 0.42, 0.20)
screw_mat = make_mat("petg_screw", (0.32, 0.105, 0.035), 0.44, 0.15)
desk_mat = make_mat("desk", (0.105, 0.070, 0.048), 0.55)
band_mat = make_mat("band", (0.020, 0.020, 0.022), 0.42)
cup_mat = make_mat("cup", (0.16, 0.15, 0.14), 0.55)
pad_mat = make_mat("pad", (0.045, 0.043, 0.040), 0.62)
floor_mat = make_mat("floor", (0.016, 0.017, 0.019), 0.55)


def smooth_shade(obj, angle=25.0):
    """Smooth the tessellated curves/cylinders but keep real edges crisp.

    Edge Split at the given angle is deterministic and needs no asset library,
    so it behaves the same in a headless background render.
    """
    for poly in obj.data.polygons:
        poly.use_smooth = True
    m = obj.modifiers.new("edge_split", "EDGE_SPLIT")
    m.use_edge_angle = True
    m.use_edge_sharp = False
    m.split_angle = math.radians(angle)


def import_stl(path, name, material):
    bpy.ops.wm.stl_import(filepath=path)
    obj = [o for o in scene.objects if o.type == "MESH"][-1]
    obj.name = name
    obj.scale = (0.001, 0.001, 0.001)
    bpy.context.view_layer.update()
    add_material(obj, material)
    smooth_shade(obj)
    return obj


if PRESET == "exploded":
    folder = os.path.dirname(STL)
    body = import_stl(os.path.join(folder, "body.stl"), "body", perch_mat)
    jaw = import_stl(os.path.join(folder, "jaw.stl"), "jaw", jaw_mat)
    screw = import_stl(os.path.join(folder, "screw.stl"), "screw", screw_mat)
    jaw.location = (0.0, 0.0, -0.074)
    screw.location = (0.0, 0.0, -0.118)
    bpy.context.view_layer.update()
    objs = [body, jaw, screw]
elif PRESET == "studio":
    body = import_stl(STL, "body", perch_mat)
    objs = [body]
else:
    body = import_stl(STL, "perch", perch_mat)
    objs = [body]

bpy.context.view_layer.update()

pts = []
for o in objs:
    pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
lo = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
hi = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
centre = (lo + hi) / 2

# ---------------------------------------------------------------- props
if PRESET in ("hero", "thumb"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.31, 0, -0.0124))
    desk = bpy.context.object
    desk.scale = (0.62, 0.90, 0.0248)
    add_material(desk, desk_mat)
    bpy.context.view_layer.update()

    BAR = Vector((0.144, 0.0, -0.034))
    CUPS_Y = 0.088

    curve = bpy.data.curves.new("band", "CURVE")
    curve.dimensions = "3D"
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(2)
    pts_band = [
        (BAR.x, -CUPS_Y, BAR.z - 0.085),
        (BAR.x, 0.0, BAR.z + 0.013),
        (BAR.x, CUPS_Y, BAR.z - 0.085),
    ]
    for bp, co in zip(spline.bezier_points, pts_band):
        bp.co = co
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    curve.bevel_depth = 0.0085
    curve.bevel_resolution = 4
    band = bpy.data.objects.new("band", curve)
    scene.collection.objects.link(band)
    band.data.materials.append(band_mat)

    for sy in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.034, depth=0.020, vertices=64,
            location=(BAR.x, sy * CUPS_Y, BAR.z - 0.098),
            rotation=(math.radians(90), 0, 0),
        )
        cup = bpy.context.object
        add_material(cup, cup_mat)
        smooth_sides(cup)  # poly.normal is local space: the caps face local Z
        rim_bevel(cup, 0.0030, 4)
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.031, depth=0.012, vertices=64,
            location=(BAR.x, sy * (CUPS_Y - 0.016), BAR.z - 0.098),
            rotation=(math.radians(90), 0, 0),
        )
        pad = bpy.context.object
        add_material(pad, pad_mat)
        smooth_sides(pad)
        rim_bevel(pad, 0.0035, 3)
        # slim recessed ring on the outer face so the cup reads as a cup
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.0265, minor_radius=0.0016,
            major_segments=64, minor_segments=12,
            location=(BAR.x, sy * (CUPS_Y + 0.0092), BAR.z - 0.098),
            rotation=(math.radians(90), 0, 0),
        )
        ring = bpy.context.object
        add_material(ring, band_mat)
        for poly in ring.data.polygons:
            poly.use_smooth = True

# ---------------------------------------------------------------- floor / world
floor_z = -0.45 if PRESET == "exploded" else lo.z - 0.26
bpy.ops.mesh.primitive_plane_add(size=8, location=(centre.x, centre.y, floor_z))
floor = bpy.context.object
add_material(floor, floor_mat)

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.010, 0.011, 0.013, 1)
bg.inputs[1].default_value = 1.0

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

if PRESET == "hero":
    target = Vector((0.035, 0, -0.020))
    cam.location = target + Vector((0.49, -0.60, 0.27))
    cam_data.lens = 62
elif PRESET == "thumb":
    target = Vector((0.055, 0, -0.052))
    cam.location = target + Vector((0.455, -0.673, 0.118))
    cam_data.lens = 50
elif PRESET == "exploded":
    target = Vector((0.035, 0, -0.048))
    cam.location = target + Vector((0.37, -0.47, 0.19))
    cam_data.lens = 58
else:
    size = max(hi - lo)
    target = centre + Vector((0.022, 0, 0))
    cam.location = target + Vector((0.50, -0.66, 0.42)).normalized() * (size * 3.05)
    cam_data.lens = 70

cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def area(name, loc, energy, sz, colour=(1, 1, 1), target_=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = sz
    ld.color = colour
    o = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(o)
    o.location = Vector(loc)
    t = target_ or target
    o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


area("key", target + Vector((-0.55, -0.75, 0.85)), 90, 0.55, (1.0, 0.94, 0.86))
area("rim", target + Vector((0.75, 0.55, 0.55)), 55, 0.45, (0.78, 0.88, 1.0))
area("fill", target + Vector((0.65, -0.70, 0.10)), 14, 0.8, (1.0, 1.0, 1.0))

# ---------------------------------------------------------------- render
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.render.resolution_x = 1000
scene.render.resolution_y = 1250
if PRESET == "thumb":
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = -1.2
scene.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("RENDERED", OUT)
