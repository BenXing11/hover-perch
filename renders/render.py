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

import bmesh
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

    Kept for the older prop helpers; the headphone is now revolved.
    """
    for poly in obj.data.polygons:
        poly.use_smooth = abs(poly.normal[axis]) < 0.9


perch_mat = make_mat("petg", (0.026, 0.052, 0.044), 0.40, 0.25)
jaw_mat = make_mat("petg_jaw", (0.045, 0.080, 0.066), 0.42, 0.20)
screw_mat = make_mat("petg_screw", (0.32, 0.105, 0.035), 0.44, 0.15)
desk_mat = make_mat("desk", (0.105, 0.070, 0.048), 0.55)
band_mat = make_mat("band", (0.020, 0.020, 0.022), 0.42)
pad_mat = make_mat("pad", (0.045, 0.043, 0.040), 0.62)
shell_mat = make_mat("shell", (0.052, 0.054, 0.059), 0.38, 0.25)
cushion_mat = make_mat("cushion", (0.026, 0.024, 0.023), 0.82)
driver_mat = make_mat("driver", (0.024, 0.023, 0.022), 0.70)
plate_mat = make_mat("plate", (0.34, 0.335, 0.325), 0.32)
plate_mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.35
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
    BAR_TOP = BAR.z + 0.006            # top face of the 12 mm bar
    BAR_BOTTOM = BAR.z - 0.006
    CONTACT = BAR_TOP + 0.0004         # prop rests 0.4 mm proud: no z-fighting
    CUP_X, CUP_Z, CUP_R = 60.0, -112.0, 39.2
    PIN_Z = -96.4
    PROP_Y = 30.0                      # hang point along the bar

    parts = []

    def W(x, y, z):
        """Prop-local millimetres -> scene metres, contact plane at zero."""
        return (BAR.x + x * 0.001, (y + PROP_Y) * 0.001, CONTACT + z * 0.001)

    def add_mesh(name, verts, faces, material, weld=False, split=32.0):
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        if weld:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        me.validate(verbose=False)
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        add_material(ob, material)
        for poly in me.polygons:
            poly.use_smooth = True
        smooth_shade(ob, split)
        parts.append(ob)
        return ob

    def box(name, c, size, material, bevel=0.0, rot_x=0.0):
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        t = math.radians(rot_x)
        ct, st = math.cos(t), math.sin(t)
        verts = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    y, z = sy * hy, sz * hz
                    verts.append(W(c[0] + sx * hx, c[1] + y * ct - z * st,
                                   c[2] + y * st + z * ct))
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
                 (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        ob = add_mesh(name, verts, faces, material, split=30.0)
        if bevel:
            m = ob.modifiers.new("bev", "BEVEL")
            m.width = bevel * 0.001
            m.segments = 3
            m.limit_method = "ANGLE"
            m.angle_limit = math.radians(30)
        return ob

    def cyl_y(name, c, radius, length, material, seg=48):
        verts = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            for sy in (-0.5, 0.5):
                verts.append(W(c[0] + radius * math.cos(a), c[1] + sy * length,
                               c[2] + radius * math.sin(a)))
        faces = []
        for k in range(seg):
            k2 = (k + 1) % seg
            faces.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
        faces.append(tuple(range(0, 2 * seg, 2)))
        faces.append(tuple(range(2 * seg - 1, 0, -2)))
        return add_mesh(name, verts, faces, material)

    def sweep(name, path, half_w, half_t, material, plane="xz", x0=0.0,
              corner=1.6, n=4, split=34.0):
        """Sweep a rounded-rectangle ribbon along a 2D centreline.

        plane "xz" lays the ribbon's width along Y (the headband); plane "yz"
        lays it along X (the yoke arms).
        """
        pts = [Vector(p) for p in path]
        prof = []
        r = corner
        for cu, cv, a0 in ((half_w - r, half_t - r, 0.0),
                           (-(half_w - r), half_t - r, 90.0),
                           (-(half_w - r), -(half_t - r), 180.0),
                           (half_w - r, -(half_t - r), 270.0)):
            for k in range(n + 1):
                ang = math.radians(a0 + 90.0 * k / n)
                prof.append((cu + r * math.cos(ang), cv + r * math.sin(ang)))
        verts = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            nrm = Vector((-t.y, t.x))
            for u, v in prof:
                q = p + nrm * v
                if plane == "xz":
                    verts.append(W(q.x, u + x0, q.y))
                else:
                    verts.append(W(x0 + u, q.x, q.y))
        m = len(prof)
        faces = []
        for i in range(len(pts) - 1):
            for k in range(m):
                k2 = (k + 1) % m
                faces.append((i * m + k, i * m + k2,
                              (i + 1) * m + k2, (i + 1) * m + k))
        faces.append(tuple(range(m - 1, -1, -1)))
        faces.append(tuple(range((len(pts) - 1) * m, len(pts) * m)))
        return add_mesh(name, verts, faces, material, weld=True, split=split)

    def revolve(name, profile, material, sign, yaw):
        """Spin an (axial, radius) profile about the cup's X axis.

        `sign` puts the cup on +X or -X; the cup then yaws about the vertical
        through its centre, the swivel its yoke implies.
        """
        seg = 72
        t = math.radians(yaw)
        ct, st = math.cos(t), math.sin(t)
        verts = []
        for a, r in profile:
            for k in range(seg):
                ph = 2 * math.pi * k / seg
                px, py = sign * a, r * math.cos(ph)
                verts.append(W(sign * CUP_X + px * ct - py * st,
                               px * st + py * ct,
                               CUP_Z + r * math.sin(ph)))
        m = len(profile)
        faces = []
        for i in range(m - 1):
            for k in range(seg):
                k2 = (k + 1) % seg
                faces.append((i * seg + k, (i + 1) * seg + k,
                              (i + 1) * seg + k2, i * seg + k2))
        return add_mesh(name, verts, faces, material, weld=True)

    def _arc(c, r, a0, a1, n):
        return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
                 c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
                for k in range(n + 1)]

    def _bez(p0, p1, p2, p3, n):
        out = []
        for k in range(n + 1):
            t = k / n
            s = 1 - t
            out.append((
                s ** 3 * p0[0] + 3 * s * s * t * p1[0] + 3 * s * t * t * p2[0] + t ** 3 * p3[0],
                s ** 3 * p0[1] + 3 * s * s * t * p1[1] + 3 * s * t * t * p2[1] + t ** 3 * p3[1]))
        return out

    def _dedup(path):
        out = []
        for p in path:
            if not out or abs(p[0] - out[-1][0]) > 1e-6 or abs(p[1] - out[-1][1]) > 1e-6:
                out.append(p)
        return out

    # ---- band: a flat ribbon arching over the bar, cups below either side
    right = _dedup(
        [(0.0, 5.2), (7.5, 5.2), (15.0, 5.2)]
        + _arc((15.0, -6.8), 12.0, 90.0, 0.0, 14)
        + _bez((27.0, -6.8), (27.4, -30.0), (50.0, -52.0), (55.5, -69.5), 36))
    path = _dedup([(-x, z) for x, z in reversed(right)] + right)
    sweep("band", path, 15.5, 2.6, band_mat)
    pad = box("band_pad", (0.0, 0.0, 1.4), (23.0, 28.0, 2.8), pad_mat, bevel=1.0)

    HOUSING = [
        (15.2, 0.0), (15.0, 11.0), (14.5, 18.0), (13.9, 20.9),
        (13.2, 21.5), (12.5, 22.1), (11.8, 22.4), (11.2, 22.8),
        (10.6, 23.6), (9.0, 26.6), (7.3, 30.0), (5.8, 33.2),
        (4.8, 35.8), (4.1, 37.6), (3.4, 38.8), (1.4, 39.2),
        (-10.4, 39.2), (-12.2, 39.0), (-13.0, 38.2), (-13.5, 37.0),
        (-13.6, 35.4), (-13.0, 33.8), (-12.6, 32.4), (-12.6, 0.0),
    ]
    CUSHION = [
        (-13.4, 37.2), (-15.2, 38.6), (-18.4, 39.0), (-21.6, 38.4),
        (-24.4, 36.9), (-26.6, 34.6), (-28.2, 31.8), (-29.0, 29.2),
        (-29.3, 27.0), (-29.3, 24.6), (-28.7, 22.9), (-27.0, 21.8),
        (-24.2, 21.4), (-18.6, 21.3), (-13.4, 21.2), (-13.4, 37.2),
    ]
    PLATE = [(16.0, 0.0), (16.0, 19.4), (15.4, 20.6), (14.0, 20.6), (14.0, 0.0)]
    DRIVER = [(-13.0, 0.0), (-13.0, 21.6), (-13.5, 21.6), (-13.5, 0.0)]

    for sign in (-1, 1):
        tag = "R" if sign > 0 else "L"
        yaw = sign * 6.0
        revolve("housing_" + tag, HOUSING, shell_mat, sign, yaw)
        revolve("plate_" + tag, PLATE, plate_mat, sign, yaw)
        revolve("cushion_" + tag, CUSHION, cushion_mat, sign, yaw)
        revolve("driver_" + tag, DRIVER, driver_mat, sign, yaw)

        # yoke: crossbar under the band's end, two arms hugging the cup,
        # a pivot pin through the cup's upper flank
        sx = sign * 55.0
        box("yoke_" + tag, (sx, 0.0, -68.0), (21.0, 32.0, 9.0), shell_mat, bevel=2.4)
        for side in (-1, 1):
            arm = _arc((0.0, CUP_Z), 44.5, 83.0, 20.5, 20)
            if side < 0:
                arm = [(-y, z) for y, z in arm]
            sweep("arm_%s%d" % (tag, side), arm, 6.0, 2.4, shell_mat,
                  plane="yz", x0=sx, split=40.0)
            cyl_y("pin_cap_%s%d" % (tag, side),
                  (sign * CUP_X, side * 42.5, PIN_Z), 8.0, 5.0, shell_mat)
        cyl_y("pin_" + tag, (sign * CUP_X, 0.0, PIN_Z), 6.2, 84.0, band_mat)

    # ---- the prop has to rest on the bar, never pass through it
    def world_verts(ob):
        return [ob.matrix_world @ v.co for v in ob.data.vertices]

    pad_gap = min(v.z for v in world_verts(pad)) - BAR_TOP
    print("  contact gap: %+.4f m" % pad_gap)
    assert 0.0001 < pad_gap < 0.0012, "headband pad is not sitting on the bar"

    bx0, bx1 = BAR.x - 0.010, BAR.x + 0.010     # inside the CAD 2 mm chamfer
    bz0, bz1 = BAR_BOTTOM + 0.002, BAR_TOP - 0.002
    clashes = [(ob.name, tuple(round(c, 4) for c in v))
               for ob in parts for v in world_verts(ob)
               if bx0 < v.x < bx1 and bz0 < v.z < bz1 and -0.068 < v.y < 0.068]
    print("  bar clashes: %d vertices" % len(clashes))
    assert not clashes, clashes[:4]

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
    target = Vector((0.070, 0.016, -0.050))
    cam.location = target + Vector((0.455, -0.553, 0.222))
    cam_data.lens = 62
elif PRESET == "thumb":
    target = Vector((0.030, 0.020, -0.050))
    cam.location = target + Vector((0.505, -0.735, 0.155))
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
