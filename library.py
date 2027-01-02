"""Reusable places, monsters, objects and actions. A story is just a SPEC entry."""
import math
import hashlib
import os
import random

import bpy
from mathutils import Vector

SPECS = {
    "ospedale": {"place": "ospedale", "monster": "infermiera", "object": "sedia", "shirt": (0.5, 0.25, 0.3)},
    "cantina": {"place": "cantina", "monster": "ragno", "object": "bambola", "shirt": (0.4, 0.2, 0.02)},
    "supermercato": {"place": "supermercato", "monster": "manichino", "object": "carrello", "shirt": (0.45, 0.35, 0.02)},
    "lago": {"place": "lago", "monster": "annegato", "object": "barca", "shirt": (0.02, 0.2, 0.3)},
}


# ---------- places: each returns the lamps that flicker ----------
def ospedale(g):
    m, box = g.material, g.box
    wall, floor = m("wall", (0.16, 0.28, 0.24)), m("floor", (0.18, 0.2, 0.2))
    metal, sheet = m("metal", (0.25, 0.27, 0.3), roughness=0.3), m("sheet", (0.55, 0.6, 0.65))
    curtain, glow = m("curtain", (0.08, 0.2, 0.3)), m("glow", (0.7, 0.9, 1.0), emission=3)
    box((0, 0, -0.1), (12, 30, 0.2), floor, bevel=0)
    box((0, 7, 3), (12, 0.2, 7), wall, bevel=0)
    for x in (-4, 4):
        box((x, 0, 3), (0.2, 16, 7), wall, bevel=0)
    for x in (-2.8, 2.8):
        for y in (0.8, 3.6):
            box((x, y, 0.7), (1.5, 2.1, 0.25), sheet)
            box((x, y + 0.75, 0.95), (1.0, 0.45, 0.2), sheet, bevel=0.1)
            box((x, y, 0.35), (1.4, 2.0, 0.1), metal)
            box((x, y + 1.08, 0.9), (1.6, 0.1, 1.8), metal)
        box((x * 1.25, 2.2, 2.0), (0.1, 1.2, 3.6), curtain, bevel=0.1)
    for x in (-1.5, 1.5):
        box((x, 6.8, 1.8), (1.4, 0.1, 3.6), metal)
    box((0, 4, 4.9), (2.2, 0.35, 0.1), glow)
    return [g.light("POINT", (0, 3, 4.3), 220, (0.7, 0.9, 1.0))]


def cantina(g):
    m, box = g.material, g.box
    brick, mortar = m("brick", (0.2, 0.06, 0.035)), m("mortar", (0.09, 0.07, 0.06))
    wood, floor = m("wood", (0.16, 0.08, 0.03)), m("floor", (0.07, 0.06, 0.055))
    metal, bulb = m("metal", (0.1, 0.11, 0.12), roughness=0.4), m("bulb", (1.0, 0.7, 0.25), emission=8)
    box((0, 0, -0.1), (12, 30, 0.2), floor, bevel=0)
    box((0, 5.5, 3), (12, 0.2, 7), mortar, bevel=0)
    for row in range(12):
        for column in range(10):
            box((-4.6 + column * 1.0 + 0.5 * (row % 2), 5.36, 0.25 + row * 0.42), (0.92, 0.08, 0.34), brick, bevel=0)
    for x in (-3.8, 3.8):
        box((x, 0, 3), (0.2, 14, 7), mortar, bevel=0)
    for step in range(9):
        box((-2.6, 1.5 + step * 0.42, 0.2 + step * 0.4), (1.9, 0.5, 0.16), wood)
    for z in (0.8, 1.8, 2.8):
        box((2.9, 2.5, z), (1.4, 2.6, 0.1), wood)
        for i in range(4):
            box((2.8, 1.5 + i * 0.65, z + 0.3), (0.55, 0.45, 0.48), metal if i % 2 else brick, bevel=0.08)
    box((1.4, 4.7, 1.2), (1.2, 0.9, 2.4), metal, bevel=0.35)
    box((0, 1, 5.2), (0.04, 0.04, 2.0), metal, bevel=0)
    box((0, 1, 4.1), (0.24, 0.24, 0.32), bulb, bevel=0.1)
    return [g.light("POINT", (0, 0.6, 4.0), 260, (1.0, 0.65, 0.3))]


def supermercato(g):
    m, box = g.material, g.box
    tile, other = m("tile", (0.35, 0.36, 0.36)), m("tile2", (0.16, 0.17, 0.18))
    wall, shelf = m("wall", (0.2, 0.22, 0.25)), m("shelf", (0.5, 0.5, 0.52), roughness=0.4)
    glow, sign = m("glow", (0.85, 0.95, 1.0), emission=3), m("sign", (0.6, 0.02, 0.02), emission=1)
    goods = [m(f"good{i}", color) for i, color in enumerate(
        [(0.6, 0.05, 0.03), (0.05, 0.25, 0.6), (0.7, 0.5, 0.02), (0.05, 0.4, 0.1), (0.4, 0.1, 0.45)])]
    box((0, 0, -0.1), (14, 34, 0.2), tile, bevel=0)
    for i in range(-3, 4):
        for j in range(-6, 8):
            if (i + j) % 2:
                box((i, j, 0.005), (1, 1, 0.01), other, bevel=0)
    box((0, 9, 3), (14, 0.2, 7), wall, bevel=0)
    box((0, 8.8, 4.3), (3.4, 0.1, 0.9), sign, bevel=0)
    rng = random.Random(5)
    for side in (-1, 1):
        for z in (0.5, 1.6, 2.7):
            box((side * 2.9, 1.5, z), (1.0, 10, 0.08), shelf, bevel=0)
            for i in range(15):
                height = rng.uniform(0.35, 0.75)
                box((side * 2.55, -3 + i * 0.65, z + height / 2), (0.35, 0.45, height), rng.choice(goods), bevel=0.02)
        box((side * 3.45, 1.5, 1.8), (0.1, 10, 3.6), wall, bevel=0)
    for y in (0, 4):
        box((0, y, 5.0), (0.35, 2.2, 0.1), glow, bevel=0)
    return [g.light("POINT", (0, 0.5, 4.4), 200, (0.8, 0.92, 1.0)),
            g.light("POINT", (0, 5.5, 4.0), 160, (0.8, 0.92, 1.0))]


def lago(g):
    m, box = g.material, g.box
    water, wood = m("water", (0.008, 0.035, 0.07), roughness=0.15), m("wood", (0.17, 0.09, 0.04))
    house, roof = m("house", (0.035, 0.03, 0.04)), m("roof", (0.07, 0.015, 0.012))
    window, reed = m("window", (1.0, 0.65, 0.15), emission=3), m("reed", (0.03, 0.09, 0.03))
    box((0, 0, -0.45), (50, 50, 0.2), water, bevel=0)
    box((0, 16, 7), (50, 0.2, 18), m("sky", (0.015, 0.03, 0.09), emission=0.6), bevel=0)
    box((2.6, 15.8, 8), (1.6, 0.1, 1.6), m("moon", (0.75, 0.85, 1.0), emission=2.5), bevel=0.5)
    for i in range(26):
        box((0, -8 + i * 0.52, -0.1), (3.6, 0.46, 0.18), wood)
    for x in (-1.9, 1.9):
        for y in (-3, 0, 3, 5):
            box((x, y, 0.1), (0.22, 0.22, 1.3), wood)
    box((-1.6, 8, 1.4), (3.8, 2.0, 3.0), house)
    box((-1.6, 8, 3.15), (4.3, 2.4, 0.55), roof)
    box((-1.6, 8, 3.65), (2.8, 2.0, 0.5), roof)
    box((-1.0, 6.95, 1.6), (0.9, 0.08, 0.9), window, bevel=0)
    rng = random.Random(3)
    for _ in range(70):
        x = rng.choice((-1, 1)) * rng.uniform(2.6, 7)
        height = rng.uniform(0.5, 1.8)
        box((x, rng.uniform(-2, 9), height / 2 - 0.4), (0.07, 0.07, height), reed, bevel=0)
    return [g.light("POINT", (-1.0, 6.2, 1.8), 90, (1.0, 0.6, 0.2))]


# ---------- objects: each returns (root, animate(amount, seconds)) ----------
def sedia(g):
    box, metal = g.box, g.material("chair", (0.05, 0.05, 0.06), roughness=0.3)
    seat = g.material("seat", (0.25, 0.03, 0.03))
    root = g.empty("sedia", (0, 0, 0))
    box((0, 0, 0.75), (0.8, 0.7, 0.12), seat, root)
    box((0, 0.35, 1.25), (0.8, 0.12, 0.95), seat, root)
    wheels = []
    for x in (-0.5, 0.5):
        wheel = g.empty("wheel", (x, 0.1, 0.48), root)
        for angle in (0, math.pi / 4):
            box((0, 0, 0), (0.09, 0.8, 0.8), metal, wheel, bevel=0.2).rotation_euler[0] = angle
        wheels.append(wheel)

    def animate(amount, seconds):
        for wheel in wheels:
            wheel.rotation_euler[0] = amount * 7
    return root, animate, wheels


def bambola(g):
    box, m = g.box, g.material
    skin, dress = m("porcelain", (0.75, 0.55, 0.45)), m("dress", (0.4, 0.02, 0.05))
    black = m("dolleye", (0.005, 0.005, 0.005))
    root = g.empty("bambola", (0, 0, 0))
    box((0, 0, 0.35), (0.55, 0.4, 0.6), dress, root, bevel=0.12)
    for x in (-0.36, 0.36):
        box((x, 0, 0.4), (0.14, 0.18, 0.45), skin, root)
    head = g.empty("dollhead", (0, 0, 0.98), root)
    box((0, 0, 0), (0.65, 0.55, 0.6), skin, head, bevel=0.2)
    box((0, 0.08, 0.28), (0.74, 0.6, 0.2), dress, head, bevel=0.1)
    for x in (-0.15, 0.15):
        box((x, -0.285, 0.02), (0.15, 0.03, 0.17), black, head, bevel=0.06)

    def animate(amount, seconds):
        head.rotation_euler = (0, 0.35 * amount, -0.9 * (1 - amount))
    return root, animate, [head]


def carrello(g):
    box, m = g.box, g.material
    steel, red = m("steel", (0.45, 0.47, 0.5), roughness=0.25), m("handle", (0.5, 0.02, 0.02))
    root = g.empty("carrello", (0, 0, 0))
    for z in (0.65, 1.35):
        for x in (-0.5, 0.5):
            box((x, 0, z), (0.07, 1.1, 0.07), steel, root, bevel=0)
        for y in (-0.55, 0.55):
            box((0, y, z), (1.07, 0.07, 0.07), steel, root, bevel=0)
    for i in range(6):
        for x in (-0.5, 0.5):
            box((x, -0.5 + i * 0.2, 1.0), (0.035, 0.035, 0.72), steel, root, bevel=0)
        box((-0.5 + i * 0.2, -0.55, 1.0), (0.035, 0.035, 0.72), steel, root, bevel=0)
    box((0, 0.68, 1.5), (1.15, 0.1, 0.1), red, root)
    for x in (-0.42, 0.42):
        for y in (-0.45, 0.45):
            box((x, y, 0.15), (0.14, 0.26, 0.26), red, root, bevel=0.08)
            box((x, y, 0.42), (0.06, 0.06, 0.45), steel, root, bevel=0)

    def animate(amount, seconds):
        root.rotation_euler[2] = 0.1 * math.sin(seconds * 13) * (0 < amount < 0.95)
    return root, animate, []


def barca(g):
    box, wood = g.box, g.material("boat", (0.3, 0.12, 0.03))
    root = g.empty("barca", (0, 0, 0))
    box((0, 0, -0.2), (1.3, 2.4, 0.18), wood, root)
    for x in (-0.68, 0.68):
        box((x, 0, 0.08), (0.16, 2.4, 0.55), wood, root, bevel=0.06)
    for y in (-1.25, 1.25):
        box((0, y, 0.08), (1.45, 0.18, 0.55), wood, root, bevel=0.06)

    def animate(amount, seconds):
        root.rotation_euler[1] = 0.08 * math.sin(seconds * 2.3)
    return root, animate, []


# ---------- monsters: each returns (root, animate(seconds), face height, moving parts) ----------
def _eyes(g, head, color, spread=0.17, y=-0.36, z=0.06, size=(0.16, 0.03, 0.08)):
    for x in (-spread, spread):
        g.box((x, y, z), size, color, head, bevel=0.02)


def infermiera(g):
    box, m = g.box, g.material
    gown, skin = m("gown", (0.65, 0.68, 0.66)), m("grey", (0.2, 0.28, 0.25))
    red, black = m("blood", (0.6, 0.005, 0.005), emission=1.5), m("void", (0.003, 0.003, 0.003))
    root = g.empty("infermiera", (0, 30, 0))
    box((0, 0, 1.0), (1.05, 0.6, 1.2), gown, root, bevel=0.2)
    box((0, 0, 1.9), (0.8, 0.45, 0.9), gown, root)
    arms = []
    for x in (-0.55, 0.55):
        arm = g.empty("narm", (x, 0, 2.2), root)
        box((0, -0.5, 0), (0.2, 1.1, 0.2), skin, arm)
        arms.append(arm)
    head = g.empty("nhead", (0, 0, 2.75), root)
    box((0, 0, 0), (0.72, 0.62, 0.72), skin, head, bevel=0.16)
    box((0, 0.1, 0.44), (0.86, 0.5, 0.26), gown, head)
    box((0, -0.17, 0.44), (0.24, 0.03, 0.07), red, head, bevel=0)
    box((0, -0.17, 0.44), (0.07, 0.03, 0.22), red, head, bevel=0)
    _eyes(g, head, black, y=-0.32, size=(0.2, 0.03, 0.22))
    box((0, -0.32, -0.22), (0.4, 0.03, 0.08), red, head, bevel=0)

    def animate(seconds):
        head.rotation_euler[1] = 0.35 + 0.1 * math.sin(seconds * 1.7)
        for i, arm in enumerate(arms):
            arm.rotation_euler[0] = 0.15 * math.sin(seconds * 3 + i * 2)
    return root, animate, 2.75, [head] + arms


def ragno(g):
    box, m = g.box, g.material
    hide, red = m("spider", (0.012, 0.008, 0.01), roughness=0.4), m("seye", (1, 0.01, 0.01), emission=5)
    fang = m("fang", (0.75, 0.7, 0.6))
    root = g.empty("ragno", (0, 30, 0))
    box((0, 0.75, 1.15), (1.5, 1.4, 1.1), hide, root, bevel=0.45)
    head = g.empty("shead", (0, -0.25, 1.0), root)
    box((0, 0, 0), (1.0, 0.75, 0.75), hide, head, bevel=0.3)
    _eyes(g, head, red, spread=0.22, y=-0.39, z=0.12, size=(0.2, 0.03, 0.16))
    _eyes(g, head, red, spread=0.4, y=-0.37, z=0.24, size=(0.09, 0.03, 0.09))
    for x in (-0.17, 0.17):
        box((x, -0.38, -0.34), (0.1, 0.1, 0.32), fang, head)
    legs = []
    for side in (-1, 1):
        for i in range(4):
            leg = g.empty("leg", (side * 0.4, -0.2 + i * 0.3, 1.1), root)
            box((side * 0.55, 0, 0.32), (1.15, 0.13, 0.13), hide, leg).rotation_euler[1] = -side * 0.55
            box((side * 1.2, 0, -0.3), (0.13, 0.13, 1.6), hide, leg).rotation_euler[1] = -side * 0.3
            legs.append(leg)

    def animate(seconds):
        for i, leg in enumerate(legs):
            leg.rotation_euler = (0.22 * math.sin(seconds * 9 + i * 1.9), 0,
                                  0.18 * math.sin(seconds * 7 + i))
    return root, animate, 1.05, legs + [head]


def manichino(g):
    box, m = g.box, g.material
    plastic, black = m("plastic", (0.6, 0.45, 0.35), roughness=0.25), m("crack", (0.004, 0.003, 0.003))
    root = g.empty("manichino", (0, 30, 0))
    for x in (-0.22, 0.22):
        box((x, 0, 0.6), (0.3, 0.32, 1.2), plastic, root, bevel=0.12)
    box((0, 0, 1.75), (0.85, 0.42, 1.1), plastic, root, bevel=0.18)
    arms = []
    for x in (-0.6, 0.6):
        arm = g.empty("marm", (x, 0, 2.2), root)
        box((0, 0, -0.55), (0.22, 0.26, 1.2), plastic, arm, bevel=0.1)
        arms.append(arm)
    head = g.empty("mhead", (0, 0, 2.75), root)
    box((0, 0, 0), (0.6, 0.55, 0.72), plastic, head, bevel=0.24)
    _eyes(g, head, black, spread=0.13, y=-0.28, size=(0.13, 0.03, 0.06))
    for i in range(5):
        box((0.04 * (-1) ** i, -0.285, 0.33 - i * 0.14), (0.035, 0.02, 0.17), black, head, bevel=0)

    def animate(seconds):
        step = int(seconds * 3)  # jerky, stop-motion movement
        head.rotation_euler = (0, 0.3 * math.sin(step * 2.1), 0.5 * math.sin(step * 1.3))
        arms[0].rotation_euler = (-0.9 * abs(math.sin(step)), 0.3, 0)
        arms[1].rotation_euler = (-1.4 * abs(math.cos(step * 1.7)), -0.2, 0)
    return root, animate, 2.75, arms + [head]


def annegato(g):
    box, m = g.box, g.material
    skin, hair = m("drowned", (0.28, 0.42, 0.4)), m("wethair", (0.004, 0.006, 0.006), roughness=0.2)
    eye = m("deadeye", (0.75, 0.95, 0.9), emission=3)
    root = g.empty("annegato", (0, 30, 0))
    box((0, 0, 1.25), (0.9, 0.45, 2.1), m("rag", (0.14, 0.19, 0.18)), root, bevel=0.15)
    arms = []
    for x in (-0.6, 0.6):
        arm = g.empty("darm", (x, 0, 2.15), root)
        box((0, -0.6, 0), (0.18, 1.3, 0.18), skin, arm)
        arms.append(arm)
    head = g.empty("dhead", (0, 0, 2.7), root)
    box((0, 0, 0), (0.68, 0.6, 0.72), skin, head, bevel=0.18)
    box((0, 0.12, 0.3), (0.86, 0.66, 0.3), hair, head, bevel=0.1)
    for x in (-0.38, -0.27, 0.02, 0.3, 0.4):
        box((x, -0.31, -0.22 - abs(x) * 0.3), (0.085, 0.05, 1.1), hair, head, bevel=0)
    _eyes(g, head, eye, spread=0.15, y=-0.31, size=(0.12, 0.03, 0.1))

    def animate(seconds):
        head.rotation_euler[1] = 0.18 * math.sin(seconds * 2.5)
        for i, arm in enumerate(arms):
            arm.rotation_euler[0] = 0.2 * math.sin(seconds * 2 + i * 3)
    return root, animate, 2.7, [head] + arms


def build(g, story, index, destination, frame_count):
    """Shots: 0 arrive, 1 object moves, 2 inspect, 3 monster appears, 4 escape, 5 jump scare."""
    spec = SPECS[story]
    # Stable across parallel scene jobs and languages.
    day = os.environ.get("AUTO_STORY_DATE", "")
    seed = int.from_bytes(hashlib.sha256((day + ":" + story).encode()).digest()[:8], "big")
    variation = random.Random(seed)
    camera_offset = variation.uniform(-0.65, 0.65) if day else 0.0
    camera_speed = variation.uniform(0.75, 1.25) if day else 1.0
    motion_phase = variation.uniform(0, math.tau) if day else 0.0
    shirt = tuple(max(0.01, min(0.8, c * variation.uniform(0.75, 1.3)))
                  for c in spec["shirt"]) if day else spec["shirt"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    m, ease, mix = g.material, g.ease, g.mix
    dark = m("hair", (0.025, 0.012, 0.006))
    hero = g.character("hero", (0, 0, 0), (
        m("skin", (0.80, 0.48, 0.20)), m("shirt", shirt),
        m("pants", (0.03, 0.04, 0.07)), dark, m("white", (0.9, 0.9, 0.9), emission=0.5)))
    root, neck, body = hero["root"], hero["neck"], hero["body"]
    legs = [child for child in root.children if child.type == "MESH"]
    lamps = globals()[spec["place"]](g)
    item, animate_item, item_parts = globals()[spec["object"]](g)
    ghost, animate_ghost, face, ghost_parts = globals()[spec["monster"]](g)
    base = [lamp.data.energy for lamp in lamps]

    g.light("AREA", (-2.2, -4, 5), 240, (0.6, 0.72, 1.0), (0, 0, 1.5), 3.0)
    g.light("AREA", (2.0, -1.0, 4.5), 90, (0.35, 0.5, 1.0), (0, 1, 1), 1.5)
    alarm = g.light("POINT", (1.2, -1.6, 3.4), 0, (1.0, 0.04, 0.02))
    camera_data = bpy.data.cameras.new("camera")
    camera = bpy.data.objects.new("camera", camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera

    moving = [camera, root, neck, body, hero["mouth"], item, ghost] + legs + hero["arms"]
    moving += hero["eyes"] + hero["pupils"] + hero["brows"] + item_parts + ghost_parts
    water = spec["place"] == "lago"
    item_y = 0.2 if water else -0.7
    item_x = 2.0 if water else 1.35
    stop_x = 0.5 if water else 0.0
    big = 1.35 if spec["monster"] == "ragno" else 1.0
    side = 0.55 if spec["monster"] == "ragno" else 0.0
    face *= big
    ghost.scale = (big, big, big)

    for frame in range(1, frame_count + 1):
        p = (frame - 1) / max(1, frame_count - 1)
        s = p * 10
        root.location, root.rotation_euler = Vector((0, 0, 0)), (0, 0, 0)
        neck.rotation_euler = (0, 0, 0)
        body.location.z = 0.9 + 0.015 * math.sin(s * 2.4)
        left, right = hero["arms"]
        left.rotation_euler, right.rotation_euler = (0, 0.06, 0), (0, -0.06, 0)
        g.fear(hero, [0.0, 0.4, 0.55, 0.85, 1.0, 1.0][index])
        item.location = Vector((item_x, item_y, 0))
        ghost.location = Vector((0, 30, 0))
        walk, amount, shake, lens = 0.0, 0.0, 0.0, 40
        for lamp, energy in zip(lamps, base):
            flicker = 0.25 if int(s * 9) % 11 in (0, 3) and index >= 1 else 1.0
            lamp.data.energy = energy * flicker

        if index == 0:  # walks in, looking around
            arrive = ease(p / 0.65)
            root.location = mix((0, 3.2, 0), (0, 0, 0), p / 0.65)
            walk = 1.0 - arrive
            neck.rotation_euler[2] = 0.7 * math.sin(p * math.pi * 3) * arrive
            eye, look = mix((1.4, -8.6, 3.6), (0.2, -7.0, 2.9), p), Vector((0.2, 0.5, 1.9))
        elif index == 1:  # the object moves on its own
            amount = ease((p - 0.15) * 1.6)
            item.location = mix((item_x + 0.5, 3.0, 0), (item_x - 0.2, item_y - 0.3, 0), (p - 0.15) * 1.6)
            turn = ease((p - 0.3) * 3)
            neck.rotation_euler[2] = 0.65 * turn
            root.location.x = -0.5
            eye, look = mix((-0.8, -8.0, 3.8), (0.5, -6.6, 2.9), p), Vector((0.9 if water else 0.55, 0.5, 1.4))
        elif index == 2:  # he goes closer and inspects it
            amount = ease((p - 0.35) * 2)
            root.location = mix((-1.0, 0.4, 0), (stop_x, item_y + 0.5, 0), p * 1.6)
            walk = 1.0 - ease(p * 1.6)
            neck.rotation_euler = (0.25, 0, 0.55)
            target = Vector(((stop_x + item_x) / 2, item_y, 1.3 if not water else 0.9))
            eye = mix((0.2, -8.0, 3.8), (target.x - 0.3, item_y - 6.2, 3.3), p)
            look = mix((0.4, 0, 1.6), target, p)
        elif index == 3:  # the monster appears
            rise = ease((p - 0.2) * 1.5)
            root.location.x = -0.8
            neck.rotation_euler[2] = -0.5 * ease((p - 0.55) * 4)
            ghost.location = Vector((0.75 + side, 2.4, -3.6 * (1 - rise)))
            alarm.data.energy = 120 * rise
            eye, look = mix((0.6, -8.2, 3.2), (0.1, -6.4, 2.6), p), Vector((0.1, 1.0, 1.9))
        elif index == 4:  # escape: running towards the camera, monster behind
            walk = 1.0
            root.location = Vector((-0.45 + 0.15 * math.sin(s * 3), 0.6 - 1.4 * p, abs(math.sin(s * 9)) * 0.14))
            left.rotation_euler[0] = 0.9 * math.sin(s * 9)
            right.rotation_euler[0] = -0.9 * math.sin(s * 9)
            neck.rotation_euler[2] = -1.1 if 0.35 < p < 0.55 else 0.0
            ghost.location = Vector((0.65 + side, 4.2 - 2.9 * ease(p), 0))
            alarm.data.energy = 60 + 140 * abs(math.sin(s * 4))
            shake = 0.05
            eye, look = Vector((0.1, -7.2 - 0.6 * p, 2.9)), Vector((0, 0, 2.0))
        else:  # looks back, then the jump scare
            neck.rotation_euler[2] = 0.6 * math.sin(p * 8)
            ghost.location = Vector((0.7 + side, 2.6 - 1.2 * ease(p), 0))
            alarm.data.energy = 230 if int(s * 5) % 2 and p > 0.45 else 30
            eye, look = mix((0, -7.0, 2.9), (0, -5.6, 2.7), p), Vector((0.1, 0.5, 2.1))
            if p > 0.8:
                lunge = ease((p - 0.8) / 0.1)
                root.location = Vector((20, 0, 0))
                item.location = Vector((20, 0, 0))
                ghost.location = Vector((0, 1.0 - 3.4 * lunge, 0))
                eye = Vector((0, -5.6, face))
                look = Vector((0, ghost.location.y, face))
                alarm.location, alarm.data.energy, shake = (0.9, -4.8, face + 0.8), 130, 0.08

        for n, leg in enumerate(legs):
            swing = walk * math.sin(s * 9 * camera_speed + motion_phase + n * math.pi)
            leg.rotation_euler[0] = 0.6 * swing
            leg.location = (-0.23 if n == 0 else 0.23, 0.25 * swing, 0.45 + 0.12 * max(0, swing))
        animate_item(amount, s)
        animate_ghost(s)
        camera.location = eye + Vector((camera_offset * math.sin(math.pi * p) +
                                        shake * math.sin(s * 17), 0,
                                        shake * math.cos(s * 26)))
        camera.rotation_euler = (look - camera.location).to_track_quat("-Z", "Y").to_euler()
        camera_data.lens = lens
        camera_data.keyframe_insert("lens", frame=frame)
        for obj in moving:
            for path in ("location", "rotation_euler", "scale"):
                obj.keyframe_insert(path, frame=frame)
        for lamp in lamps + [alarm]:
            lamp.data.keyframe_insert("energy", frame=frame)
        alarm.keyframe_insert("location", frame=frame)

    g.finish(scene, destination, frame_count)
