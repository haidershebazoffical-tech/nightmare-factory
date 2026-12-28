"""Render six procedural 3D horror keyframes with Blender in background mode."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

WIDTH, HEIGHT = 540, 960


def material(name, color, metallic=0.0, roughness=0.8, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if emission:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = emission
    return mat


def cube(name, location, scale, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj


def sphere(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def cylinder_between(name, a, b, radius, mat):
    direction = Vector(b) - Vector(a)
    midpoint = (Vector(a) + Vector(b)) / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=direction.length, location=midpoint)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(mat)
    return obj


def add_text(body, location, size, mat):
    bpy.ops.object.text_add(location=location, rotation=(1.15, 0, 0))
    obj = bpy.context.object
    obj.data.body = body
    obj.data.size = size
    obj.data.extrude = 0.001
    obj.data.materials.append(mat)
    return obj


def point_camera(camera, target):
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()


def build_scene(index, destination, frame_count=24):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.curves, bpy.data.meshes):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

    wall = material("Midnight blue plaster", (0.025, 0.035, 0.065))
    floor = material("Dark timber", (0.045, 0.032, 0.03))
    wood = material("Old mahogany", (0.12, 0.065, 0.05))
    fabric = material("Worn charcoal fabric", (0.055, 0.065, 0.085))
    skin = material("Muted skin", (0.34, 0.20, 0.15))
    hair = material("Almost black hair", (0.012, 0.012, 0.018))
    black = material("Entity darkness", (0.001, 0.002, 0.005))
    glow = material("Cold moonlight", (0.55, 0.68, 0.9), emission=2.2)
    screen = material("Phone glow", (0.06, 0.22, 0.34), emission=1.4)
    eye = material("Pale eyes", (0.8, 0.82, 0.88), emission=0.4)

    cube("Bedroom floor", (0, 0, -0.12), (7, 8, 0.2), floor)
    cube("Back wall", (0, 2.8, 2.1), (7, 0.18, 4.2), wall)
    cube("Left wall", (-3.5, -0.4, 2.1), (0.18, 6.4, 4.2), wall)
    cube("Right wall", (3.5, -0.4, 2.1), (0.18, 6.4, 4.2), wall)

    # Window and moon.
    cube("Window recess", (-1.55, 2.68, 2.65), (1.7, 0.08, 1.8), black)
    cube("Window glass", (-1.55, 2.61, 2.65), (1.48, 0.04, 1.58), screen)
    cube("Window vertical frame", (-1.55, 2.54, 2.65), (0.055, 0.08, 1.65), wood)
    cube("Window horizontal frame", (-1.55, 2.54, 2.65), (1.55, 0.08, 0.055), wood)
    sphere("Moon", (-1.92, 2.48, 3.0), (0.28, 0.06, 0.28), glow)

    # Bed and nightstand.
    cube("Bed base", (-0.55, 1.05, 0.38), (2.5, 1.7, 0.55), wood, 0.08)
    cube("Mattress", (-0.55, 0.98, 0.72), (2.48, 1.65, 0.22), fabric, 0.08)
    cube("Pillow", (-0.55, 1.55, 0.88), (0.85, 0.48, 0.16), skin, 0.06)
    cube("Nightstand", (1.75, 1.0, 0.55), (0.85, 0.75, 1.05), wood, 0.05)

    # Daniel: simple but volumetric stylized human figure.
    head = sphere("Daniel head", (-0.45, -0.05, 1.92), (0.42, 0.38, 0.5), skin)
    hair_obj = sphere("Daniel hair", (-0.45, -0.01, 2.23), (0.43, 0.39, 0.26), hair)
    torso = sphere("Daniel torso", (-0.45, 0.0, 1.15), (0.55, 0.32, 0.72), fabric)
    left_arm = cylinder_between("Daniel left arm", (-0.86, 0.0, 1.55), (-1.05, -0.05, 0.85), 0.13, fabric)
    right_arm = cylinder_between("Daniel right arm", (-0.05, 0.0, 1.55), (0.12, -0.25, 1.05), 0.13, fabric)
    left_hand = sphere("Daniel left hand", (-1.05, -0.05, 0.82), (0.13, 0.12, 0.15), skin)
    right_hand = sphere("Daniel right hand", (0.12, -0.25, 1.04), (0.13, 0.12, 0.15), skin)
    left_eye = sphere("Daniel left eye", (-0.59, -0.395, 1.99), (0.045, 0.025, 0.06), eye)
    right_eye = sphere("Daniel right eye", (-0.31, -0.395, 1.99), (0.045, 0.025, 0.06), eye)
    mouth = sphere("Daniel mouth", (-0.45, -0.415, 1.77), (0.075, 0.025, 0.025), black)
    left_brow = sphere("Daniel left eyebrow", (-0.59, -0.405, 2.09), (0.09, 0.025, 0.025), hair)
    right_brow = sphere("Daniel right eyebrow", (-0.31, -0.405, 2.09), (0.09, 0.025, 0.025), hair)

    # Phone in foreground, with a scene-dependent screen message.
    phone = cube("Phone body", (1.25, -1.05, 0.12), (0.48, 0.78, 0.09), black, 0.06)
    phone_screen = cube("Phone display", (1.25, -1.05, 0.17), (0.39, 0.65, 0.018), screen)
    if index == 0:
        add_text("03:00", (1.08, -0.73, 0.19), 0.09, eye)
    elif index >= 3:
        add_text("BEHIND YOU", (0.98, -0.73, 0.19), 0.052, eye)
    else:
        add_text("INCOMING", (1.02, -0.73, 0.19), 0.065, eye)

    # The shadow grows and approaches across the final three scenes.
    shadow_parts = []
    if index >= 3:
        size = 0.9 + (index - 3) * 0.42
        x = 1.65 - (index - 3) * 0.22
        shadow_head = sphere("The shadow head", (x, 1.9, 2.0), (0.42 * size, 0.22, 0.52 * size), black)
        shadow_body = sphere("The shadow body", (x, 1.92, 0.95), (0.62 * size, 0.25, 1.0 * size), black)
        shadow_left = cylinder_between("Shadow left arm", (x - 0.35, 1.88, 1.5), (x - 0.75 * size, 1.65, 0.45), 0.16 * size, black)
        shadow_right = cylinder_between("Shadow right arm", (x + 0.35, 1.88, 1.5), (x + 0.75 * size, 1.65, 0.45), 0.16 * size, black)
        shadow_parts = [shadow_head, shadow_body, shadow_left, shadow_right]

    # 3D digital clock.
    add_text("03:00 AM", (0.95, 2.66, 3.55), 0.2, glow)

    bpy.ops.object.light_add(type="AREA", location=(-1.8, -1.2, 3.6))
    key = bpy.context.object
    key.name = "Cold moonlight"
    key.data.energy = 420
    key.data.shape = "DISK"
    key.data.size = 4.0
    point_camera(key, (-0.4, 1.0, 1.0))

    bpy.ops.object.light_add(type="POINT", location=(1.4, -0.8, 1.8))
    fill = bpy.context.object
    fill.name = "Phone spill"
    fill.data.energy = 35
    fill.data.color = (0.18, 0.35, 0.65)
    fill.data.shadow_soft_size = 1.2

    bpy.ops.object.camera_add(location=(0.0, -7.5, 2.7))
    camera = bpy.context.object
    camera.name = "Animated horror camera"
    camera.data.lens = 42
    point_camera(camera, (0.0, 1.0, 1.65))
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 8
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 80
    scene.render.fps = 8
    scene.frame_start = 1
    scene.frame_end = frame_count
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.world.color = (0.004, 0.006, 0.015)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    scene.camera.data.lens = 42
    scene.render.filepath = str(destination.parent / f"{destination.stem}_frame_")
    scene.camera.data.dof.use_dof = True
    scene.camera.data.dof.focus_object = bpy.data.objects.get("Daniel head")
    scene.camera.data.dof.aperture_fstop = 3.2

    # Multi-beat character acting, phone vibration, creature movement and camera language.
    key_frames = sorted(set([1, max(2, frame_count // 4), max(3, frame_count // 2),
                             max(4, (frame_count * 3) // 4), frame_count]))
    for beat, frame in enumerate(key_frames):
        scene.frame_set(frame)
        progress = (frame - 1) / max(1, frame_count - 1)
        camera.location = (0.10 * math.sin(progress * 6.28), -7.5 + 0.62 * progress,
                           2.7 + 0.10 * progress + 0.035 * math.sin(progress * 12.56))
        point_camera(camera, (-0.10 + 0.10 * progress, 1.0, 1.65 + 0.08 * progress))
        camera.keyframe_insert(data_path="location")
        camera.keyframe_insert(data_path="rotation_euler")

        head.rotation_euler[2] = [0.0, 0.12, -0.08, -0.30, -0.48][beat]
        head.rotation_euler[0] = [0.0, 0.02, -0.04, 0.08, 0.14][beat]
        head.location.z = [1.92, 1.94, 1.90, 1.84, 1.88][beat]
        head.keyframe_insert(data_path="rotation_euler")
        head.keyframe_insert(data_path="location")
        hair_obj.rotation_euler = head.rotation_euler
        hair_obj.location.z = head.location.z + 0.31
        hair_obj.keyframe_insert(data_path="rotation_euler")
        hair_obj.keyframe_insert(data_path="location")

        torso.location.z = [1.15, 1.18, 1.12, 1.05, 1.10][beat]
        torso.rotation_euler[1] = [0.0, 0.03, -0.04, 0.10, 0.16][beat]
        torso.keyframe_insert(data_path="location")
        torso.keyframe_insert(data_path="rotation_euler")
        left_arm.rotation_euler[1] = [0.0, -0.08, 0.12, 0.30, 0.18][beat]
        right_arm.rotation_euler[1] = [0.0, 0.10, -0.15, -0.38, -0.20][beat]
        left_arm.keyframe_insert(data_path="rotation_euler")
        right_arm.keyframe_insert(data_path="rotation_euler")
        left_hand.location.z = [0.82, 0.88, 0.80, 0.95, 1.02][beat]
        right_hand.location.z = [1.04, 1.10, 1.00, 1.18, 1.25][beat]
        left_hand.keyframe_insert(data_path="location")
        right_hand.keyframe_insert(data_path="location")

        eye_scale = (0.045, 0.025, 0.06) if beat in (0, 4) else (0.045, 0.025, 0.035)
        left_eye.scale = eye_scale
        right_eye.scale = eye_scale
        left_eye.keyframe_insert(data_path="scale")
        right_eye.keyframe_insert(data_path="scale")
        mouth.scale = (0.075, 0.025, [0.025, 0.035, 0.045, 0.095, 0.12][beat])
        mouth.keyframe_insert(data_path="scale")
        left_brow.rotation_euler[1] = [0.0, 0.04, 0.08, 0.16, 0.22][beat]
        right_brow.rotation_euler[1] = [0.0, -0.04, -0.08, -0.16, -0.22][beat]
        left_brow.keyframe_insert(data_path="rotation_euler")
        right_brow.keyframe_insert(data_path="rotation_euler")

        phone.rotation_euler[2] = [0.0, 0.035, -0.035, 0.025, 0.0][beat]
        phone.keyframe_insert(data_path="rotation_euler")
        phone_screen.location.z = [0.17, 0.18, 0.16, 0.19, 0.17][beat]
        phone_screen.keyframe_insert(data_path="location")

        if shadow_parts:
            for part in shadow_parts:
                part.location.y = 1.9 - progress * (0.95 + 0.16 * (index - 3))
                part.rotation_euler[2] = progress * 0.28
                part.keyframe_insert(data_path="location")
                part.keyframe_insert(data_path="rotation_euler")

        fill.data.energy = [35, 18, 48, 10, 72][beat]
        fill.data.keyframe_insert(data_path="energy")
        key.data.energy = [420, 300, 460, 190, 520][beat]
        key.data.keyframe_insert(data_path="energy")

    for obj in bpy.data.objects:
        animation = obj.animation_data
        if animation and animation.action:
            for fcurve in animation.action.fcurves:
                for point in fcurve.keyframe_points:
                    point.interpolation = "BEZIER"

    # Blender uses smooth Bezier interpolation for inserted keyframes by default.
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
    for index in indices:
        build_scene(index, root / f"scene_{index + 1}.mp4", frame_count=frame_count)


if __name__ == "__main__":
    main()
