"""Standalone 8-second Blender test shot for the 4-minute story pipeline.

Reads a selected scene from output/stories/longform_story_<language>.json.
Builds a cellar doorway, animated door, approaching silhouette and camera move.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

WIDTH, HEIGHT, FPS = 540, 960, 12


def mat(name, color, roughness=0.8, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = roughness
    if emission:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = emission
    return m


def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("Worn edges", "BEVEL")
        b.width = bevel
        b.segments = 3
    return o


def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def cylinder_between(name, a, b, radius, material):
    d = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=d.length,
                                       location=(Vector(a) + Vector(b)) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.materials.append(material)
    return o


def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()


def key(obj, frame, location=None, rotation=None, scale=None):
    if location is not None:
        obj.location = location
        obj.keyframe_insert(data_path="location", frame=frame)
    if rotation is not None:
        obj.rotation_euler = rotation
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    if scale is not None:
        obj.scale = scale
        obj.keyframe_insert(data_path="scale", frame=frame)


def build(language, scene_number, frame_count, output):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.curves, bpy.data.meshes):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

    story_path = Path("output/stories") / f"longform_story_{language}.json"
    story = json.loads(story_path.read_text(encoding="utf-8"))
    if len(story.get("scenes", [])) != 24:
        raise ValueError(f"Expected 24 long-form scenes in {story_path}")
    selected = story["scenes"][scene_number - 1]
    print(f"Building scene {scene_number}/24: {selected['narration']}")

    stone = mat("Cold damp concrete", (0.035, 0.045, 0.060))
    floor_mat = mat("Wet cellar floor", (0.025, 0.032, 0.040), 0.32)
    wood = mat("Aged cellar oak", (0.105, 0.052, 0.030))
    wood_dark = mat("Deep wood grain", (0.035, 0.018, 0.012))
    iron = mat("Oxidized iron", (0.075, 0.085, 0.09), 0.28)
    darkness = mat("Unlit silhouette", (0.0015, 0.002, 0.004), 0.98)
    eye = mat("Faint reflected eyes", (0.18, 0.22, 0.25), 0.25, 0.25)
    warm = mat("Weak tungsten", (0.55, 0.28, 0.10), 0.35, 1.4)
    cold = mat("Blue spill", (0.12, 0.22, 0.42), 0.4, 0.7)

    # Narrow cellar set with visible depth and layered masonry.
    cube("Cellar floor", (0, 0, -0.15), (7.5, 10, 0.3), floor_mat)
    cube("Back wall", (0, 3.8, 2.3), (7.5, 0.35, 4.8), stone)
    cube("Left wall", (-3.75, -0.7, 2.3), (0.35, 9.0, 4.8), stone)
    cube("Right wall", (3.75, -0.7, 2.3), (0.35, 9.0, 4.8), stone)
    cube("Ceiling", (0, -0.7, 4.65), (7.5, 9.0, 0.25), stone)
    for row in range(5):
        for col in range(5):
            x = -2.9 + col * 1.42 + (0.28 if row % 2 else 0)
            z = 0.45 + row * 0.78
            cube(f"Back masonry {row}-{col}", (x, 3.59, z), (1.28, 0.025, 0.68), stone, 0.035)

    # Door frame and hinged wooden door, opening slowly toward camera.
    cube("Door frame left", (-1.35, 2.95, 1.55), (0.20, 0.42, 3.15), wood_dark, 0.04)
    cube("Door frame right", (1.35, 2.95, 1.55), (0.20, 0.42, 3.15), wood_dark, 0.04)
    cube("Door frame top", (0, 2.95, 3.12), (2.85, 0.42, 0.20), wood_dark, 0.04)
    hinge = bpy.data.objects.new("Door hinge pivot", None)
    bpy.context.collection.objects.link(hinge)
    hinge.location = (-1.22, 2.70, 0)
    door = cube("Heavy cellar door", (0, 2.70, 1.52), (2.42, 0.16, 3.0), wood, 0.045)
    door.parent = hinge
    door.matrix_parent_inverse = hinge.matrix_world.inverted()
    for i in range(6):
        plank = cube(f"Door plank {i}", (-1.0 + i * 0.40, 2.605, 1.52),
                     (0.035, 0.025, 2.72), wood_dark)
        plank.parent = hinge
        plank.matrix_parent_inverse = hinge.matrix_world.inverted()
    for z in (0.55, 1.55, 2.52):
        bar = cube(f"Iron door brace {z}", (0, 2.56, z), (2.30, 0.07, 0.10), iron)
        bar.parent = hinge
        bar.matrix_parent_inverse = hinge.matrix_world.inverted()
    knob = sphere("Door handle", (0.82, 2.49, 1.48), (0.12, 0.09, 0.12), iron)
    knob.parent = hinge
    knob.matrix_parent_inverse = hinge.matrix_world.inverted()

    # A tall, deliberately faceless figure appears beyond the doorway.
    figure_root = bpy.data.objects.new("Entity root", None)
    bpy.context.collection.objects.link(figure_root)
    figure_root.location = (0.15, 3.45, 0)
    body = sphere("Entity torso", (0.15, 3.45, 1.35), (0.48, 0.25, 0.95), darkness)
    head = sphere("Entity head", (0.15, 3.43, 2.55), (0.34, 0.30, 0.43), darkness)
    left_arm = cylinder_between("Entity left arm", (-0.25, 3.4, 1.9), (-0.58, 3.32, 0.65), 0.13, darkness)
    right_arm = cylinder_between("Entity right arm", (0.55, 3.4, 1.9), (0.82, 3.30, 0.72), 0.13, darkness)
    left_leg = cylinder_between("Entity left leg", (-0.08, 3.45, 0.62), (-0.18, 3.2, 0.08), 0.16, darkness)
    right_leg = cylinder_between("Entity right leg", (0.32, 3.45, 0.62), (0.45, 3.2, 0.08), 0.16, darkness)
    for part in (body, head, left_arm, right_arm, left_leg, right_leg):
        part.parent = figure_root
        part.matrix_parent_inverse = figure_root.matrix_world.inverted()
    eye_l = sphere("Left glint", (-0.01, 3.145, 2.58), (0.035, 0.018, 0.025), eye)
    eye_r = sphere("Right glint", (0.25, 3.145, 2.58), (0.035, 0.018, 0.025), eye)
    for glint in (eye_l, eye_r):
        glint.parent = figure_root
        glint.matrix_parent_inverse = figure_root.matrix_world.inverted()

    # Foreground puddles catch the light; dust motes add depth without heavy simulation.
    for i, (x, y, sx) in enumerate(((-1.9, -1.5, 0.7), (1.4, 0.2, 0.55), (-0.4, 1.2, 0.8))):
        puddle = sphere(f"Floor puddle {i}", (x, y, 0.012), (sx, 0.48, 0.012), cold)
    for i in range(18):
        x = math.sin(i * 12.31) * 2.7
        y = -1.8 + (i % 6) * 0.83
        z = 0.5 + (i % 5) * 0.57
        mote = sphere(f"Dust mote {i}", (x, y, z), (0.018, 0.018, 0.018), warm)
        key(mote, 1, location=(x, y, z))
        key(mote, frame_count, location=(x + 0.10 * math.sin(i), y - 0.8, z + 0.18))

    bpy.ops.object.light_add(type="AREA", location=(0.0, -1.0, 4.0))
    key_light = bpy.context.object
    key_light.name = "Flickering overhead practical"
    key_light.data.energy = 260
    key_light.data.color = (1.0, 0.55, 0.28)
    key_light.data.shape = "DISK"
    key_light.data.size = 2.2
    aim(key_light, (0, 2.0, 1.0))

    bpy.ops.object.light_add(type="AREA", location=(0.0, 4.5, 2.7))
    rim = bpy.context.object
    rim.name = "Cold silhouette rim"
    rim.data.energy = 480
    rim.data.color = (0.20, 0.34, 0.75)
    rim.data.size = 1.6
    aim(rim, (0, 2.8, 1.3))

    bpy.ops.object.camera_add(location=(3.0, -7.8, 2.45))
    camera = bpy.context.object
    camera.name = "Slow cinematic push-in"
    camera.data.lens = 48
    aim(camera, (0, 2.7, 1.55))
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    engines = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 16
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.fps = FPS
    scene.frame_start = 1
    scene.frame_end = frame_count
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.world.color = (0.003, 0.004, 0.009)
    scene.view_settings.view_transform = "AgX"
    scene.camera.data.dof.use_dof = True
    scene.camera.data.dof.focus_object = door
    scene.camera.data.dof.aperture_fstop = 4.0
    scene.render.filepath = str(output.parent / f"{output.stem}_frame_")

    # Door opens; entity advances; camera pushes in and drifts slightly.
    key(hinge, 1, rotation=(0, 0, 0))
    key(hinge, frame_count // 2, rotation=(0, 0, -0.10))
    key(hinge, frame_count, rotation=(0, 0, -0.58))
    key(figure_root, 1, location=(0.15, 3.45, 0))
    key(figure_root, frame_count // 2, location=(0.15, 2.85, 0))
    key(figure_root, frame_count, location=(0.15, 1.85, 0))
    key(head, 1, rotation=(0, 0, 0))
    key(head, frame_count // 2, rotation=(0.05, 0, 0.08))
    key(head, frame_count, rotation=(0.12, 0, -0.12))
    for frame, energy in ((1, 260), (20, 180), (35, 310), (52, 90), (68, 340), (82, 120), (frame_count, 280)):
        key_light.data.energy = energy
        key_light.data.keyframe_insert(data_path="energy", frame=frame)
    for frame, loc in ((1, (3.0, -7.8, 2.45)), (frame_count // 2, (2.8, -7.0, 2.35)), (frame_count, (2.55, -6.2, 2.25))):
        camera.location = loc
        aim(camera, (0, 2.7, 1.55))
        camera.keyframe_insert(data_path="location", frame=frame)
        camera.keyframe_insert(data_path="rotation_euler", frame=frame)

    # Ensure smooth interpolation rather than stepped keyframes.
    for obj in bpy.data.objects:
        animation = obj.animation_data
        if animation and animation.action:
            for fc in animation.action.fcurves:
                for point in fc.keyframe_points:
                    point.interpolation = "BEZIER"

    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(animation=True)
    print(f"Rendered Blender shot: {output} ({frame_count} frames at {FPS} fps)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=("it", "en", "de", "hi"), default="it")
    parser.add_argument("--scene-number", type=int, default=12)
    parser.add_argument("--frame-count", type=int, default=96)
    parser.add_argument("--output", default="output/render_work/longform/cellar")
    blender_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = parser.parse_args(blender_args)
    if not 1 <= args.scene_number <= 24 or not 24 <= args.frame_count <= 240:
        raise ValueError("scene-number must be 1..24 and frame-count 24..240")
    build(args.language, args.scene_number, args.frame_count, Path(args.output))


if __name__ == "__main__":
    main()
