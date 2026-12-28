"""6-second Blender horror proof, isolated from the production renderer.

Uses anim-studio's Blender-first workflow and studiolib camera helpers where available.
A deliberately asset-free rigged mannequin keeps the proof reproducible in CI.
"""
import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ANIM_STUDIO = HERE.parents[1] / "vendor" / "external" / "anim-studio"
if ANIM_STUDIO.exists():
    sys.path.insert(0, str(ANIM_STUDIO))
    try:
        from studiolib.geometry import world_bbox
    except Exception:
        world_bbox = None
else:
    world_bbox = None

FPS = 24
FRAMES = 144
W, H = 480, 854


def mat(name, color, metallic=0.0, roughness=0.7, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if emission:
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = emission
    return m


def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("soft_edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        o.modifiers.new("weighted_normals", "WEIGHTED_NORMAL")
    return o


def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def key(obj, frame, location=None, rotation=None):
    if location is not None:
        obj.location = location
        obj.keyframe_insert(data_path="location", frame=frame)
    if rotation is not None:
        obj.rotation_euler = rotation
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def smooth_all(obj):
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    try:
        curves = ad.action.fcurves
    except AttributeError:
        curves = []
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"


def make_character():
    skin = mat("cold_skin", (0.25, 0.29, 0.34))
    coat = mat("dark_coat", (0.018, 0.025, 0.04))
    cloth = mat("trousers", (0.035, 0.04, 0.055))
    eyes = mat("eyes", (0.85, 0.025, 0.018), emission=1.4)

    bpy.ops.object.armature_add(enter_editmode=True, location=(-0.7, -1.2, 0))
    rig = bpy.context.object
    rig.name = "HorrorActor_Rig"
    arm = rig.data
    root = arm.edit_bones[0]
    root.name = "root"
    root.head = (0, 0, 0)
    root.tail = (0, 0, 0.9)

    def bone(name, head, tail, parent="root"):
        b = arm.edit_bones.new(name)
        b.head, b.tail = head, tail
        b.parent = arm.edit_bones[parent]
        b.use_connect = False
        return b

    bone("spine", (0, 0, 0.75), (0, 0, 1.45))
    bone("head", (0, 0, 1.45), (0, 0, 1.78), "spine")
    bone("upper_arm.L", (-0.24, 0, 1.35), (-0.48, 0, 0.98), "spine")
    bone("forearm.L", (-0.48, 0, 0.98), (-0.58, 0.05, 0.75), "upper_arm.L")
    bone("upper_arm.R", (0.24, 0, 1.35), (0.48, 0, 0.98), "spine")
    bone("forearm.R", (0.48, 0, 0.98), (0.58, 0.05, 0.75), "upper_arm.R")
    bone("thigh.L", (-0.13, 0, 0.78), (-0.16, 0, 0.42), "root")
    bone("shin.L", (-0.16, 0, 0.42), (-0.16, 0.03, 0.08), "thigh.L")
    bone("thigh.R", (0.13, 0, 0.78), (0.16, 0, 0.42), "root")
    bone("shin.R", (0.16, 0, 0.42), (0.16, 0.03, 0.08), "thigh.R")
    bpy.ops.object.mode_set(mode="OBJECT")

    def bone_parent(obj, bone_name):
        world = obj.matrix_world.copy()
        obj.parent = rig
        obj.parent_type = "BONE"
        obj.parent_bone = bone_name
        obj.matrix_world = world

    # Character mesh pieces are bone-parented to a real armature, allowing pose animation.
    pieces = [
        sphere("Actor_Torso", (-0.7, -1.2, 1.1), (0.32, 0.22, 0.48), coat),
        sphere("Actor_Head", (-0.7, -1.2, 1.66), (0.22, 0.21, 0.27), skin),
        sphere("Actor_L_UpperArm", (-0.94, -1.2, 1.16), (0.13, 0.14, 0.28), coat),
        sphere("Actor_L_Forearm", (-1.02, -1.15, 0.87), (0.105, 0.12, 0.25), coat),
        sphere("Actor_R_UpperArm", (-0.46, -1.2, 1.16), (0.13, 0.14, 0.28), coat),
        sphere("Actor_R_Forearm", (-0.38, -1.15, 0.87), (0.105, 0.12, 0.25), coat),
        sphere("Actor_L_Thigh", (-0.83, -1.2, 0.58), (0.15, 0.16, 0.28), cloth),
        sphere("Actor_L_Shin", (-0.86, -1.17, 0.25), (0.11, 0.12, 0.25), cloth),
        sphere("Actor_R_Thigh", (-0.57, -1.2, 0.58), (0.15, 0.16, 0.28), cloth),
        sphere("Actor_R_Shin", (-0.54, -1.17, 0.25), (0.11, 0.12, 0.25), cloth),
    ]
    parent_map = ["spine", "head", "upper_arm.L", "forearm.L", "upper_arm.R",
                  "forearm.R", "thigh.L", "shin.L", "thigh.R", "shin.R"]
    for obj, bn in zip(pieces, parent_map):
        bone_parent(obj, bn)

    # Face details sit on the head and glow faintly.
    for x in (-0.78, -0.62):
        e = sphere("Actor_Eye", (x, -1.385, 1.69), (0.025, 0.018, 0.035), eyes)
        bone_parent(e, "head")

    # Pose action: a hesitant approach, then a slow reach toward the door.
    pose = rig.pose.bones
    for f, z in [(1, 0), (42, 0), (72, 0.08), (110, 0.08), (144, 0.08)]:
        pose["root"].location.z = z
        pose["root"].keyframe_insert("location", frame=f)
    for f, rot in [(1, 0), (52, 0), (78, -0.62), (104, -0.62), (144, -0.25)]:
        pose["upper_arm.R"].rotation_euler[1] = rot
        pose["upper_arm.R"].keyframe_insert("rotation_euler", frame=f)
    for f, rot in [(1, 0), (52, 0), (78, 0.35), (104, 0.35), (144, 0.1)]:
        pose["forearm.R"].rotation_euler[1] = rot
        pose["forearm.R"].keyframe_insert("rotation_euler", frame=f)
    for f, rot in [(1, 0), (52, 0), (76, 0.18), (110, 0.18), (144, 0)]:
        pose["head"].rotation_euler[1] = rot
        pose["head"].keyframe_insert("rotation_euler", frame=f)
    for f, x in [(1, -0.7), (42, -0.7), (72, -0.48), (144, -0.48)]:
        rig.location.x = x
        rig.keyframe_insert("location", frame=f)
    smooth_all(rig)
    return rig


def make_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    floor = mat("floor_concrete", (0.028, 0.033, 0.045), roughness=0.92)
    wall = mat("wall", (0.055, 0.062, 0.075), roughness=0.95)
    door_mat = mat("door_wood_black", (0.07, 0.045, 0.035), roughness=0.65)
    metal = mat("handle", (0.34, 0.29, 0.19), metallic=0.8, roughness=0.25)
    darkness = mat("entity", (0.002, 0.002, 0.004), roughness=1)
    red = mat("warning_red", (0.6, 0.012, 0.008), emission=1.2)

    cube("Hall_Floor", (0, 0, -0.12), (7, 9, 0.24), floor)
    cube("Left_Wall", (-2.0, 0.2, 1.6), (0.18, 8, 3.2), wall)
    cube("Back_Wall", (2.1, 1.7, 1.6), (0.18, 5, 3.2), wall)
    cube("Ceiling", (0, 0, 3.3), (4.2, 8, 0.12), wall)

    # Door is hinged on its right edge; the gap opens toward the camera.
    hinge = bpy.data.empty if False else None
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(2.0, 0.15, 0))
    door_pivot = bpy.context.object
    door_pivot.name = "Door_Hinge"
    panel = cube("Heavy_Door", (1.95, -0.38, 1.12), (0.09, 1.15, 2.24), door_mat, 0.035)
    panel.parent = door_pivot
    panel.matrix_parent_inverse = door_pivot.matrix_world.inverted()
    panel.location = (-0.05, -0.53, 1.12)
    handle = sphere("Door_Handle", (1.84, -0.55, 1.05), (0.055, 0.055, 0.055), metal)
    handle.parent = door_pivot
    handle.matrix_parent_inverse = door_pivot.matrix_world.inverted()
    handle.location = (-0.16, -0.55, 1.05)
    for f, angle in [(1, 0), (88, 0), (112, -0.35), (144, -1.15)]:
        door_pivot.rotation_euler.z = angle
        door_pivot.keyframe_insert("rotation_euler", frame=f)
    smooth_all(door_pivot)

    # A thin, tall silhouette waits behind the door; only visible as it opens.
    entity_body = sphere("Entity_Body", (1.68, 0.55, 1.15), (0.24, 0.18, 0.78), darkness)
    entity_head = sphere("Entity_Head", (1.68, 0.55, 2.0), (0.22, 0.2, 0.24), darkness)
    for x in (1.60, 1.76):
        sphere("Entity_Eye", (x, 0.35, 2.04), (0.025, 0.018, 0.028), red)
    for obj in (entity_body, entity_head):
        obj.scale = (0.001, 0.001, 0.001)
        obj.keyframe_insert("scale", frame=1)
        obj.scale = (1, 1, 1)
        obj.keyframe_insert("scale", frame=118)
        obj.keyframe_insert("scale", frame=144)
        smooth_all(obj)

    make_character()

    # Camera moves forward throughout the shot, then subtly tilts toward the opening.
    bpy.ops.object.camera_add(location=(0.1, -7.2, 2.05))
    cam = bpy.context.object
    cam.name = "Horror_Camera"
    cam.data.lens = 42
    bpy.context.scene.camera = cam
    target = Vector((0.55, -0.1, 1.18))
    for f, loc in [(1, (0.1, -7.2, 2.05)), (80, (0.2, -6.0, 1.95)), (144, (0.48, -4.9, 1.8))]:
        cam.location = loc
        cam.rotation_euler = (target - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    smooth_all(cam)

    # Cold overhead practicals and a warm red spill from behind the door.
    def area(name, loc, color, power, size):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.color, data.shape, data.size = power, color, "DISK", size
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector((0, 0, 1)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        return obj

    area("Ceiling_Key", (-0.8, -0.6, 3.05), (0.38, 0.48, 0.72), 480, 3.0)
    red_light = area("Door_Red_Spill", (1.7, 0.9, 1.8), (1.0, 0.015, 0.008), 0, 1.4)
    for f, power in [(1, 0), (94, 0), (112, 80), (144, 220)]:
        red_light.data.energy = power
        red_light.data.keyframe_insert("energy", frame=f)

    world = bpy.data.worlds.new("night_world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.003, 0.004, 0.009, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.18
    bpy.context.scene.world = world

    scene = bpy.context.scene
    if world_bbox:
        meshes = [obj for obj in scene.objects if obj.type == "MESH"]
        bb_min, bb_max = world_bbox(meshes)
        print(f"[anim-studio] studiolib bounds: {tuple(bb_min)} -> {tuple(bb_max)}")
        if (bb_max - bb_min).length < 1.0:
            raise RuntimeError("Scene bounds are unexpectedly small")
    scene.frame_start, scene.frame_end, scene.render.fps = 1, FRAMES, FPS
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 32
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX" if "AgX" in bpy.context.scene.view_settings.bl_rna.properties["view_transform"].enum_items.keys() else "Standard"
    scene.render.image_settings.color_depth = "8"
    scene.render.filepath = str((HERE / "frames" / "frame_").resolve())
    scene.render.film_transparent = False
    scene.camera.data.dof.use_dof = True
    scene.camera.data.dof.focus_distance = 6.0
    scene.camera.data.dof.aperture_fstop = 2.8
    scene.render.resolution_percentage = 75
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str((HERE / "frames" / "frame_").resolve())
    scene.render.use_file_extension = True
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filepath = str((HERE / "frames" / "frame_").resolve())
    scene.frame_set(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="output/videos/anim_studio_horror_proof.mp4")
    args = ap.parse_args()
    make_scene()
    out = Path(args.output).resolve()
    frames = HERE / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.filepath = str(frames / "frame_")
    bpy.ops.render.render(animation=True)
    # Blender outputs PNGs; FFmpeg is deliberately kept outside Blender's Python.
    out.parent.mkdir(parents=True, exist_ok=True)
    import subprocess
    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i", str(frames / "frame_%04d.png"),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)
    ], check=True)
    if not out.exists() or out.stat().st_size < 100_000:
        raise SystemExit("MP4 missing or unexpectedly small")
    print(f"[proof] rendered {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
