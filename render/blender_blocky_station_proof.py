"""Render a 6-second cinematic blocky-3D night-street proof with Blender."""
import argparse
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def args_after_separator():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--seconds", type=float, default=6.0)
    parser.add_argument("--width", type=int, default=540)
    parser.add_argument("--height", type=int, default=960)
    parser.add_argument("--fps", type=int, default=24)
    return parser.parse_args(values)


def material(name, color, roughness=0.75, metallic=0.0, emission=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def emission_material(name, color, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*color, 1.0)
    emit.inputs["Strength"].default_value = strength
    mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat, emit


def cube(name, location, dimensions, mat, parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat:
        obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    if bevel:
        mod = obj.modifiers.new("Small manufactured edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return obj


def empty(name, location=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    if parent:
        obj.parent = parent
    return obj


def animate_walk(pivot, phase, amplitude, fps, end_frame, axis="X"):
    data_path = "rotation_euler"
    idx = 0 if axis == "X" else 1
    for frame in range(1, end_frame + 1, 6):
        angle = math.sin((frame / fps) * math.tau * 1.25 + phase) * amplitude
        pivot.rotation_euler[idx] = angle
        pivot.keyframe_insert(data_path=data_path, index=idx, frame=frame)


def make_mara(fps, end_frame, jacket, skin, hair, jeans, shoe, white, dark, accent):
    root = empty("Mara_character_root", (0, -4.5, 0))
    cube("Mara_torso_jacket", (0, 0, 1.38), (0.72, 0.42, 0.92), jacket, root, 0.055)
    cube("Mara_scarf", (0, -0.235, 1.73), (0.48, 0.055, 0.13), accent, root, 0.018)
    cube("Mara_neck", (0, 0, 1.93), (0.22, 0.22, 0.18), skin, root)
    # Build the head directly under its pivot; no post-parenting transform offsets.
    head = empty("Mara_head_turn_pivot", (0, 0, 1.96), root)
    cube("Mara_head", (0, -0.015, 0.27), (0.62, 0.56, 0.62), skin, head, 0.025)
    cube("Mara_hair_cap", (0, 0.015, 0.59), (0.67, 0.61, 0.18), hair, head, 0.025)
    cube("Mara_hair_back", (0, 0.235, 0.39), (0.59, 0.16, 0.49), hair, head)
    cube("Mara_fringe_left", (-0.19, -0.285, 0.51), (0.23, 0.08, 0.22), hair, head)
    cube("Mara_fringe_right", (0.08, -0.29, 0.52), (0.22, 0.08, 0.18), hair, head)
    # Face details sit on the camera-facing (-Y) plane.
    for x in (-0.15, 0.15):
        cube("Mara_eye_white", (x, -0.302, 0.32), (0.085, 0.025, 0.09), white, head)
        cube("Mara_pupil", (x, -0.321, 0.32), (0.035, 0.018, 0.055), dark, head)
        cube("Mara_brow", (x, -0.315, 0.42), (0.12, 0.025, 0.035), hair, head)
    cube("Mara_mouth", (0, -0.307, 0.15), (0.11, 0.025, 0.025), dark, head)
    # Backpack, visible behind the torso.
    cube("Mara_backpack", (0, 0.29, 1.45), (0.48, 0.22, 0.63), dark, root, 0.04)

    # Hinged limbs make the walk readable rather than sliding a single block.
    for side, x in (("left", -0.22), ("right", 0.22)):
        leg_pivot = empty(f"Mara_{side}_leg_pivot", (x, 0, 0.98), root)
        cube(f"Mara_{side}_jeans", (0, 0, -0.38), (0.27, 0.34, 0.78), jeans, leg_pivot, 0.025)
        cube(f"Mara_{side}_shoe", (0, -0.09, -0.78), (0.30, 0.48, 0.16), shoe, leg_pivot, 0.025)
        animate_walk(leg_pivot, 0 if side == "left" else math.pi, 0.42, fps, end_frame)

        arm_pivot = empty(f"Mara_{side}_arm_pivot", (x * 2.0, 0, 1.76), root)
        cube(f"Mara_{side}_sleeve", (0, 0, -0.31), (0.25, 0.34, 0.67), jacket, arm_pivot, 0.035)
        cube(f"Mara_{side}_hand", (0, -0.015, -0.69), (0.20, 0.25, 0.17), skin, arm_pivot, 0.025)
        animate_walk(arm_pivot, math.pi if side == "left" else 0, 0.30, fps, end_frame)

    # A subtle head turn when the window illuminates.
    head.rotation_euler[2] = 0
    head.keyframe_insert(data_path="rotation_euler", index=2, frame=int(fps * 2.5))
    head.rotation_euler[2] = 0.32
    head.keyframe_insert(data_path="rotation_euler", index=2, frame=int(fps * 3.8))
    head.rotation_euler[2] = 0.32
    head.keyframe_insert(data_path="rotation_euler", index=2, frame=end_frame)
    # Mara's face is built toward -Y (the camera side), so forward travel
    # must move toward decreasing Y. The previous +Y motion made her moonwalk.
    root.location.y = -1.6
    root.keyframe_insert(data_path="location", frame=1)
    root.location.y = -4.5
    root.keyframe_insert(data_path="location", frame=end_frame)
    return root


def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def add_area(name, location, target, energy, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    # Avoid per-frame area-light shadow maps on the free software-rendered runner.
    data.use_shadow = False
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    point_at(obj, target)
    return obj


def build_scene(fps, end_frame):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.curves):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

    floor = material("Station worn concrete", (0.105, 0.125, 0.15), 0.82)
    tile = material("Platform tile", (0.19, 0.22, 0.25), 0.78)
    wall = material("Station blue grey wall", (0.075, 0.105, 0.145), 0.9)
    wall_light = material("Wall lower panels", (0.14, 0.17, 0.19), 0.82)
    dark = material("Tunnel darkness", (0.008, 0.012, 0.02), 0.95)
    metal = material("Aged station metal", (0.11, 0.14, 0.17), 0.42, 0.72)
    yellow = material("Safety yellow", (0.9, 0.55, 0.06), 0.7)
    rail = material("Rail steel", (0.34, 0.39, 0.43), 0.3, 0.88)
    jacket = material("Mara deep teal jacket", (0.035, 0.20, 0.24), 0.78)
    skin = material("Warm skin", (0.62, 0.37, 0.23), 0.78)
    hair = material("Dark brown hair", (0.035, 0.022, 0.018), 0.9)
    jeans = material("Blue denim", (0.035, 0.075, 0.20), 0.86)
    shoe = material("Black sneakers", (0.012, 0.016, 0.024), 0.52)
    white = material("Eye whites", (0.82, 0.84, 0.78), 0.35)
    face_dark = material("Face details and bag", (0.008, 0.012, 0.02), 0.45)
    accent = material("Muted red scarf", (0.42, 0.055, 0.055), 0.8)
    panel_mat, panel_emit = emission_material("Flickering fluorescent panels", (0.60, 0.78, 1.0), 0.8)
    sign_mat, sign_emit = emission_material("Station sign glow", (0.06, 0.38, 0.48), 1.8)
    red_mat, red_emit = emission_material("Emergency red indicator", (0.8, 0.035, 0.025), 1.2)

    # A single coherent underground platform: tiled floor, tactile edge and twin rails.
    cube("Station platform floor", (0, 3, -0.22), (9.5, 42, 0.42), floor)
    cube("Platform walking strip", (-1.45, 3, 0.005), (5.8, 41, 0.035), tile)
    cube("Yellow tactile safety line", (2.05, 3, 0.035), (0.16, 41, 0.06), yellow)
    cube("Track bed", (4.25, 3, -0.25), (4.8, 42, 0.34), dark)
    for x in (3.15, 5.2):
        cube("Steel track rail", (x, 3, -0.02), (0.12, 42, 0.16), rail, bevel=0.025)
    for y in range(-16, 24, 1):
        cube("Track sleeper", (4.18, y, -0.04), (3.0, 0.13, 0.12), metal)

    # Long tiled walls and repeating structural columns define the station geography.
    cube("Back wall", (-5.0, 3, 2.6), (0.45, 42, 5.4), wall)
    cube("Outer tunnel wall", (6.8, 3, 2.6), (0.4, 42, 5.4), wall)
    cube("Wall lower trim", (-4.72, 3, 0.82), (0.12, 42, 0.12), metal)
    cube("Wall upper trim", (-4.72, 3, 2.65), (0.12, 42, 0.10), metal)
    for y in range(-14, 22, 4):
        cube("Platform wall panel", (-4.72, y, 1.75), (0.10, 3.75, 1.65), wall_light, bevel=0.025)
        cube("Platform support column", (2.65, y, 2.55), (0.42, 0.52, 5.1), metal, bevel=0.04)
        cube("Column base", (2.65, y, 0.28), (0.62, 0.70, 0.38), wall_light)
        cube("Overhead cross beam", (0.8, y, 5.05), (8.5, 0.38, 0.32), wall, bevel=0.04)

    # Ceiling ribs, fluorescent light boxes, benches, clock and physical signage.
    cube("Station ceiling", (0.8, 3, 5.48), (8.5, 42, 0.35), wall)
    for idx, y in enumerate(range(-12, 21, 5)):
        cube("Fluorescent housing", (-0.65, y, 5.20), (1.35, 2.2, 0.10), metal)
        light = cube("Fluorescent light panel", (-0.65, y, 5.13), (1.18, 1.95, 0.045), panel_mat)
        if idx in (1, 3):
            panel_emit.inputs["Strength"].default_value = 0.8
            panel_emit.inputs["Strength"].keyframe_insert("default_value", frame=1)
            panel_emit.inputs["Strength"].default_value = 0.12
            panel_emit.inputs["Strength"].keyframe_insert("default_value", frame=int(fps * 2.8))
            panel_emit.inputs["Strength"].default_value = 0.8
            panel_emit.inputs["Strength"].keyframe_insert("default_value", frame=end_frame)

    # Bench is a real 3D object with seat, legs and back; not a flat graphic.
    cube("Station bench seat", (-2.0, 2.5, 0.62), (2.0, 0.52, 0.14), metal, bevel=0.06)
    cube("Station bench back", (-2.0, 2.72, 1.05), (2.0, 0.14, 0.72), metal, bevel=0.06)
    for x in (-2.8, -1.2):
        cube("Bench leg", (x, 2.5, 0.30), (0.12, 0.12, 0.55), metal)
    cube("Platform information board", (-4.48, 0.5, 3.35), (0.10, 2.8, 0.95), dark, bevel=0.05)
    cube("Platform board cyan face", (-4.41, 0.5, 3.35), (0.035, 2.55, 0.68), sign_mat)
    cube("Emergency indicator", (-4.40, 8.5, 3.35), (0.04, 0.65, 0.30), red_mat)

    # A distant dark tunnel and a blocky silhouette give the shot a horror focal point.
    cube("Tunnel mouth", (4.15, 21.0, 2.1), (4.2, 0.25, 4.2), dark)
    entity = empty("Distant_shadow_figure", (0.8, 13.5, 0))
    cube("Shadow torso", (0, 0, 1.35), (0.58, 0.34, 1.0), dark, entity)
    cube("Shadow head", (0, -0.02, 2.05), (0.48, 0.48, 0.48), dark, entity)
    for x in (-0.18, 0.18):
        cube("Shadow leg", (x, 0, 0.48), (0.20, 0.28, 0.9), dark, entity)
    entity.scale = (0.85, 0.85, 0.85)
    # The silhouette slowly closes the distance while Mara walks toward camera.
    entity.location.y = 13.5
    entity.keyframe_insert(data_path="location", frame=1)
    entity.location.y = 7.5
    entity.keyframe_insert(data_path="location", frame=end_frame)

    make_mara(fps, end_frame, jacket, skin, hair, jeans, shoe, white, face_dark, accent)

    add_area("Cold station overhead key", (-1.0, -3.0, 7.0), (0, 2, 1.0), 1050, (0.34, 0.52, 0.78), 8.0)
    add_area("Platform front fill", (0.0, -8.0, 4.5), (0, -3.0, 1.2), 850, (0.50, 0.68, 0.90), 6.0)
    add_area("Tunnel rim light", (3.0, 12.0, 4.0), (0.8, 8.0, 1.2), 420, (0.10, 0.32, 0.42), 4.0)
    world = bpy.data.worlds.new("Underground station atmosphere")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.008, 0.016, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.18
    bpy.context.scene.world = world

    camera_data = bpy.data.cameras.new("Station cinematic camera")
    camera = bpy.data.objects.new("Station cinematic camera", camera_data)
    bpy.context.collection.objects.link(camera)
    # Place the camera on the wall-side of the platform, not behind a
    # structural column. This keeps Mara visible while the rails remain in view.
    camera.location = (-2.0, -13.8, 4.0)
    camera.keyframe_insert(data_path="location", frame=1)
    camera.location = (-2.0, -16.7, 4.0)
    camera.keyframe_insert(data_path="location", frame=end_frame)
    camera_target = empty("Camera_tracking_target", (-0.2, 1.0, 1.35))
    camera_target.keyframe_insert(data_path="location", frame=1)
    camera_target.location.y = -1.9
    camera_target.keyframe_insert(data_path="location", frame=end_frame)
    tracking = camera.constraints.new(type="TRACK_TO")
    tracking.target = camera_target
    tracking.track_axis = "TRACK_NEGATIVE_Z"
    tracking.up_axis = "UP_Y"
    camera.data.lens = 42
    camera.data.dof.use_dof = False
    camera.data.dof.focus_object = bpy.data.objects.get("Mara_torso_jacket")
    camera.data.dof.aperture_fstop = 5.6
    bpy.context.scene.camera = camera

    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = 2
    scene.render.use_persistent_data = True
    scene.render.resolution_x = 540
    scene.render.resolution_y = 960
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = end_frame
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    scene.render.image_settings.compression = 20
    scene.render.use_file_extension = True
    scene.render.filepath = "//frames/frame_"
    scene.use_nodes = False
    return scene


def main():
    args = args_after_separator()
    output = Path(args.output).resolve()
    frames_dir = output / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    end_frame = int(round(args.seconds * args.fps))
    scene = build_scene(args.fps, end_frame)
    # Runtime QA: the face points toward -Y, so a forward walk must decrease Y.
    mara = bpy.data.objects.get("Mara_character_root")
    scene.frame_set(1)
    start_y = mara.location.y
    scene.frame_set(end_frame)
    end_y = mara.location.y
    if not end_y < start_y:
        raise RuntimeError(
            f"Forward-walk QA failed: Mara must move toward -Y; start={start_y}, end={end_y}"
        )
    camera_target = bpy.data.objects.get("Camera_tracking_target")
    scene.frame_set(1)
    start_offset = camera_target.location.y - mara.location.y
    scene.frame_set(end_frame)
    end_offset = camera_target.location.y - mara.location.y
    if abs(start_offset - end_offset) > 0.05:
        raise RuntimeError(
            f"Camera-follow QA failed: target offset changed from {start_offset} to {end_offset}"
        )
    shadow = bpy.data.objects.get("Distant_shadow_figure")
    scene.frame_set(1)
    shadow_start_y = shadow.location.y
    scene.frame_set(end_frame)
    shadow_end_y = shadow.location.y
    if not shadow_end_y < shadow_start_y:
        raise RuntimeError(
            f"Shadow-approach QA failed: start={shadow_start_y}, end={shadow_end_y}"
        )
    print(
        f"FORWARD_WALK_QA_PASS start_y={start_y:.3f} end_y={end_y:.3f}; "
        f"CAMERA_FOLLOW_QA_PASS offset={start_offset:.3f}; "
        f"SHADOW_APPROACH_QA_PASS start_y={shadow_start_y:.3f} end_y={shadow_end_y:.3f}",
        flush=True,
    )
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.render.filepath = str(frames_dir / "frame_")
    for frame in range(1, end_frame + 1):
        scene.frame_set(frame)
        scene.render.filepath = str(frames_dir / f"frame_{frame:04d}.png")
        bpy.ops.render.render(write_still=True)
        if frame % 24 == 0:
            print(f"RENDER_PROGRESS {frame}/{end_frame}", flush=True)
    print(f"BLENDER_RENDER_COMPLETE frames={end_frame} output={frames_dir}", flush=True)


if __name__ == "__main__":
    main()
