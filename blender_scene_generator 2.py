"""Render six blocky (Roblox-style) 3D horror shots with Blender in background mode."""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scenes3d  # noqa: E402

WIDTH, HEIGHT = 540, 960
FACE = math.pi / 2  # rotation that makes text face the camera
FPS = 24
SMOOTH = 3  # the workflow counts frames at 8 fps; render three times as many


def material(name, color, emission=0.0, roughness=0.7):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Roughness"].default_value = roughness
    if emission:
        node.inputs["Emission Color"].default_value = (*color, 1)
        node.inputs["Emission Strength"].default_value = emission
    return mat


def empty(name, location, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.parent = parent
    return obj


def box(location, size, mat, parent=None, bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.location = location
    obj.parent = parent
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj


def text(body, location, size, mat, parent=None):
    bpy.ops.object.text_add(location=(0, 0, 0))
    obj = bpy.context.object
    obj.data.body = body
    obj.data.size = size
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.location = location
    obj.rotation_euler = (FACE, 0, 0)
    obj.parent = parent
    obj.data.materials.append(mat)
    return obj


def character(name, location, mats):
    """Blocky avatar facing the camera (-Y). Joints are empties so limbs swing naturally."""
    skin, shirt, pants, dark, white = mats
    root = empty(name, location)
    for x in (-0.23, 0.23):
        box((x, 0, 0.45), (0.44, 0.45, 0.9), pants, root)
    body = empty(name + " body", (0, 0, 0.9), root)
    box((0, 0, 0.5), (0.92, 0.48, 1.0), shirt, body)
    arms = []
    for x in (-0.68, 0.68):
        shoulder = empty(name + " shoulder", (x, 0, 0.92), body)
        box((0, 0, -0.32), (0.42, 0.44, 0.78), shirt, shoulder)
        box((0, 0, -0.82), (0.40, 0.42, 0.24), skin, shoulder)
        arms.append(shoulder)
    neck = empty(name + " neck", (0, 0, 1.03), body)
    box((0, 0, 0.36), (0.72, 0.66, 0.70), skin, neck, bevel=0.14)
    box((0, 0.03, 0.74), (0.80, 0.74, 0.20), dark, neck, bevel=0.06)
    box((0, 0.34, 0.45), (0.80, 0.12, 0.68), dark, neck)
    eyes, pupils, brows = [], [], []
    for x in (-0.17, 0.17):
        eyes.append(box((x, -0.34, 0.43), (0.19, 0.03, 0.17), white, neck, bevel=0.04))
        pupils.append(box((x, -0.36, 0.43), (0.08, 0.03, 0.10), dark, neck, bevel=0.02))
        brows.append(box((x, -0.35, 0.58), (0.23, 0.04, 0.05), dark, neck, bevel=0))
    mouth = box((0, -0.34, 0.18), (0.26, 0.03, 0.05), dark, neck, bevel=0.02)
    return {"root": root, "body": body, "arms": arms, "neck": neck,
            "eyes": eyes, "pupils": pupils, "brows": brows, "mouth": mouth}


def fear(hero, amount):
    """0 = calm, 1 = terrified."""
    for side, eye in zip((-1, 1), hero["eyes"]):
        eye.scale = (1 + 0.15 * amount, 1, 1 + 0.45 * amount)
    for pupil in hero["pupils"]:
        pupil.scale = (1 - 0.45 * amount, 1, 1 - 0.45 * amount)
    for side, brow in zip((-1, 1), hero["brows"]):
        brow.rotation_euler[1] = side * 0.35 * amount
        brow.location.z = 0.58 + 0.07 * amount
    hero["mouth"].scale = (1 - 0.2 * amount, 1, 1 + 4.0 * amount)


def monster(location, mats):
    black, red = mats
    root = empty("monster", location)
    box((0, 0, 1.45), (1.15, 0.5, 1.7), black, root)
    for x in (-0.3, 0.3):
        box((x, 0, 0.3), (0.42, 0.45, 0.9), black, root)
    for x in (-0.8, 0.8):
        box((x, 0, 1.15), (0.34, 0.4, 2.0), black, root)
    head = empty("monster head", (0, 0, 2.75), root)
    box((0, 0, 0), (1.0, 0.7, 0.9), black, head, bevel=0.1)
    for x in (-0.22, 0.22):
        box((x, -0.37, 0.1), (0.2, 0.03, 0.09), red, head, bevel=0.02)
    box((0, -0.36, -0.22), (0.62, 0.03, 0.16), red, head, bevel=0)
    for i in range(6):
        box((-0.26 + i * 0.104, -0.385, -0.17 - 0.09 * (i % 2)), (0.05, 0.02, 0.09), black, head, bevel=0)
    return root


def phone(location, mats, big=False):
    black, screen, white, green, red = mats
    root = empty("phone", location)
    box((0, 0, 0), (0.62, 0.08, 1.16), black, root, bevel=0.06)
    box((0, -0.045, 0), (0.54, 0.015, 1.04), screen, root, bevel=0)
    text("DANIEL", (0, -0.062, 0.25), 0.13, white, root)
    text("3:00", (0, -0.062, 0.43), 0.09, white, root)
    buttons = [box((-0.14, -0.062, -0.33), (0.16, 0.02, 0.16), green, root, bevel=0.07),
               box((0.14, -0.062, -0.33), (0.16, 0.02, 0.16), red, root, bevel=0.07)]
    return root, buttons


def room(mats):
    wall, floor, wood, sheet, black, moon = mats
    box((0, 0, -0.1), (16, 16, 0.2), floor, bevel=0)
    box((0, 3.6, 4), (16, 0.2, 9), wall, bevel=0)
    box((-1.9, 3.45, 3.3), (1.9, 0.08, 2.2), moon, bevel=0)
    box((-1.9, 3.38, 3.3), (0.08, 0.08, 2.3), wood, bevel=0)
    box((-1.9, 3.38, 3.3), (2.0, 0.08, 0.08), wood, bevel=0)
    box((2.2, 3.35, 1.7), (1.4, 0.2, 3.4), wood)
    box((-1.0, 1.0, 0.3), (2.6, 1.8, 0.6), wood)
    box((-1.0, 1.0, 0.72), (2.5, 1.7, 0.25), sheet, bevel=0.1)
    box((-1.8, 1.0, 0.95), (0.7, 1.2, 0.22), moon if False else sheet, bevel=0.1)
    box((1.35, 0.5, 0.45), (0.8, 0.7, 0.9), wood)


def light(kind, location, energy, color, target=None, size=1.0):
    bpy.ops.object.light_add(type=kind, location=location)
    lamp = bpy.context.object
    lamp.data.energy = energy
    lamp.data.color = color
    if kind == "AREA":
        lamp.data.size = size
        lamp.rotation_euler = (Vector(target) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    return lamp


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return Vector(a).lerp(Vector(b), ease(t))


def build_scene(index, destination, frame_count=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    frame_count *= SMOOTH

    black = material("black", (0.004, 0.004, 0.008), roughness=1.0)
    skin = material("skin", (0.80, 0.48, 0.20))
    shirt = material("shirt", (0.03, 0.18, 0.55))
    pants = material("pants", (0.03, 0.04, 0.07))
    dark = material("hair", (0.025, 0.012, 0.006))
    white = material("white", (0.9, 0.9, 0.9), emission=0.5)
    wall = material("wall", (0.07, 0.09, 0.17))
    floor = material("floor", (0.09, 0.05, 0.035))
    wood = material("wood", (0.17, 0.075, 0.035))
    sheet = material("sheet", (0.25, 0.27, 0.36))
    moon = material("moon", (0.25, 0.45, 0.85), emission=1.2)
    red = material("red", (1.0, 0.01, 0.01), emission=5.0)
    green = material("green", (0.02, 0.6, 0.1), emission=1.5)
    screen = material("screen", (0.02, 0.09, 0.22), emission=1.0)

    room((wall, floor, wood, sheet, black, moon))
    hero = character("Daniel", (0, 0, 0), (skin, shirt, pants, dark, white))
    cell_mats = (black, screen, white, green, red)
    clock = empty("clock", (0.55, 3.45, 4.1))
    box((0, 0, 0), (1.3, 0.08, 0.55), black, clock)
    text("03:00", (0, -0.06, 0), 0.4, red, clock)

    cell = ghost = hand = None
    buttons = []
    if index == 1:
        cell, buttons = phone((1.35, 0.15, 1.55), cell_mats)
    elif index == 2:
        cell, buttons = phone((0.05, -2.3, 1.95), cell_mats)
    elif index >= 3:
        cell, buttons = phone((0, -0.05, -0.85), cell_mats)
        cell.parent = hero["arms"][1]
        cell.scale = (0.55, 0.55, 0.55)
        cell.rotation_euler = (math.pi, 0, 0)
    if index >= 3:
        ghost = monster((1.4, 2.6, 0), (black, red))
    if index == 5:
        hand = empty("hand", (-1.5, 0.4, 2.3))
        box((0, 0, 0), (0.5, 0.3, 0.3), black, hand)
        for i in range(4):
            box((0.36, -0.12, 0.12 - i * 0.09), (0.34, 0.07, 0.065), black, hand, bevel=0.01)

    key = light("AREA", (-3, -4, 5), 260, (0.55, 0.68, 1.0), (0, 0, 1.5), 3.0)
    light("AREA", (2.5, 2.0, 4), 180, (0.25, 0.4, 1.0), (0, 0, 2), 1.5)
    fill = light("POINT", (0.8, -1.6, 1.8), 40, (0.4, 0.65, 1.0))
    alarm = light("POINT", (1.4, 1.6, 2.6), 0, (1.0, 0.03, 0.02))

    camera_data = bpy.data.cameras.new("camera")
    camera = bpy.data.objects.new("camera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    for frame in range(1, frame_count + 1):
        p = (frame - 1) / max(1, frame_count - 1)
        seconds = p * 10
        root, neck, body = hero["root"], hero["neck"], hero["body"]
        left, right = hero["arms"]
        neck.rotation_euler = (0, 0, 0)
        body.location.z = 0.9 + 0.015 * math.sin(seconds * 2.2)
        left.rotation_euler = (0, 0.06, 0)
        right.rotation_euler = (0, -0.06, 0)
        shake = 0.0
        lens = 45

        if index == 0:  # wide shot: alone, looking around
            fear(hero, 0.2 * ease(p))
            neck.rotation_euler[2] = 0.7 * math.sin(p * math.pi * 2)
            eye, look = mix((1.8, -9.0, 3.4), (0, -6.2, 2.7), p), Vector((0, 0.5, 1.9))
        elif index == 1:  # phone buzzes, head snaps towards it
            ringing = math.sin(seconds * 3.5) > -0.3
            turn = ease((p - 0.2) * 5)
            neck.rotation_euler = (0.2 * turn, 0, 0.6 * turn)
            fear(hero, 0.45 * turn)
            cell.location = (1.35 + (0.04 * math.sin(seconds * 23) if ringing else 0), 0.15, 1.55)
            cell.rotation_euler = (0, 0.18 * math.sin(seconds * 18) if ringing else 0, 0)
            fill.location = (1.35, -0.6, 1.7)
            fill.data.energy = 90 if ringing else 15
            eye, look = mix((0.8, -6.5, 2.6), (1.2, -4.0, 2.1), p), mix((0.4, 0, 2.0), (0.9, 0, 1.8), p)
        elif index == 2:  # close-up: his own name is calling
            fear(hero, 0.4 + 0.5 * ease(p))
            cell.rotation_euler = (0, 0.05 * math.sin(seconds * 21), 0)
            pulse = 1 + 0.18 * abs(math.sin(seconds * 4))
            buttons[0].scale = (pulse, 1, pulse)
            eye, look = mix((0.5, -6.4, 2.4), (0.05, -4.6, 2.0), p), Vector((0.05, -2.3, 1.9))
            lens = 55
        elif index == 3:  # he answers, something rises behind him
            right.rotation_euler = (-2.35, -0.35, 0)
            neck.rotation_euler[1] = 0.12
            fear(hero, ease(p * 1.3))
            rise = ease((p - 0.25) * 1.8)
            ghost.location = (1.25, 2.6 - 1.0 * rise, -3.2 + 3.2 * rise)
            alarm.data.energy = 120 * rise
            eye, look = mix((-1.6, -6.4, 2.5), (-0.3, -5.6, 2.8), p), Vector((0.3, 0.6, 2.2))
        elif index == 4:  # frozen, the thing closes in
            right.rotation_euler = (-2.35, -0.35, 0)
            fear(hero, 1.0)
            for pupil in hero["pupils"]:
                pupil.location.x = (-0.17 if pupil.location.x < 0 else 0.17) + 0.04 * ease(p * 2)
            neck.rotation_euler[2] = -0.35 * ease((p - 0.65) * 3)
            ghost.location = (1.0 - 0.2 * p, 2.4 - 1.5 * ease(p), 0)
            alarm.data.energy = 60 + 140 * abs(math.sin(seconds * 3)) * p
            shake = 0.025 * p
            eye, look = mix((0.2, -5.4, 2.4), (0, -3.6, 2.4), p), Vector((0.15, 0, 2.35))
        else:  # hand on the shoulder, then jump scare
            fear(hero, 1.0)
            ghost.location = (-0.35, 1.3, 0)
            hand.location = mix((-1.7, 0.7, 2.9), (-0.98, -0.3, 1.9), (p - 0.1) / 0.45)
            neck.rotation_euler[2] = 0.5 * ease((p - 0.55) * 5)
            alarm.data.energy = 250 if int(seconds * 5) % 2 and p > 0.5 else 40
            key.data.energy = 30 if int(seconds * 7) % 3 == 0 and p > 0.5 else 260
            eye, look = mix((0, -6.0, 2.7), (-0.2, -4.8, 2.5), p), Vector((-0.2, 0, 2.3))
            if p > 0.82:  # the face lunges at the camera
                lunge = ease((p - 0.82) / 0.1)
                root.location = (6, 0, 0)
                hand.location = (6, 0, 0)
                ghost.location = (-0.2, 1.3 - 3.5 * lunge, -0.3)
                alarm.location = (0.8, -4.4, 3.2)
                alarm.data.energy = 130
                look = Vector((-0.2, ghost.location.y, 2.4))
                shake = 0.08

        camera.location = eye + Vector((shake * math.sin(seconds * 17), 0, shake * math.cos(seconds * 26)))
        camera.rotation_euler = (look - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera_data.lens = lens
        camera_data.keyframe_insert("lens", frame=frame)

        moving = [camera, root, body, neck, left, right, hero["mouth"], cell, ghost, hand]
        moving += hero["eyes"] + hero["pupils"] + hero["brows"] + buttons
        for obj in filter(None, moving):
            for path in ("location", "rotation_euler", "scale"):
                obj.keyframe_insert(path, frame=frame)
        for lamp in (key, fill, alarm):
            lamp.data.keyframe_insert("energy", frame=frame)
            lamp.keyframe_insert("location", frame=frame)

    finish(scene, destination, frame_count)


def finish(scene, destination, frame_count):
    """Shared render settings for every story."""
    engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 2
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 75  # keeps each CI job under 20 minutes
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = frame_count
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("night")
    world.color = (0.01, 0.014, 0.035)
    scene.world = world
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = str(destination.parent / f"{destination.stem}_frame_")
    destination.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(animation=True)
    print("Rendered 3D PNG sequence:", destination.parent / f"{destination.stem}_frame_####.png")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    language = args[args.index("--language") + 1] if "--language" in args else "it"
    scene_count = int(args[args.index("--scene-count") + 1]) if "--scene-count" in args else 6
    frame_count = int(args[args.index("--frame-count") + 1]) if "--frame-count" in args else 80
    scene_index = int(args[args.index("--scene-index") + 1]) if "--scene-index" in args else 0
    if not 1 <= scene_count <= 6 or not 2 <= frame_count <= 80 or not 0 <= scene_index <= 6:
        raise ValueError("scene-count must be 1..6, frame-count 2..80, scene-index 0..6")
    root = Path("output") / "render_work" / language
    root.mkdir(parents=True, exist_ok=True)
    story_path = Path("output") / "stories" / f"story_{language}.json"
    scenes = json.loads(story_path.read_text(encoding="utf-8"))["scenes"]
    if len(scenes) != 6:
        raise ValueError("The 3D renderer expects exactly six scenes.")
    indices = [scene_index - 1] if scene_index else list(range(scene_count))
    story = os.environ.get("STORY") or "daniel"
    for index in indices:
        if story != "daniel":
            scenes3d.build(sys.modules[__name__], story, index, root / f"scene_{index + 1}.mp4",
                           frame_count * SMOOTH)
            continue
        build_scene(index, root / f"scene_{index + 1}.mp4", frame_count=frame_count)


if __name__ == "__main__":
    main()
