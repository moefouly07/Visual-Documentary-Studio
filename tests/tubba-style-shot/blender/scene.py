"""Build an editable, stylized polar-balloon documentary shot (picture stage).

Run from tests/tubba-style-shot (arguments after "--" are read by this script):
  blender --background --python-exit-code 1 --python blender/scene.py
  blender --background --python-exit-code 1 --python blender/scene.py -- --stills renders/stills
  blender --background --python-exit-code 1 --python blender/scene.py -- --render

The script always saves an editable .blend configured for an H.264 picture-stage render (no audio stream).
Layout lives in layout.py; shot settings and palette live in ../shot.json.
It does not create audio objects, narration, music, or sound effects.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout as L

parser = argparse.ArgumentParser(prog="scene.py")
parser.add_argument("--stills", metavar="DIR", help="render first, middle and last frame as PNG")
parser.add_argument("--render", action="store_true", help="render the full picture-stage MP4 (no audio)")
parser.add_argument("--engine", choices=("eevee", "cycles"), default="eevee", help="cycles works without a GPU")
parser.add_argument("--samples", type=int, default=64)
parser.add_argument("--scale", type=int, default=100, help="resolution percentage")
ARGS = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

SEED = L.SHOT["seed"]
FPS = L.SHOT["fps"]
FRAME_END = FPS * L.SHOT["duration_seconds"]
ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "output"
RENDER_DIR = ROOT / "renders"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
RENDER_DIR.mkdir(parents=True, exist_ok=True)
BLEND_PATH = OUTPUT_DIR / "tubba_style_test.blend"
VIDEO_PATH = RENDER_DIR / "tubba_style_test.mp4"

random.seed(SEED)

# Start clean.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    # Keep cleanup conservative; only remove orphaned data from the newly cleared scene.
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.render.fps = FPS
scene.render.resolution_x, scene.render.resolution_y = L.SHOT["resolution"]
scene.render.resolution_percentage = ARGS.scale
scene.render.film_transparent = False
scene.render.use_file_extension = True
# "Standard" keeps the flat palette close to its hex targets (AgX shifts it).
scene.view_settings.view_transform = "Standard"

if ARGS.engine == "cycles":
    scene.render.engine = "CYCLES"
    scene.cycles.samples = ARGS.samples
else:
    # The Eevee identifier differs between Blender releases.
    try:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
    except (TypeError, ValueError):
        scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = ARGS.samples


def set_output(kind: str, file_format: str):
    # Blender 5 requires the media type to be chosen before the file format.
    settings = scene.render.image_settings
    if hasattr(settings, "media_type"):
        settings.media_type = kind
    settings.file_format = file_format


# H.264 picture-stage output. No sound strips or audio objects are created by this scene; audio is added at assembly.
set_output("VIDEO", "FFMPEG")
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
scene.render.ffmpeg.audio_codec = "NONE"
scene.render.filepath = str(VIDEO_PATH)

# Collections make the .blend editable and navigable.
def get_collection(name: str):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
    return col

COL_ENV = get_collection("ENVIRONMENT | polar coast")
COL_HERO = get_collection("HERO | balloon and timber frame")
COL_BG = get_collection("BACKGROUND | mountains and ship")
COL_CAM = get_collection("CAMERA & LIGHTS")


def move_to_collection(obj, collection):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)
    return obj


def material(name, hex_code, roughness=0.82, metallic=0.0):
    color = (*L.hex_to_linear(hex_code), 1.0)
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = color
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

P = L.SHOT["palette"]
MAT = {
    "snow": material("Snow | cold off-white", P["snow"]),
    "snow_light": material("Snow | upper faces", "#E8EEF1"),
    "ice": material("Ice | blue-grey", P["ice_shadow"]),
    "ice_dark": material("Ice | edge shadow", "#7F96A8"),
    "water": material("Water | slate", P["water"], roughness=0.6),
    "mountain_a": material("Mountain | shadow blue", P["distant_shadow"]),
    "mountain_b": material("Mountain | mid blue", "#71859A"),
    "mountain_c": material("Mountain | lit blue", "#8FA2B3"),
    "mountain_snow": material("Mountain | snow facets", P["snow"]),
    "wood_a": material("Timber | warm muted brown", P["timber"]),
    "wood_b": material("Timber | sunlit plank", "#96744F"),
    "wood_c": material("Timber | alternate plank", "#6F533A"),
    "wood_dark": material("Timber | deep seams", "#3B2C20"),
    "balloon": material("Balloon | charcoal fabric", P["hero"], roughness=0.95),
    "balloon_seam": material("Balloon | seam highlights", "#3A3E4B"),
    "ship": material("Ship | silhouette charcoal", "#161A20"),
    "flag": material("Flag | muted ochre", "#C69C4A"),
}


# Aerial haze: a little emission keeps the shaded mountain faces lighter than the sky.
for key in ("mountain_a", "mountain_b", "mountain_c", "mountain_snow"):
    bsdf = MAT[key].node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Emission Color"].default_value = (*L.hex_to_linear(P["upper_haze"]), 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.8
# Snow caps glow with their own colour so they still read as snow at a distance.
cap = MAT["mountain_snow"].node_tree.nodes.get("Principled BSDF")
cap.inputs["Emission Color"].default_value = (*L.hex_to_linear(P["snow"]), 1.0)
cap.inputs["Emission Strength"].default_value = 0.3


def add_cube(name, location, dimensions, mat, collection, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if bevel > 0:
        mod = obj.modifiers.new("Tiny edge catch", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return move_to_collection(obj, collection)


def add_ico_sphere(name, location, radius, mat, collection, subdivisions=3, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=radius, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    if mat:
        obj.data.materials.append(mat)
    return move_to_collection(obj, collection)


def add_cylinder(name, location, radius, depth, mat, collection, vertices=8, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    return move_to_collection(obj, collection)


def add_beam(name, p1, p2, width, depth, mat, collection):
    a, b = Vector(p1), Vector(p2)
    delta = b - a
    obj = add_cube(name, (a + b) / 2, (width, depth, delta.length), mat, collection)
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = delta.to_track_quat("Z", "Y")
    return obj


def add_curve(name, points, bevel, mat, collection, cyclic=False):
    curve = bpy.data.curves.new(name, type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth = bevel
    curve.bevel_resolution = 1
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for dst, src in zip(spline.points, points):
        dst.co = (*Vector(src), 1.0)
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, curve)
    collection.objects.link(obj)
    if mat:
        curve.materials.append(mat)
    return obj


def add_faceted_mountain(name, x, y, width, height, depth, base_z=L.WATER_TOP):
    # Large, deliberately simple facets: a readable stylized silhouette at phone size.
    verts = [
        (-width / 2, -depth / 2, base_z),
        ( width / 2, -depth / 2, base_z),
        (0.0, -depth / 2, base_z + height),
        (-width / 2, depth / 2, base_z),
        ( width / 2, depth / 2, base_z),
        (0.0, depth / 2, base_z + height * 0.88),
        (0.0, 0.0, base_z + height * 0.55),
    ]
    verts = [(vx + x, vy + y, vz) for vx, vy, vz in verts]
    faces = [(0, 1, 6), (1, 4, 6), (4, 5, 6), (5, 3, 6), (3, 0, 6), (0, 2, 6), (2, 1, 6)]
    mesh = bpy.data.meshes.new(name + " | facets")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.clear()
    for key in ("mountain_a", "mountain_b", "mountain_c"):
        mesh.materials.append(MAT[key])
    mesh.polygons.foreach_set("material_index", [random.choice([0, 1, 1, 2]) for _ in faces])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    COL_BG.objects.link(obj)
    add_snow_cap(name, verts)
    return obj


def add_snow_cap(name, verts, size=0.42):
    # Two triangles lying on the front faces, just below the front peak.
    peak = verts[2]
    toward = lambda i: tuple(p + (verts[i][k] - p) * size for k, p in enumerate(peak))
    points = [(x, y - 0.03, z) for x, y, z in (peak, toward(0), toward(6), toward(1))]
    mesh = bpy.data.meshes.new(name + " | snow cap")
    mesh.from_pydata(points, [], [(0, 1, 2), (0, 2, 3)])
    mesh.materials.append(MAT["mountain_snow"])
    mesh.update()
    COL_BG.objects.link(bpy.data.objects.new(name + " | snow cap", mesh))


# WORLD / WATER / ICE
world = bpy.data.worlds.new("Polar blue world") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
background = world.node_tree.nodes["Background"]
background.inputs["Color"].default_value = (*L.hex_to_linear(P["deep_sky"]), 1.0)
background.inputs["Strength"].default_value = 1.0

add_cube("Water | open polar sea", (0, 0.0, L.WATER_TOP - 0.13), (60, 70, 0.26), MAT["water"], COL_ENV)


def add_prism(name, outline, z_bottom, z_top, top_mat, side_mat, collection):
    n = len(outline)
    verts = [(x, y, z_bottom) for x, y in outline] + [(x, y, z_top) for x, y in outline]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh = bpy.data.meshes.new(name + " | mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(side_mat)
    mesh.materials.append(top_mat)
    mesh.polygons.foreach_set("material_index", [1 if i == 1 else 0 for i in range(len(faces))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj


add_prism("Ice shelf | under structure", L.SHELF_OUTLINE, L.WATER_TOP - 0.1, L.SHELF_TOP,
          MAT["snow"], MAT["ice"], COL_ENV)

# DISTANT ANGULAR MOUNTAIN RANGE
for i, (x, y, w, h, d) in enumerate(L.MOUNTAINS):
    add_faceted_mountain(f"Mountain ridge {i+1:02d}", x, y, w, h, d)

# Ice floes: seven-sided slabs with a darker edge, riding just above the water.
for i, (x, y, r) in enumerate(L.FLOES):
    turn = random.uniform(0, math.tau)
    add_cylinder(f"Ice floe {i+1:02d}", (x, y, L.WATER_TOP + 0.04), r, 0.16, MAT["ice_dark"], COL_ENV,
                 vertices=7, rotation=(0, 0, turn))
    add_cylinder(f"Ice floe top {i+1:02d}", (x, y, L.WATER_TOP + 0.145), r * 0.9, 0.05, MAT["snow_light"], COL_ENV,
                 vertices=7, rotation=(0, 0, turn))

# CENTRAL TIMBER STRUCTURE — a visual reconstruction motif, not a historical claim.
add_cube("Timber body | core", (0, 0, 1.85), (3.75, 2.25, 3.55), MAT["wood_a"], COL_HERO)
# Front-facing vertical planks.
for i, x in enumerate([-1.55, -1.10, -0.65, -0.20, 0.25, 0.70, 1.15, 1.60]):
    m = [MAT["wood_b"], MAT["wood_c"], MAT["wood_a"]][i % 3]
    add_cube(f"Front plank {i+1:02d}", (x, -1.145, 1.9), (0.40, 0.10, 3.30), m, COL_HERO)
# Side planks add enough volume to read as a 3D structure.
for side in (-1, 1):
    for i, y in enumerate([-0.85, -0.35, 0.15, 0.65, 0.95]):
        add_cube(f"Side plank {side}_{i+1}", (side*1.89, y, 1.9), (0.10, 0.46, 3.3), MAT["wood_c"] if i%2 else MAT["wood_b"], COL_HERO)
# Heavy horizontal rails and corner posts.
for z in (0.25, 0.55, 3.48):
    add_cube(f"Front rail {z:.2f}", (0, -1.25, z), (4.0, 0.18, 0.18), MAT["wood_dark"], COL_HERO)
    add_cube(f"Back rail {z:.2f}", (0, 1.25, z), (4.0, 0.18, 0.18), MAT["wood_a"], COL_HERO)
for x in (-1.85, 1.85):
    for y in (-1.18, 1.18):
        add_cube(f"Corner post {x}_{y}", (x, y, 1.9), (0.22, 0.22, 3.65), MAT["wood_dark"], COL_HERO)
# Diagonal braces on the visible front face.
add_beam("Front brace left", (-1.65, -1.36, 0.7), (-0.65, -1.36, 3.25), 0.13, 0.13, MAT["wood_dark"], COL_HERO)
add_beam("Front brace right", (0.55, -1.36, 0.7), (1.55, -1.36, 3.25), 0.13, 0.13, MAT["wood_dark"], COL_HERO)
# Top deck.
add_cube("Timber roof deck", (0, 0, 3.75), (4.05, 2.55, 0.22), MAT["wood_b"], COL_HERO)

# HERO BALLOON — dark, faceted sphere with subtle fabric seams.
cx, cy, cz = L.BALLOON_CENTER
rx, ry, rz = L.BALLOON_RADII
envelope = add_ico_sphere("Balloon | charcoal envelope", L.BALLOON_CENTER, rx, MAT["balloon"], COL_HERO,
                          subdivisions=3, scale=(1.0, ry / rx, rz / rx))
bpy.context.view_layer.update()
# Thin meridian seams, ray-cast onto the facets so they never float off the silhouette.
stretch = (1.0, ry / rx, rz / rx)
for angle in (0, math.pi/2, math.pi, 3*math.pi/2):
    pts = []
    for j in range(61):
        phi = math.radians(12 + j * (156/60))
        ray = (math.sin(phi) * math.cos(angle), math.sin(phi) * math.sin(angle), math.cos(phi))
        found, hit, _normal, _face = envelope.ray_cast(
            Vector([v * rx * 2 for v in ray]), Vector([-v for v in ray]))
        if found:
            pts.append(tuple(c + h * k * 1.004 for c, h, k in zip(L.BALLOON_CENTER, hit, stretch)))
    add_curve(f"Balloon seam {angle:.2f}", pts, 0.012, MAT["balloon_seam"], COL_HERO)
# Neck under the envelope and four taut cables down to the deck.
add_cylinder("Balloon collar", (cx, cy, cz - rz - 0.02), 0.32, 0.28, MAT["wood_dark"], COL_HERO, vertices=9)
for i, (foot, anchor) in enumerate(L.cables()):
    add_curve(f"Suspension cable {i+1}", [foot, anchor], 0.022, MAT["wood_a"], COL_HERO)

# DISTANT SHIP SILHOUETTE WITH TWO MASTS.
def add_ship():
    sx, sy = L.SHIP_XY
    base = L.WATER_TOP - 0.1  # hull sits slightly below the waterline
    verts = [(-1.0,-0.32,0.42),(1.0,-0.32,0.42),(0.72,0.32,0.42),(-0.72,0.32,0.42),(-0.65,0,0.05),(0.65,0,0.05)]
    faces = [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(0,3,2,1)]
    mesh = bpy.data.meshes.new("Ship hull | mesh")
    mesh.from_pydata(verts, [], faces); mesh.materials.append(MAT["ship"]); mesh.update()
    hull = bpy.data.objects.new("Distant ship | hull", mesh); COL_BG.objects.link(hull)
    hull.location = (sx, sy, base)
    for i, (x, height) in enumerate([(-0.32, 2.5),(0.36, 1.9)]):
        add_cylinder(f"Ship mast {i+1}", (sx+x, sy, base+0.4+height/2), 0.035, height, MAT["ship"], COL_BG, vertices=6)
        sail_verts = [(sx+x,sy-0.04,base+0.6),(sx+x+0.58,sy-0.04,base+0.7),(sx+x+0.02,sy-0.04,base+0.4+height*0.9)]
        mesh = bpy.data.meshes.new(f"Ship sail {i+1} | mesh")
        mesh.from_pydata(sail_verts, [], [(0,1,2)]); mesh.materials.append(MAT["ship"]); mesh.update()
        sail = bpy.data.objects.new(f"Ship sail {i+1}", mesh); COL_BG.objects.link(sail)
add_ship()

# A small, low-contrast marker flag at the edge of the set.
add_cylinder("Flag pole", (-3.0, -0.3, L.SHELF_TOP + 1.0), 0.025, 2.0, MAT["wood_dark"], COL_HERO, vertices=6)
flag_mesh = bpy.data.meshes.new("Flag | simple triangle")
flag_mesh.from_pydata([(-2.98,-0.32,2.0),(-2.35,-0.32,1.85),(-2.98,-0.32,1.68)], [], [(0,1,2)])
flag_mesh.materials.append(MAT["flag"]); flag_mesh.update()
flag = bpy.data.objects.new("Small ochre flag", flag_mesh); COL_HERO.objects.link(flag)

# CAMERA AND LIGHTS.
CAMERA = L.SHOT["camera"]
bpy.ops.object.camera_add(location=CAMERA["start"]["location"])
cam = bpy.context.object
cam.name = "CAM_01 | slow push-in"
cam.data.lens = CAMERA["lens_mm"]
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = CAMERA["sensor_height_mm"]
cam.data.clip_end = 300
move_to_collection(cam, COL_CAM)
scene.camera = cam

def point_camera(camera, target):
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

# New keyframes default to Bezier easing, so no F-curve editing is needed
# (Action.fcurves no longer exists in Blender 5).
for key, frame in (("start", 1), ("end", FRAME_END)):
    cam.location = Vector(CAMERA[key]["location"])
    point_camera(cam, CAMERA[key]["target"])
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)

# Lighting is broad and restrained, matching the cold outdoor reference.
bpy.ops.object.light_add(type="SUN", location=(-8, -10, 15))
sun = bpy.context.object; sun.name = "LGT_01 | cold soft sun"; sun.data.energy = 2.8
sun.rotation_euler = (math.radians(24), math.radians(-28), math.radians(-24))
move_to_collection(sun, COL_CAM)

bpy.ops.object.light_add(type="AREA", location=(-4, -8, 9))
fill = bpy.context.object; fill.name = "LGT_02 | soft frontal fill"
fill.data.energy = 520; fill.data.shape = "DISK"; fill.data.size = 9
fill.rotation_euler = (math.radians(20), 0, math.radians(-20))
move_to_collection(fill, COL_CAM)

bpy.ops.object.light_add(type="SUN", location=(10, -12, 8))
rim = bpy.context.object; rim.name = "LGT_03 | cool sky fill from the right"
rim.data.energy = 0.9
rim.data.color = (0.62, 0.74, 1.0)
rim.rotation_euler = Vector((-0.6, 0.7, -0.4)).to_track_quat("-Z", "Y").to_euler()
move_to_collection(rim, COL_CAM)

# Scene metadata makes the experiment explicit in the editable project.
scene["project"] = "Visual Documentary Studio"
scene["shot_id"] = "TUBBA_STYLE_001"
scene["visual_reference"] = "User-supplied Tubba documentary video; visual style only"
scene["scope"] = "picture-stage visual render; audio is added at assembly"
scene["seed"] = SEED
scene["output_video"] = str(VIDEO_PATH)
scene.frame_set(1)

# Select camera for a useful initial viewport, then save the editable project.
bpy.ops.object.select_all(action="DESELECT")
cam.select_set(True)
bpy.context.view_layer.objects.active = cam
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
print(f"Saved editable scene: {BLEND_PATH}")
print(f"Configured picture-stage render: {VIDEO_PATH}")
print(f"Blender version: {bpy.app.version_string}")

if ARGS.stills:
    stills = Path(ARGS.stills).resolve()
    stills.mkdir(parents=True, exist_ok=True)
    set_output("IMAGE", "PNG")
    scene.render.image_settings.color_mode = "RGB"
    for frame in (1, FRAME_END // 2, FRAME_END):
        scene.frame_set(frame)
        scene.render.filepath = str(stills / f"frame_{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
    set_output("VIDEO", "FFMPEG")
    scene.render.filepath = str(VIDEO_PATH)

if ARGS.render:
    bpy.ops.render.render(animation=True)
