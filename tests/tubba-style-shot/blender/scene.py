"""Build an editable, silent, stylized polar-balloon documentary shot.

Run:
  blender --background --python scene.py

The script saves an editable .blend and configures a silent H.264 render.
It does not create audio objects, narration, music, or sound effects.
"""
from __future__ import annotations

import math
import os
from pathlib import Path
import random

import bpy
from mathutils import Vector

SEED = 1907
FPS = 30
DURATION_SECONDS = 6
FRAME_END = FPS * DURATION_SECONDS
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
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False
scene.render.filepath = str(VIDEO_PATH)
scene.render.use_file_extension = True
scene.render.image_settings.color_depth = "8"
scene.render.filepath = str(VIDEO_PATH)
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass

# Use the newest Eevee identifier when available; fall back for earlier releases.
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except (TypeError, ValueError):
    scene.render.engine = "BLENDER_EEVEE"
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 64

# Silent H.264 output. No sound strips or audio objects are created by this scene.
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.ffmpeg.ffmpeg_preset = "GOOD"
try:
    scene.render.ffmpeg.audio_codec = "NONE"
except Exception:
    pass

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


def material(name, color, roughness=0.82, metallic=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat

MAT = {
    "snow": material("Snow | cold off-white", (0.72, 0.79, 0.82)),
    "snow_light": material("Snow | upper faces", (0.87, 0.91, 0.92)),
    "ice": material("Ice | blue-grey", (0.48, 0.60, 0.68)),
    "ice_dark": material("Ice | edge shadow", (0.26, 0.38, 0.47)),
    "water": material("Water | slate", (0.10, 0.17, 0.23), roughness=0.32),
    "mountain_a": material("Mountain | shadow blue", (0.25, 0.34, 0.43)),
    "mountain_b": material("Mountain | mid blue", (0.36, 0.46, 0.55)),
    "mountain_c": material("Mountain | lit blue", (0.49, 0.59, 0.67)),
    "mountain_snow": material("Mountain | snow facets", (0.77, 0.83, 0.86)),
    "wood_a": material("Timber | warm muted brown", (0.32, 0.20, 0.11)),
    "wood_b": material("Timber | sunlit plank", (0.48, 0.32, 0.19)),
    "wood_c": material("Timber | alternate plank", (0.39, 0.25, 0.15)),
    "wood_dark": material("Timber | deep seams", (0.12, 0.085, 0.06)),
    "balloon": material("Balloon | charcoal fabric", (0.105, 0.112, 0.13), roughness=0.95),
    "balloon_seam": material("Balloon | seam highlights", (0.12, 0.13, 0.15)),
    "ship": material("Ship | silhouette charcoal", (0.035, 0.045, 0.055)),
    "flag": material("Flag | muted ochre", (0.73, 0.57, 0.22)),
}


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


def add_faceted_mountain(name, x, y, width, height, depth, base_z=0.0):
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
    for key in ("mountain_a", "mountain_b", "mountain_c", "mountain_snow"):
        mesh.materials.append(MAT[key])
    mesh.polygons.foreach_set("material_index", [random.choice([0, 1, 2, 2, 3]) for _ in faces])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    COL_BG.objects.link(obj)
    return obj


# WORLD / GROUND
world = bpy.data.worlds.new("Polar blue world") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.035, 0.055, 0.095, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.45

add_cube("Snow shelf | wide foreground", (0, -2.0, -0.34), (42, 34, 0.55), MAT["snow"], COL_ENV)
add_cube("Dark water | behind ice shelf", (0, 12.0, -0.42), (50, 24, 0.26), MAT["water"], COL_ENV)

# DISTANT ANGULAR MOUNTAIN RANGE
mountains = [
    ( -9.0, 10.5, 9.0, 5.6, 2.5),
    ( -4.7, 11.0, 7.0, 4.7, 2.2),
    (  0.0, 12.2, 9.0, 6.0, 2.8),
    (  5.2, 11.6, 8.8, 5.3, 2.7),
    (  9.2, 10.4, 7.5, 4.5, 2.3),
]
for i, (x, y, w, h, d) in enumerate(mountains):
    add_faceted_mountain(f"Mountain ridge {i+1:02d}", x, y, w, h, d)

# Ice floes: seven-sided flat-shaded slabs with a darker bevel edge.
floe_specs = [
    (-5.7, -8.0, 1.15), (-3.2, -9.1, 1.0), (0.0, -8.8, 1.25),
    (3.1, -8.0, 1.05), (5.2, -6.2, 0.9), (-4.2, -5.5, 0.75),
    (1.7, -5.2, 0.85), (4.4, -10.0, 0.85), (-1.7, -11.0, 0.8),
    (7.2, -8.7, 0.9), (-7.0, -10.8, 0.85), (0.2, 2.8, 0.8),
    (4.0, 3.7, 0.7), (-4.5, 3.4, 0.65),
]
for i, (x, y, r) in enumerate(floe_specs):
    floe = add_cylinder(f"Ice floe {i+1:02d}", (x, y, -0.02), r, 0.16, MAT["ice_dark"], COL_ENV, vertices=7,
                        rotation=(0, 0, random.uniform(0, math.tau)))
    top = add_cylinder(f"Ice floe top {i+1:02d}", (x, y, 0.065), r * 0.92, 0.08, MAT["snow_light"], COL_ENV, vertices=7,
                       rotation=(0, 0, random.uniform(0, math.tau)))
    top.scale.z = 0.45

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
balloon_center = Vector((0.0, 0.0, 5.65))
balloon = add_ico_sphere("Balloon | charcoal envelope", balloon_center, 1.57, MAT["balloon"], COL_HERO,
                         subdivisions=3, scale=(1.0, 0.96, 1.12))
# Thin meridian seams are intentionally restrained.
for angle in (0, math.pi/2, math.pi, 3*math.pi/2):
    pts = []
    for j in range(21):
        phi = math.radians(12 + j * (156/20))
        x = 1.575 * math.sin(phi) * math.cos(angle)
        y = 1.51 * math.sin(phi) * math.sin(angle)
        z = 5.65 + 1.75 * math.cos(phi)
        pts.append((x, y, z))
    add_curve(f"Balloon seam {angle:.2f}", pts, 0.012, MAT["balloon_seam"], COL_HERO)
# Small suspension collar and four taut ropes to the timber deck.
add_cylinder("Balloon collar", (0, 0, 4.02), 0.36, 0.38, MAT["wood_dark"], COL_HERO, vertices=9)
for i, (sx, sy) in enumerate([(-0.92,-0.72),(0.92,-0.72),(-0.92,0.72),(0.92,0.72)]):
    add_curve(f"Suspension cable {i+1}", [(sx, sy, 3.92), (sx*0.9, sy*0.9, 4.25), (sx*0.62, sy*0.62, 4.62)],
              0.018, MAT["wood_dark"], COL_HERO)

# DISTANT SHIP SILHOUETTE WITH TWO MASTS.
def add_ship():
    verts = [(-1.0,-0.32,0.05),(1.0,-0.32,0.05),(0.72,0.32,0.05),(-0.72,0.32,0.05),(-0.65,0,0.42),(0.65,0,0.42)]
    faces = [(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(0,3,2,1)]
    mesh = bpy.data.meshes.new("Ship hull | mesh")
    mesh.from_pydata(verts, [], faces); mesh.materials.append(MAT["ship"]); mesh.update()
    hull = bpy.data.objects.new("Distant ship | hull", mesh); COL_BG.objects.link(hull)
    hull.location = (2.9, 6.2, 0.18)
    for i, (x, height) in enumerate([(-0.32, 2.5),(0.36, 1.9)]):
        add_cylinder(f"Ship mast {i+1}", (2.9+x, 6.2, 0.18+height/2), 0.035, height, MAT["ship"], COL_BG, vertices=6)
        sail_verts = [(2.9+x,6.16,0.38),(2.9+x+0.58,6.16,0.48),(2.9+x+0.02,6.16,0.38+height*0.78)]
        mesh = bpy.data.meshes.new(f"Ship sail {i+1} | mesh")
        mesh.from_pydata(sail_verts, [], [(0,1,2)]); mesh.materials.append(MAT["ship"]); mesh.update()
        sail = bpy.data.objects.new(f"Ship sail {i+1}", mesh); COL_BG.objects.link(sail)
add_ship()

# A small, low-contrast marker flag at the edge of the set.
add_cylinder("Flag pole", (2.8, -0.3, 1.0), 0.025, 2.0, MAT["wood_dark"], COL_HERO, vertices=6)
flag_mesh = bpy.data.meshes.new("Flag | simple triangle")
flag_mesh.from_pydata([(2.82,-0.32,1.8),(3.45,-0.32,1.65),(2.82,-0.32,1.48)], [], [(0,1,2)])
flag_mesh.materials.append(MAT["flag"]); flag_mesh.update()
flag = bpy.data.objects.new("Small ochre flag", flag_mesh); COL_HERO.objects.link(flag)

# CAMERA AND LIGHTS.
bpy.ops.object.camera_add(location=(5.0, -23.5, 8.2))
cam = bpy.context.object
cam.name = "CAM_01 | slow push-in"
cam.data.lens = 52
cam.data.sensor_width = 36
cam.data.clip_end = 300
move_to_collection(cam, COL_CAM)
scene.camera = cam

def point_camera(camera, target):
    direction = Vector(target) - camera.location
    camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

point_camera(cam, (0, 0.7, 3.35))
cam.location = (5.0, -23.5, 8.2)
cam.keyframe_insert(data_path="location", frame=1)
cam.keyframe_insert(data_path="rotation_euler", frame=1)
cam.location = (2.8, -18.9, 7.2)
point_camera(cam, (0, 0.3, 3.55))
cam.keyframe_insert(data_path="location", frame=FRAME_END)
cam.keyframe_insert(data_path="rotation_euler", frame=FRAME_END)
for fc in cam.animation_data.action.fcurves:
    for key in fc.keyframe_points:
        key.interpolation = "BEZIER"
        key.handle_left_type = "AUTO_CLAMPED"
        key.handle_right_type = "AUTO_CLAMPED"

# Lighting is broad and restrained, matching the cold outdoor reference.
bpy.ops.object.light_add(type="SUN", location=(-8, -10, 15))
sun = bpy.context.object; sun.name = "LGT_01 | cold soft sun"; sun.data.energy = 2.0
sun.rotation_euler = (math.radians(24), math.radians(-28), math.radians(-24))
move_to_collection(sun, COL_CAM)

bpy.ops.object.light_add(type="AREA", location=(-4, -8, 9))
fill = bpy.context.object; fill.name = "LGT_02 | soft frontal fill"
fill.data.energy = 520; fill.data.shape = "DISK"; fill.data.size = 9
fill.rotation_euler = (math.radians(20), 0, math.radians(-20))
move_to_collection(fill, COL_CAM)

# Scene metadata makes the experiment explicit in the editable project.
scene["project"] = "Visual Documentary Studio"
scene["shot_id"] = "TUBBA_STYLE_001"
scene["visual_reference"] = "User-supplied Tubba documentary video; visual style only"
scene["scope"] = "silent visual animation; no narration, music, speech, or SFX"
scene["seed"] = SEED
scene["output_video"] = str(VIDEO_PATH)
scene.render.filepath = str(VIDEO_PATH)
scene.frame_set(1)

# Select camera for a useful initial viewport, then save the editable project.
bpy.ops.object.select_all(action="DESELECT")
cam.select_set(True)
bpy.context.view_layer.objects.active = cam
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
print(f"Saved editable scene: {BLEND_PATH}")
print(f"Configured silent render: {VIDEO_PATH}")
print(f"Blender version: {bpy.app.version_string}")

# To render immediately, uncomment the next line or run Blender with --render-anim.
# bpy.ops.render.render(animation=True)
