"""Preview renders of the assembly (visual checks) and the GDTF thumbnail.png.

Cycles on the CPU: works in `blender --background` without a GPU context. Few samples
and the denoiser keep a 1024 px thumbnail under a minute.
"""
import math

import bpy
from mathutils import Vector

from assembly import ROOT_NAME

RIG_COLLECTION = "Render rig"
SAMPLES = 32


def use_scene(name):
    """Scene the renders see: in the UI (MCP) a scene of its own, the user's scenes stay
    untouched; in `blender -b` the context scene, emptied of the factory startup objects
    (Cube, Light, Camera: nothing is saved)."""
    if bpy.context.window is not None:
        scene = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
        bpy.context.window.scene = scene
        return scene
    scene = bpy.context.scene
    scene.name = name
    for obj in list(scene.collection.objects):
        bpy.data.objects.remove(obj)
    return scene


def _rig_object(name, data, col):
    obj = bpy.data.objects.get(name) or bpy.data.objects.new(name, data)
    if obj.name not in col.objects:
        col.objects.link(obj)
    return obj


def _look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def ensure_rig(scene, target):
    col = bpy.data.collections.get(RIG_COLLECTION) or bpy.data.collections.new(RIG_COLLECTION)
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    cam_data = bpy.data.cameras.get("Preview camera") or bpy.data.cameras.new("Preview camera")
    cam_data.clip_start = 0.01
    scene.camera = _rig_object("Preview camera", cam_data, col)
    for name, energy, offset in (("Key light", 70, (1.2, -1.4, 1.6)), ("Rim light", 45, (-1.3, 1.2, 1.2)),
                                 ("Fill light", 20, (-1.4, -1.0, 0.4))):
        light = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
        light.energy, light.size = energy, 0.8
        obj = _rig_object(name, light, col)
        obj.location = Vector(target) + Vector(offset)
        _look_at(obj, target)
    world = scene.world or bpy.data.worlds.new("Preview world")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
    return scene.camera


def pose(axes=None, standing=True, leg_height=0.0):
    """axes: {Axis object name: (rotation axis 'X'/'Y'/'Z', degrees)}, e.g. {"Yoke": ("Z", 30),
    "Head": ("X", -55)}; standing = base on the floor (GDTF models are drawn hanging)."""
    root = bpy.data.objects[ROOT_NAME]
    root.rotation_euler = (0.0, math.pi if standing else 0.0, 0.0)
    root.location = (0.0, 0.0, leg_height if standing else 0.0)
    for name, (letter, degrees) in (axes or {}).items():
        obj = bpy.data.objects[name]
        rotation = [0.0, 0.0, 0.0]
        rotation["XYZ".index(letter)] = math.radians(degrees)
        obj.rotation_euler = rotation


def frame(objects, direction):
    """Camera target and distance that fit the objects seen along `direction`."""
    points = [obj.matrix_world @ Vector(c) for obj in objects for c in obj.bound_box]
    lo = Vector([min(p[i] for p in points) for i in range(3)])
    hi = Vector([max(p[i] for p in points) for i in range(3)])
    centre, radius = (lo + hi) / 2, (hi - lo).length / 2
    return centre, centre + Vector(direction).normalized() * radius * 3.8


def render(path, objects, direction=(0.9, -1.1, 0.7), size=(800, 800), lens=60, transparent=False):
    scene = bpy.context.scene
    target, location = frame(objects, direction)
    cam = ensure_rig(scene, target)
    cam.data.lens = lens
    cam.location = location
    _look_at(cam, target)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return path
