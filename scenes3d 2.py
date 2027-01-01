"""3D shots for the extra stories. `g` is the blender_scene_generator module."""
import math
import random

import bpy
from mathutils import Vector

import library


def build(g, story, index, destination, frame_count):
    if story in library.SPECS:
        return library.build(g, story, index, destination, frame_count)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    m, box, ease, mix = g.material, g.box, g.ease, g.mix

    black = m("black", (0.004, 0.004, 0.008), roughness=1.0)
    skin, dark = m("skin", (0.80, 0.48, 0.20)), m("hair", (0.025, 0.012, 0.006))
    white = m("white", (0.9, 0.9, 0.9), emission=0.5)
    red = m("red", (1.0, 0.01, 0.01), emission=5.0)
    pants = m("pants", (0.03, 0.04, 0.07))
    shirt_color = {"scuola": (0.35, 0.04, 0.04), "bosco": (0.35, 0.06, 0.25),
                   "corridoio": (0.05, 0.22, 0.08)}[story]
    hero = g.character("hero", (0, 0, 0), (skin, m("shirt", shirt_color), pants, dark, white))
    root, neck = hero["root"], hero["neck"]
    moving = [root, neck, hero["body"], hero["mouth"]] + hero["arms"]
    moving += hero["eyes"] + hero["pupils"] + hero["brows"]
    ghost = g.monster((0, 30, 0), (black, red))
    moving.append(ghost)
    rng = random.Random(7)
    props, figures, friend, door = [], [], None, None
    letters = None

    if story == "scuola":
        wall, floor = m("wall", (0.12, 0.17, 0.12)), m("floor", (0.14, 0.09, 0.05))
        wood, board = m("wood", (0.25, 0.12, 0.04)), m("board", (0.006, 0.05, 0.025))
        box((0, 0, -0.1), (18, 18, 0.2), floor, bevel=0)
        box((0, 3.6, 4), (18, 0.2, 9), wall, bevel=0)
        box((0, 3.45, 3.4), (5.4, 0.1, 2.5), wood)
        box((0, 3.38, 3.4), (5.1, 0.05, 2.25), board, bevel=0)
        for x in (-3.0, -1.5, 1.5, 3.0):
            for y in (-1.6, 0.6, 2.2):
                desk = g.empty("desk", (x, y, 0))
                box((0, 0, 0.95), (1.05, 0.7, 0.12), wood, desk)
                for lx in (-0.42, 0.42):
                    box((lx, 0, 0.45), (0.09, 0.55, 0.9), black, desk)
                if x == 1.5 and y == -1.6:
                    props.append(desk)
        if index in (2, 4, 5):
            if index == 2:
                letters = g.text("", (0, 3.3, 3.4), 0.95, white)
            else:
                for row in range(4):
                    g.text("LUCA  LUCA  LUCA", (0, 3.3, 4.2 - row * 0.55), 0.45, white)
        moving += props
    elif story == "bosco":
        grass = m("grass", (0.015, 0.05, 0.025))
        trunk, leaves = m("trunk", (0.07, 0.03, 0.015)), m("leaves", (0.008, 0.07, 0.035))
        box((0, 0, -0.1), (40, 40, 0.2), grass, bevel=0)
        box((0, 12, 6), (44, 0.2, 14), m("sky", (0.02, 0.04, 0.12), emission=0.6), bevel=0)
        box((-2.4, 11.8, 7), (1.4, 0.1, 1.4), m("moon", (0.7, 0.8, 1.0), emission=2.0), bevel=0.6)
        for _ in range(38):
            x, y = rng.choice((-1, 1)) * rng.uniform(2.2, 9), rng.uniform(-1, 10)
            height = rng.uniform(3.5, 6)
            box((x, y, height / 2), (0.4, 0.4, height), trunk)
            for level in range(3):
                width = 1.9 - level * 0.5
                box((x, y, height - 0.9 + level * 0.65), (width, width, 0.65), leaves, bevel=0.15)
        friend = g.character("Marco", (1.0, 0, 0), (skin, m("shirt2", (0.03, 0.15, 0.5)), pants,
                             m("hair2", (0.3, 0.15, 0.02)), white))
        root.location.x = -0.8
        eyes = g.empty("eyes", (-1.5, 6, -5))
        for x in (-0.25, 0.25):
            box((x, 0, 0), (0.22, 0.05, 0.1), red, eyes)
        props.append(eyes)
        moving += [eyes, friend["root"], friend["neck"], friend["mouth"]] + friend["pupils"]
    else:
        wall, floor = m("wall", (0.20, 0.15, 0.08)), m("floor", (0.12, 0.02, 0.02))
        wood, gold = m("wood", (0.09, 0.035, 0.015)), m("gold", (0.8, 0.5, 0.1), emission=0.4)
        box((0, 0, -0.1), (6, 40, 0.2), floor, bevel=0)
        box((0, 8.5, 3), (6, 0.2, 7), wall, bevel=0)
        for x in (-2.75, 2.75):
            box((x, -2, 3), (0.2, 24, 7), wall, bevel=0)
            for y in (-3.5, -0.5, 2.5, 5.5):
                box((x * 0.95, y, 1.65), (0.1, 1.5, 3.3), wood)
        door = g.empty("door", (-0.9, 3.0, 0))
        box((0.9, 0, 1.75), (1.8, 0.16, 3.5), wood, door)
        box((1.55, -0.12, 1.7), (0.16, 0.1, 0.16), gold, door)
        box((0, 3.25, 1.75), (2.0, 0.1, 3.6), black, bevel=0)
        moving.append(door)
        count = {2: 1, 3: 2, 4: 8, 5: 8}.get(index, 0)
        spots = [(-1.7, 2.4), (1.7, 2.0), (-1.9, 0.4), (1.9, 0.2),
                 (-1.2, 4.6), (1.2, 4.4), (0, 5.8), (-2.0, 6.4)]
        if index in (2, 3):
            spots = [(-0.4, 3.0), (0.45, 3.0)]
        for x, y in spots[:count]:
            figure = g.monster((x, y, 0), (black, red))
            figure.scale = (0.75, 0.75, 0.75)
            figures.append(figure)
        moving += figures

    key = g.light("AREA", (-2.2, -4, 5), 300, (0.6, 0.72, 1.0), (0, 0, 1.5), 3.0)
    g.light("AREA", (2.0, 1.5, 4.5), 200, (0.3, 0.45, 1.0), (0, 1, 1), 1.5)
    alarm = g.light("POINT", (0.8, -1.5, 3.2), 0, (1.0, 0.04, 0.02))
    if story == "corridoio":
        g.light("POINT", (0, 5.5, 4.5), 260, (1.0, 0.75, 0.4))

    camera_data = bpy.data.cameras.new("camera")
    camera = bpy.data.objects.new("camera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    moving.append(camera)
    home = root.location.x

    for frame in range(1, frame_count + 1):
        p = (frame - 1) / max(1, frame_count - 1)
        s = p * 10
        hero["body"].location.z = 0.9 + 0.015 * math.sin(s * 2.4)
        neck.rotation_euler = (0, 0, 0)
        shake, lens = 0.0, 42
        g.fear(hero, [0.0, 0.4, 0.6, 0.85, 1.0, 1.0][index])
        eye, look = mix((1.2, -8.2, 3.2), (0, -6.4, 2.8), p), Vector((0, 0.5, 2.0))

        if index == 0:
            neck.rotation_euler[2] = 0.65 * math.sin(p * math.pi * 2)
        elif index == 1:
            turn = ease((p - 0.25) * 4)
            neck.rotation_euler[2] = 0.6 * turn * (-1 if story == "bosco" else 1)
            g.fear(hero, 0.5 * turn)
            if story == "scuola":
                props[0].location = mix((1.9, -1.6, 0), (0.55, -1.4, 0), (p - 0.1) * 1.5)
                props[0].rotation_euler[2] = 0.08 * math.sin(s * 14) * (p < 0.75)
                eye, look = mix((-1.0, -7.4, 3.6), (0.2, -5.8, 2.9), p), Vector((0.5, 0, 1.6))
            elif story == "corridoio":
                door.rotation_euler[2] = -1.7 * ease((p - 0.2) * 1.6)
                root.location = mix((1.0, 0.6, 0), (0.8, 1.2, 0), p)
        elif index == 2:
            if story == "scuola":
                letters.data.body = "LUCA"[: int(max(0, p - 0.1) * 6)]
                root.location = (-1.6, 0.6, 0)
                neck.rotation_euler[2] = 0.4
                eye, look = mix((0, -6.5, 3.4), (0.2, -3.6, 3.4), p), Vector((0, 3.3, 3.1))
                lens = 45
            elif story == "bosco":
                neck.rotation_euler[2] = 0.75 * ease((p - 0.2) * 3)
                eye, look = mix((0.1, -7.4, 2.7), (0.1, -6.4, 2.6), p), Vector((0.1, 0, 2.2))
            else:
                door.rotation_euler[2] = -1.7
                root.location = (0.95, 0.4, 0)
                neck.rotation_euler[2] = -0.5 * ease(p * 2)
                eye, look = mix((0.2, -7.2, 3.0), (0, -5.6, 2.8), p), Vector((0.1, 1.5, 2.0))
        elif index == 3:
            rise = ease((p - 0.2) * 1.6)
            alarm.data.energy = 140 * rise
            if story == "scuola":
                root.location = (-0.3, -0.4 - 0.4 * rise, 0)
                ghost.location = (0.9, 1.7, -3.4 + 3.4 * rise)
            elif story == "bosco":
                props[0].location = mix((-2.2, 8, 3.2), (-1.2, 1.5, 3.0), p)
                neck.rotation_euler[2] = 0.5 * rise
            else:
                door.rotation_euler[2] = -1.7
                root.location = (0.9, -0.4, 0)
                eye, look = mix((0, -7.5, 3.4), (0, -5.8, 2.9), p), Vector((0, 2, 1.8))
        elif index == 4:
            shake = 0.02 * p
            alarm.data.energy = 60 + 130 * abs(math.sin(s * 3)) * p
            if story == "scuola":
                ghost.location = (0.9, 2.2 - 1.3 * ease(p), 0)
                eye, look = mix((0.2, -6.2, 2.8), (0, -4.2, 2.6), p), Vector((0.2, 0, 2.5))
            elif story == "bosco":
                turn = ease((p - 0.2) * 2)
                friend["neck"].rotation_euler = (0, 0.25 * turn, -0.9 * turn)
                friend["mouth"].scale = (1 + 1.6 * turn, 1, 1)
                for pupil in friend["pupils"]:
                    pupil.data.materials[0] = red if p > 0.5 else dark
                    pupil.scale = (2.0, 1, 1.6) if p > 0.5 else (1, 1, 1)
                eye, look = mix((0.3, -7.0, 2.7), (0.8, -4.8, 2.5), p), Vector((0.8, 0, 2.3))
            else:
                door.rotation_euler[2] = -1.7 * (1 - ease(p * 3))
                for n, figure in enumerate(figures):
                    figure.location.y = [2.4, 2.0, 0.4, 0.2, 4.6, 4.4, 5.8, 6.4][n] - 1.2 * ease(p)
        else:
            neck.rotation_euler[2] = 0.5 * math.sin(p * 7)
            alarm.data.energy = 230 if int(s * 5) % 2 and p > 0.4 else 40
            key.data.energy = 40 if int(s * 7) % 3 == 0 and p > 0.4 else 300
            ghost.location = (0.7, 2.6 - 1.4 * ease(p), 0)
            if story == "bosco":
                friend["neck"].rotation_euler = (0, 0.25, -0.9)
                ghost.location = (-1.6, 3.5 - 2 * ease(p), 0)
            if p > 0.82:
                lunge = ease((p - 0.82) / 0.1)
                root.location = (20, 0, 0)
                if friend:
                    friend["root"].location = (20, 0, 0)
                ghost.location = (-0.1, 1.0 - 3.4 * lunge, -0.3)
                eye, look = Vector((0, -5.4, 2.7)), Vector((-0.1, ghost.location.y, 2.4))
                alarm.location, alarm.data.energy, shake = (0.9, -4.6, 3.2), 140, 0.08

        if story == "bosco" and index != 4 and p <= 0.82:
            lens, look = 34, Vector((0.1, look.y, look.z))
        camera.location = eye + Vector((shake * math.sin(s * 17), 0, shake * math.cos(s * 26)))
        camera.rotation_euler = (look - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera_data.lens = lens
        camera_data.keyframe_insert("lens", frame=frame)
        for obj in moving:
            for path in ("location", "rotation_euler", "scale"):
                obj.keyframe_insert(path, frame=frame)
        for lamp in (key, alarm):
            lamp.data.keyframe_insert("energy", frame=frame)
            lamp.keyframe_insert("location", frame=frame)
        root.location.x = home if index != 1 else root.location.x

    if letters:
        # Text bodies cannot be keyframed, so update the board before every frame.
        def write(current_scene, *args):
            done = (current_scene.frame_current - 1) / max(1, frame_count - 1)
            letters.data.body = "LUCA"[: int(max(0, done - 0.1) * 6)]
        bpy.app.handlers.frame_change_pre.clear()
        bpy.app.handlers.frame_change_pre.append(write)

    g.finish(scene, destination, frame_count)
