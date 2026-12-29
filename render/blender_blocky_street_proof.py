"""Render a 6-second cinematic blocky-3D night-street proof with Blender.

Watcher animation, narration-driven facial motion, wet street details and cinematic depth experiment.
"""
import argparse
import math
import os
import random
import sys
import wave
from array import array
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def args_after_separator():
    values = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    parser.add_argument("--seconds", type=float, default=6.0)
    parser.add_argument("--width", type=int, default=540)
    parser.add_argument("--height", type=int, default=960)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--samples", type=int, default=2)
    parser.add_argument("--audio", type=Path, default=None)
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
    keyframe_step = max(1, int(round(fps / 4)))
    for frame in range(1, end_frame + 1, keyframe_step):
        angle = math.sin((frame / fps) * math.tau * 1.25 + phase) * amplitude
        pivot.rotation_euler[idx] = angle
        pivot.keyframe_insert(data_path=data_path, index=idx, frame=frame)



def add_rain(fps, end_frame):
    """Create dense, looping rain layers with distinct depth and fall speeds."""
    random.seed(4102)
    rain_mat, _ = emission_material("Cool rain streaks", (0.30, 0.40, 0.56), 0.22)
    # A short repeating fall cycle keeps rain moving throughout the entire shot.
    cycle_end = max(3, int(round(fps * 0.72)))
    for index in range(210):
        layer = index % 3
        if layer == 0:  # distant rain: fine and low contrast
            x = random.uniform(-4.2, 4.2)
            y = random.uniform(-1.0, 18.0)
            z = random.uniform(3.0, 9.0)
            length = random.uniform(0.20, 0.34)
            fall = random.uniform(4.0, 5.5)
            width = 0.011
        elif layer == 1:  # mid-ground rain
            x = random.uniform(-3.5, 3.5)
            y = random.uniform(-5.0, 10.0)
            z = random.uniform(1.5, 7.0)
            length = random.uniform(0.30, 0.52)
            fall = random.uniform(5.0, 6.8)
            width = 0.016
        else:  # near-camera streaks: longer, brighter and more visible
            x = random.uniform(-2.8, 2.8)
            y = random.uniform(-10.0, -4.0)
            z = random.uniform(1.0, 7.5)
            length = random.uniform(0.30, 0.52)
            fall = random.uniform(6.0, 8.0)
            width = 0.016
        streak = cube(
            f"Rain streak {index:03d}",
            (x, y, z),
            (width, width * 1.15, length),
            rain_mat,
        )
        streak.rotation_euler[0] = random.uniform(-0.34, -0.20)
        streak.rotation_euler[1] = random.uniform(-0.08, 0.08)
        # Offset each streak's cycle so the rainfall does not pulse in unison.
        phase = random.randint(0, cycle_end - 1)
        streak.location.z = z - fall * phase / cycle_end
        streak.keyframe_insert(data_path="location", frame=1)
        streak.location.z -= fall
        streak.keyframe_insert(data_path="location", frame=cycle_end)
        action = streak.animation_data.action
        for curve in action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "LINEAR"
            if curve.data_path == "location" and curve.array_index == 2:
                curve.modifiers.new(type="CYCLES")



def make_mara(fps, end_frame, jacket, skin, hair, jeans, shoe, white, dark, accent, audio_path=None):
    root = empty("Mara_character_root", (0, -4.5, 0))
    torso = cube("Mara_torso_jacket", (0, 0, 1.38), (0.72, 0.42, 0.92), jacket, root, 0.055)
    # Subtle breathing, then a short recoil when Mara notices the watcher.
    for frame, breath, lean in (
        (1, 1.000, 0.00), (int(fps * 1.5), 1.018, -0.015),
        (int(fps * 2.5), 1.000, 0.00), (int(fps * 3.0), 0.982, 0.055),
        (int(fps * 3.7), 1.012, -0.025), (end_frame, 1.000, 0.00)
    ):
        torso.scale.z = breath
        torso.rotation_euler[0] = lean
        torso.keyframe_insert(data_path="scale", index=2, frame=frame)
        torso.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)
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
    brow_rigs = []
    for eye_index, x in enumerate((-0.15, 0.15)):
        cube("Mara_eye_white", (x, -0.302, 0.32), (0.085, 0.025, 0.09), white, head)
        cube("Mara_pupil", (x, -0.321, 0.32), (0.035, 0.018, 0.055), dark, head)
        brow = cube(f"Mara_{eye_index}_brow", (x, -0.315, 0.42), (0.12, 0.025, 0.035), hair, head)
        brow_rigs.append(brow)
        # Fear expression: eyebrows lift, tighten, then settle.
        for frame, angle, z in ((1, 0.0, 0.42), (int(fps * 2.0), -0.16, 0.46),
                                (int(fps * 3.2), 0.10, 0.43), (end_frame, -0.08, 0.45)):
            brow.rotation_euler[1] = angle if eye_index == 0 else -angle
            brow.location.z = z
            brow.keyframe_insert(data_path="rotation_euler", index=1, frame=frame)
            brow.keyframe_insert(data_path="location", index=2, frame=frame)
        # Brief eyelid closures add readable fear/blink performance in close-up.
        eyelid = cube(f"Mara_{eye_index}_upper_eyelid", (x, -0.337, 0.365),
                      (0.095, 0.022, 0.018), skin, head)
        for blink_frame in (int(fps * 1.35), int(fps * 4.65)):
            eyelid.scale.z = 0.08
            eyelid.keyframe_insert(data_path="scale", index=2, frame=max(1, blink_frame - 1))
            eyelid.scale.z = 6.0
            eyelid.keyframe_insert(data_path="scale", index=2, frame=blink_frame)
            eyelid.keyframe_insert(data_path="scale", index=2, frame=blink_frame + 1)
            eyelid.scale.z = 0.08
            eyelid.keyframe_insert(data_path="scale", index=2, frame=min(end_frame, blink_frame + 2))
    # A true mouth cavity plus a hinged lower jaw reads clearly at portrait-video scale.
    mouth = cube("Mara_mouth", (0, -0.309, 0.15), (0.17, 0.035, 0.105), dark, head)
    tongue_mat = material("Mara mouth inner warm tone", (0.34, 0.035, 0.045), 0.82)
    cube("Mara_mouth_inner", (0, -0.331, 0.125), (0.075, 0.012, 0.018), tongue_mat, head)
    jaw_pivot = empty("Mara_lower_jaw_pivot", (0, -0.292, 0.115), head)
    cube("Mara_lower_jaw", (0, -0.012, -0.025), (0.205, 0.045, 0.065), skin, jaw_pivot, 0.012)
    if audio_path:
        # Amplitude-driven mouth cavity and jaw articulation from the actual narration waveform.
        with wave.open(str(audio_path), "rb") as wav:
            channels, sample_width, sample_rate = wav.getnchannels(), wav.getsampwidth(), wav.getframerate()
            if sample_width != 2:
                raise RuntimeError(f"Lip-sync QA: expected 16-bit PCM narration, got {sample_width * 8}-bit")
            samples = array("h", wav.readframes(wav.getnframes()))
            if sys.byteorder != "little":
                samples.byteswap()
        mono = [sum(samples[i:i + channels]) / channels for i in range(0, len(samples), channels)]
        envelope = []
        window = max(1, int(sample_rate * 0.045))
        for frame in range(1, end_frame + 1):
            center = int(((frame - 1) / fps) * sample_rate)
            start, stop = max(0, center - window // 2), min(len(mono), center + window // 2)
            chunk = mono[start:stop]
            rms = math.sqrt(sum(value * value for value in chunk) / max(1, len(chunk))) if chunk else 0.0
            envelope.append(rms)
        peak = max(envelope, default=1.0) or 1.0
        for frame, rms in enumerate(envelope, start=1):
            opening = min(1.0, rms / peak)
            mouth.scale.z = 0.18 + 0.82 * opening
            mouth.keyframe_insert(data_path="scale", index=2, frame=frame)
            jaw_pivot.rotation_euler[0] = -0.04 - 0.30 * opening
            jaw_pivot.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)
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
    # Soft stylized lighting does not need expensive per-frame shadow maps
    # on the free software-rendered CI runner.
    data.use_shadow = False
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    point_at(obj, target)
    return obj


def build_scene(fps, end_frame, audio_path=None):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.curves):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)

    asphalt = material("Wet midnight asphalt", (0.018, 0.027, 0.045), 0.48, 0.05)
    sidewalk = material("Concrete sidewalks", (0.12, 0.15, 0.19), 0.88)
    building_a = material("Blue grey brick", (0.055, 0.085, 0.13), 0.92)
    building_b = material("Shadowed brick", (0.035, 0.045, 0.075), 0.92)
    trim = material("Window trim", (0.10, 0.13, 0.18), 0.72)
    lamp_mat = material("Streetlamp metal", (0.045, 0.06, 0.08), 0.38, 0.75)
    jacket = material("Mara deep teal jacket", (0.035, 0.20, 0.24), 0.78)
    skin = material("Warm skin", (0.62, 0.37, 0.23), 0.78)
    hair = material("Dark brown hair", (0.035, 0.022, 0.018), 0.9)
    jeans = material("Blue denim", (0.035, 0.075, 0.20), 0.86)
    shoe = material("Black sneakers", (0.012, 0.016, 0.024), 0.52)
    white = material("Eye whites", (0.82, 0.84, 0.78), 0.35)
    dark = material("Face details and bag", (0.008, 0.012, 0.02), 0.45)
    accent = material("Muted red scarf", (0.42, 0.055, 0.055), 0.8)
    window_off = material("Dark glass", (0.008, 0.016, 0.028), 0.25, 0.12)
    window_on, window_emit = emission_material("Window that wakes up", (1.0, 0.46, 0.12), 0.0)

    cube("Road", (0, 3, -0.18), (7.5, 38, 0.35), asphalt)
    cube("Left sidewalk", (-4.35, 3, -0.12), (1.2, 38, 0.28), sidewalk)
    cube("Right sidewalk", (4.35, 3, -0.12), (1.2, 38, 0.28), sidewalk)
    # Dashed centre markings recede toward the vanishing point.
    for y in range(-10, 23, 5):
        cube("Road centre dash", (0, y, 0.006), (0.075, 2.1, 0.012), trim)

    # Fine rain catches the cool street lighting and adds foreground depth.
    add_rain(fps, end_frame)

    # A restrained street-level haze separates foreground characters from distant facades.
    haze_mat = bpy.data.materials.new("Thin blue alley haze")
    haze_mat.use_nodes = True
    haze_nodes = haze_mat.node_tree.nodes
    haze_nodes.clear()
    haze_out = haze_nodes.new("ShaderNodeOutputMaterial")
    haze_volume = haze_nodes.new("ShaderNodeVolumePrincipled")
    haze_volume.inputs["Color"].default_value = (0.20, 0.31, 0.48, 1.0)
    haze_volume.inputs["Density"].default_value = 0.0025
    haze_volume.inputs["Anisotropy"].default_value = 0.25
    haze_mat.node_tree.links.new(haze_volume.outputs["Volume"], haze_out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, 5.0, 2.4))
    haze = bpy.context.object
    haze.name = "Thin atmospheric alley haze"
    haze.dimensions = (8.2, 28.0, 4.8)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    haze.data.materials.append(haze_mat)

    # Repeating block-built facades, with a brighter target window on the right.
    for side in (-1, 1):
        for index, y in enumerate((2.5, 10.5, 18.5)):
            height = 6.0 + (index % 2) * 1.2
            x = side * (3.3 if side == 1 and index == 1 else 4.95)
            facade = building_a if (index + (side == 1)) % 2 == 0 else building_b
            facade_width = 3.6 if side == 1 else 4.0
            cube("Townhouse facade", (x, y, height / 2), (facade_width, 7.5, height), facade, bevel=0.035)
            front_y = y - 3.78
            for floor in range(2):
                z = 2.0 + floor * 2.25
                for window_index in range(2):
                    wx = x + (window_index - 0.5) * 1.25
                    is_target = side == 1 and index == 1 and floor == 1 and window_index == 0
                    if is_target:
                        # Pull the waking window toward the road so it reads in the portrait camera.
                        wx = 1.8
                        z = 3.55
                    pane = cube("Target lit window" if is_target else "Dark townhouse window",
                                (wx, front_y - 0.045, z), (0.62, 0.075, 0.72),
                                window_on if is_target else window_off, bevel=0.025)
                    if is_target:
                        cube("Target window left frame", (wx - 0.36, front_y - 0.09, z),
                             (0.08, 0.09, 0.86), trim)
                        cube("Target window right frame", (wx + 0.36, front_y - 0.09, z),
                             (0.08, 0.09, 0.86), trim)
                        cube("Target window upper frame", (wx, front_y - 0.09, z + 0.42),
                             (0.78, 0.09, 0.08), trim)
                        cube("Target window lower frame", (wx, front_y - 0.09, z - 0.42),
                             (0.78, 0.09, 0.08), trim)
                        window_emit.inputs["Strength"].default_value = 0.0
                        window_emit.inputs["Strength"].keyframe_insert("default_value", frame=1)
                        window_emit.inputs["Strength"].default_value = 6.0
                        window_emit.inputs["Strength"].keyframe_insert("default_value", frame=int(fps * 2.4))
                        window_emit.inputs["Strength"].default_value = 4.0
                        window_emit.inputs["Strength"].keyframe_insert("default_value", frame=end_frame)
                        # Warm spill from the window into the street.
                        ld = bpy.data.lights.new("Window warm spill", "AREA")
                        ld.energy = 260
                        ld.color = (1.0, 0.28, 0.08)
                        ld.shape = "RECTANGLE"
                        ld.size = 2.0
                        ld.use_shadow = False
                        lo = bpy.data.objects.new("Window warm spill", ld)
                        bpy.context.collection.objects.link(lo)
                        lo.location = (wx, front_y - 0.5, z)
                        point_at(lo, (0, -1, 1.0))
            cube("Building cornice", (x, y - 3.84, height), (4.1, 0.16, 0.16), trim)

    # Streetlights with warm pools, offset on alternating sides.
    for idx, y in enumerate((-1.0, 6.0, 13.0)):
        x = -3.55 if idx % 2 == 0 else 3.55
        cube("Streetlamp pole", (x, y, 2.45), (0.10, 0.10, 4.9), lamp_mat)
        cube("Streetlamp arm", (x + (0.55 if x < 0 else -0.55), y, 4.8),
             (1.1, 0.10, 0.10), lamp_mat)
        ld = bpy.data.lights.new("Warm streetlamp", "AREA")
        ld.energy = 55
        # Irregular low-amplitude flicker gives the wet street a lived-in horror ambience.
        for flicker_frame, flicker_energy in (
            (1, 55), (int(fps * 1.1), 48), (int(fps * 1.25), 58),
            (int(fps * 2.8), 52), (int(fps * 2.95), 61),
            (int(fps * 4.7), 47), (int(fps * 4.85), 56),
            (end_frame, 54),
        ):
            ld.energy = flicker_energy
            ld.keyframe_insert(data_path="energy", frame=flicker_frame)
        ld.color = (1.0, 0.56, 0.30)
        ld.use_shadow = False
        ld.shape = "DISK"
        ld.size = 2.2
        lo = bpy.data.objects.new("Warm streetlamp glow", ld)
        bpy.context.collection.objects.link(lo)
        lo.location = (x + (0.85 if x < 0 else -0.85), y, 4.65)
        point_at(lo, (0, y, 0))

    # Wet reflections: irregular shallow puddles catch the warm and cool lights.
    puddle_mat = material("Glossy rain puddles", (0.055, 0.095, 0.14), 0.22, 0.24)
    for index, (x, y, sx, sy) in enumerate((
        (-1.35, -7.0, 0.55, 1.15), (1.45, -3.2, 0.72, 0.48),
        (-0.55, 1.8, 0.92, 0.38), (1.8, 5.2, 0.48, 1.25),
        (-1.7, 9.0, 0.62, 0.34), (0.55, 12.0, 0.95, 0.42),
    )):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=16, ring_count=8, location=(x, y, 0.018)
        )
        puddle = bpy.context.object
        puddle.name = f"Rain puddle {index:02d}"
        puddle.scale = (sx, sy, 0.012)
        puddle.data.materials.append(puddle_mat)
        for poly in puddle.data.polygons:
            poly.use_smooth = True

    # Street dressing breaks the empty corridor silhouette and adds scale.
    metal = material("Street fixture dark metal", (0.018, 0.026, 0.038), 0.38, 0.72)
    door_mat = material("Recessed doorway", (0.012, 0.019, 0.031), 0.88)
    for side, y in ((-1, 0.0), (1, 7.8), (-1, 15.8)):
        wall_x = side * 4.95
        front_y = y - 3.78
        # A recessed doorway, frame, handle and a small overhead canopy.
        cube("Doorway recess", (wall_x, front_y - 0.052, 1.18),
             (1.18, 0.08, 2.35), door_mat)
        cube("Door frame left", (wall_x - 0.64, front_y - 0.12, 1.18),
             (0.10, 0.14, 2.48), trim)
        cube("Door frame right", (wall_x + 0.64, front_y - 0.12, 1.18),
             (0.10, 0.14, 2.48), trim)
        cube("Door canopy", (wall_x, front_y - 0.32, 2.45),
             (1.48, 0.62, 0.12), metal, bevel=0.035)
        cube("Door handle", (wall_x + 0.38, front_y - 0.15, 1.12),
             (0.045, 0.035, 0.16), lamp_mat)
        # A drain grate beside each doorway.
        cube("Storm drain", (side * 3.82, y - 1.2, 0.025),
             (0.38, 0.72, 0.035), metal, bevel=0.025)
        for slot in range(5):
            cube("Drain slot", (side * 3.82, y - 1.48 + slot * 0.14, 0.047),
                 (0.31, 0.025, 0.012), trim)

    # A distant blocky watcher gives the shot a clear horror beat without obscuring Mara.
    shadow_mat = material("Watcher silhouette", (0.006, 0.008, 0.014), 0.98)
    watcher_root = empty("Watcher_root", (1.20, 2.2, 0.0))
    watcher_root.scale = (0.58, 0.58, 0.58)
    # Keep the watcher offset from Mara's silhouette and let it advance with her,
    # so it reads as a separate threat rather than a second head above her.
    watcher_root.keyframe_insert(data_path="location", frame=1)
    watcher_root.location = (1.20, -1.8, 0.0)
    watcher_root.keyframe_insert(data_path="location", frame=end_frame)
    cube("Watcher torso", (0, 0, 1.35), (0.78, 0.38, 1.25), shadow_mat, watcher_root)
    for wx in (-0.15, 0.15):
        eye_mat, eye_node = emission_material("Watcher dim red eyes", (1.0, 0.012, 0.008), 0.25)
        cube("Watcher eye", (wx, -0.302, 2.22), (0.09, 0.025, 0.055), eye_mat, watcher_root)
        # Eyes flare briefly as the watcher advances, then dim again.
        for frame, strength in ((1, 0.25), (int(fps * 2.0), 0.25),
                                (int(fps * 2.5), 3.8), (int(fps * 3.1), 1.0),
                                (int(fps * 4.3), 4.2), (end_frame, 1.6)):
            eye_node.inputs["Strength"].default_value = strength
            eye_node.inputs["Strength"].keyframe_insert("default_value", frame=frame)
    for side, wx in (("left", -0.23), ("right", 0.23)):
        leg = empty(f"Watcher_{side}_leg_pivot", (wx, 0, 0.9), watcher_root)
        cube(f"Watcher {side} leg", (0, 0, -0.45), (0.25, 0.32, 0.9), shadow_mat, leg)
        animate_walk(leg, 0 if side == "left" else math.pi, 0.13, fps, end_frame)
        arm = empty(f"Watcher_{side}_arm_pivot", (wx * 2.0, 0, 1.78), watcher_root)
        cube(f"Watcher {side} arm", (0, 0, -0.43), (0.20, 0.30, 1.02), shadow_mat, arm)
        for claw_index, claw_x in enumerate((-0.075, 0.0, 0.075)):
            cube(f"Watcher {side} claw {claw_index}", (claw_x, -0.015, -1.00),
                 (0.055, 0.075, 0.22), shadow_mat, arm)
        animate_walk(arm, math.pi if side == "left" else 0, 0.10, fps, end_frame)
        if side == "right":
            # The watcher briefly reaches toward Mara as it closes the distance.
            for frame, angle in (
                (1, 0.0), (int(fps * 2.4), 0.05), (int(fps * 3.1), 0.48),
                (int(fps * 4.1), 0.22), (end_frame, 0.0),
            ):
                arm.rotation_euler[0] = angle
                arm.keyframe_insert(data_path="rotation_euler", index=0, frame=frame)
            for frame, angle in (
                (1, 0.0), (int(fps * 2.4), 0.0), (int(fps * 3.1), -0.42),
                (int(fps * 4.1), -0.18), (end_frame, 0.0),
            ):
                arm.rotation_euler[1] = angle
                arm.keyframe_insert(data_path="rotation_euler", index=1, frame=frame)
    # A slow, restrained head tilt makes the silhouette feel less mechanical.
    watcher_head = empty("Watcher_head_pivot", (0, -0.015, 2.18), watcher_root)
    cube("Watcher head", (0, 0, 0), (0.62, 0.55, 0.62), shadow_mat, watcher_head)
    mouth_mat, mouth_node = emission_material("Watcher ember mouth", (0.62, 0.004, 0.002), 0.18)
    cube("Watcher mouth slit", (0, -0.286, -0.15), (0.25, 0.025, 0.055),
         mouth_mat, watcher_head)
    for frame, strength in ((1, 0.12), (int(fps * 2.5), 0.65),
                            (int(fps * 3.1), 0.22), (int(fps * 4.3), 0.75),
                            (end_frame, 0.20)):
        mouth_node.inputs["Strength"].default_value = strength
        mouth_node.inputs["Strength"].keyframe_insert("default_value", frame=frame)
    for frame, angle in ((1, -0.03), (int(fps * 3.0), 0.20), (end_frame, -0.08)):
        watcher_head.rotation_euler[1] = angle
        watcher_head.keyframe_insert(data_path="rotation_euler", index=1, frame=frame)
    watcher_root.rotation_euler[2] = -0.08
    watcher_root.keyframe_insert(data_path="rotation_euler", index=2, frame=1)
    watcher_root.rotation_euler[2] = 0.08
    watcher_root.keyframe_insert(data_path="rotation_euler", index=2, frame=end_frame)

    make_mara(fps, end_frame, jacket, skin, hair, jeans, shoe, white, dark, accent, audio_path)
    # Mara notices the watcher, then turns back toward the viewer in alarm.
    head_turn = bpy.data.objects.get("Mara_head_turn_pivot")
    for frame, angle in ((1, 0.0), (int(fps * 2.0), 0.20),
                         (int(fps * 3.0), 0.32), (end_frame, -0.06)):
        head_turn.rotation_euler[2] = angle
        head_turn.keyframe_insert(data_path="rotation_euler", index=2, frame=frame)

    # Low-key cinematic lighting.
    add_area("Cool moon key", (-4.5, -3.0, 7.5), (0, 1, 0.8), 900, (0.34, 0.48, 0.78), 7.0)
    add_area("Soft front fill", (0.0, -7.0, 4.5), (0, -3.0, 1.2), 1100, (0.52, 0.66, 0.92), 6.0)
    add_area("Rear rim", (0, 7.0, 5.5), (0, -1, 1.5), 650, (0.9, 0.22, 0.10), 4.0)
    # A narrow cold rim separates the watcher silhouette from the dark alley.
    watcher_rim = add_area("Watcher cold rim", (2.4, -1.35, 3.1), (0.95, -0.2, 1.25),
                              650, (0.16, 0.38, 1.0), 1.5)

    world = bpy.data.worlds.new("Blue midnight world")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.006, 0.012, 0.026, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.26
    bpy.context.scene.world = world

    camera_data = bpy.data.cameras.new("Cinematic street camera")
    camera = bpy.data.objects.new("Cinematic street camera", camera_data)
    bpy.context.collection.objects.link(camera)
    # Track the protagonist's forward travel so she remains in frame.
    # Camera and target follow the same -Y path as Mara, preserving framing
    # while the street and lit window move through the background.
    # Keep the optical axis aligned with Mara's path. The earlier 3 m
    # lateral offset made her drift out of frame as perspective changed.
    camera.location = (0.0, -8.8, 3.65)
    camera.keyframe_insert(data_path="location", frame=1)
    camera.location = (0.14, -9.5, 3.65)
    camera.keyframe_insert(data_path="location", frame=int(fps * 3.0))
    camera.location = (0.24, -10.2, 3.65)
    camera.keyframe_insert(data_path="location", frame=end_frame)
    camera_target = empty("Camera_tracking_target", (0.0, 1.0, 2.15))
    camera_target.keyframe_insert(data_path="location", frame=1)
    camera_target.location = (0.08, 1.0, 2.15)
    camera_target.keyframe_insert(data_path="location", frame=int(fps * 3.0))
    camera_target.location = (0.14, 1.0, 2.15)
    camera_target.keyframe_insert(data_path="location", frame=end_frame)
    camera_target.keyframe_insert(data_path="location", frame=1)
    camera_target.location.y = -1.9
    camera_target.location.z = 2.15
    camera_target.keyframe_insert(data_path="location", frame=end_frame)
    tracking = camera.constraints.new(type="TRACK_TO")
    tracking.target = camera_target
    tracking.track_axis = "TRACK_NEGATIVE_Z"
    tracking.up_axis = "UP_Y"
    camera.data.lens = 54
    camera.data.dof.use_dof = True
    camera.data.dof.focus_object = bpy.data.objects.get("Mara_head")
    camera.data.dof.aperture_fstop = 4.5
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
    scene.camera.data.lens = 40
    scene.camera.data.keyframe_insert(data_path="lens", frame=1)
    scene.camera.data.lens = 48
    scene.camera.data.keyframe_insert(data_path="lens", frame=int(fps * 3.0))
    scene.camera.data.lens = 56
    scene.camera.data.keyframe_insert(data_path="lens", frame=end_frame)
    scene.render.filepath = "//frames/frame_"
    # Keep compositor disabled for fast, deterministic CPU rendering.
    scene.use_nodes = False
    return scene


def main():
    args = args_after_separator()
    output = Path(args.output).resolve()
    frames_dir = output / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    end_frame = int(round(args.seconds * args.fps))
    scene = build_scene(args.fps, end_frame, args.audio)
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
    scene.frame_set(1)
    start_x_offset = camera_target.location.x - mara.location.x
    scene.frame_set(end_frame)
    end_x_offset = camera_target.location.x - mara.location.x
    if abs(start_x_offset - end_x_offset) > 0.05 or abs(end_x_offset) > 0.18:
        raise RuntimeError(
            f"Camera horizontal-centering QA failed: start={start_x_offset}, end={end_x_offset}"
        )
    # Cinematic-animation QA: watcher limbs/head, eye-light pulse and narration-driven mouth must be keyed.
    for object_name in ("Watcher_left_leg_pivot", "Watcher_right_leg_pivot",
                        "Watcher_left_arm_pivot", "Watcher_right_arm_pivot",
                        "Watcher_head_pivot"):
        animated = bpy.data.objects.get(object_name)
        action = animated.animation_data.action if animated and animated.animation_data else None
        if not action or not action.fcurves:
            raise RuntimeError(f"Watcher animation QA failed: {object_name} has no animation curves")
    eye_material = bpy.data.materials.get("Watcher dim red eyes")
    eye_action = eye_material.node_tree.animation_data.action if (
        eye_material and eye_material.node_tree.animation_data
    ) else None
    if not eye_action or not eye_action.fcurves:
        raise RuntimeError("Watcher eye-flare QA failed: missing animated emission strength")
    for eye_index in (0, 1):
        lid = bpy.data.objects.get(f"Mara_{eye_index}_upper_eyelid")
        lid_action = lid.animation_data.action if lid and lid.animation_data else None
        if not lid_action or not any(curve.data_path == "scale" and curve.array_index == 2
                                     for curve in lid_action.fcurves):
            raise RuntimeError(f"Facial performance QA failed: eyelid {eye_index} has no blink animation")
    torso = bpy.data.objects.get("Mara_torso_jacket")
    torso_action = torso.animation_data.action if torso and torso.animation_data else None
    if not torso_action or not any(curve.data_path == "scale" for curve in torso_action.fcurves):
        raise RuntimeError("Body-acting QA failed: protagonist breathing/recoil animation is missing")
    for brow_index in (0, 1):
        brow = bpy.data.objects.get(f"Mara_{brow_index}_brow")
        brow_action = brow.animation_data.action if brow and brow.animation_data else None
        if not brow_action or not any(curve.data_path == "rotation_euler" for curve in brow_action.fcurves):
            raise RuntimeError(f"Facial performance QA failed: brow {brow_index} has no expression animation")
    head_turn = bpy.data.objects.get("Mara_head_turn_pivot")
    head_action = head_turn.animation_data.action if head_turn and head_turn.animation_data else None
    if not head_action or not any(curve.data_path == "rotation_euler" for curve in head_action.fcurves):
        raise RuntimeError("Character acting QA failed: protagonist head turn is missing")
    for eye_index in (0, 1):
        eyelid = bpy.data.objects.get(f"Mara_{eye_index}_upper_eyelid")
        action = eyelid.animation_data.action if eyelid and eyelid.animation_data else None
        curve = next((fc for fc in action.fcurves if fc.data_path == "scale" and fc.array_index == 2), None) if action else None
        values = [point.co.y for point in curve.keyframe_points] if curve else []
        if not values or max(values) - min(values) < 4.0:
            raise RuntimeError(f"Blink QA failed: eyelid {eye_index} does not visibly close across the eye")
    mouth_obj = bpy.data.objects.get("Mara_mouth")
    mouth_action = mouth_obj.animation_data.action if mouth_obj and mouth_obj.animation_data else None
    mouth_scale_curve = next(
        (curve for curve in mouth_action.fcurves if curve.data_path == "scale" and curve.array_index == 2),
        None,
    ) if mouth_action else None
    mouth_values = [point.co.y for point in mouth_scale_curve.keyframe_points] if mouth_scale_curve else []
    jaw_obj = bpy.data.objects.get("Mara_lower_jaw_pivot")
    jaw_action = jaw_obj.animation_data.action if jaw_obj and jaw_obj.animation_data else None
    jaw_curve = next(
        (curve for curve in jaw_action.fcurves if curve.data_path == "rotation_euler" and curve.array_index == 0),
        None,
    ) if jaw_action else None
    jaw_values = [point.co.y for point in jaw_curve.keyframe_points] if jaw_curve else []
    if (not mouth_scale_curve or len(mouth_values) < 2 or max(mouth_values) - min(mouth_values) < 0.35
            or not jaw_curve or len(jaw_values) < 2 or max(jaw_values) - min(jaw_values) < 0.10):
        raise RuntimeError("Lip-sync QA failed: visible mouth cavity and hinged jaw must both articulate with narration")
    watcher_rim_check = bpy.data.objects.get("Watcher cold rim")
    if not watcher_rim_check or watcher_rim_check.data.energy < 600:
        raise RuntimeError("Watcher rim-light QA failed: blue separation light is missing or too weak")

    haze_check = bpy.data.objects.get("Thin atmospheric alley haze")
    if not haze_check or not haze_check.data.materials:
        raise RuntimeError("Atmospheric haze QA failed: alley volume is missing")

    camera_check = bpy.data.objects.get("Cinematic street camera")
    if not camera_check or not camera_check.data.dof.use_dof or not camera_check.data.dof.focus_object:
        raise RuntimeError("Depth-of-field QA failed: camera focus is not configured")
    # Verify that the face is actually readable in the final portrait framing.
    head_obj = bpy.data.objects.get("Mara_head")
    for check_frame in (1, max(1, end_frame // 2), end_frame):
        scene.frame_set(check_frame)
        bpy.context.view_layer.update()
        projected = [world_to_camera_view(scene, camera_check, head_obj.matrix_world @ Vector(corner))
                     for corner in head_obj.bound_box]
        min_x, max_x = min(p.x for p in projected), max(p.x for p in projected)
        min_y, max_y = min(p.y for p in projected), max(p.y for p in projected)
        face_width, face_height = max_x - min_x, max_y - min_y
        center_x, center_y = (min_x + max_x) / 2, (min_y + max_y) / 2
        if (face_width < 0.10 or face_height < 0.08 or center_x < 0.20 or center_x > 0.80
                or center_y < 0.25 or center_y > 0.90):
            raise RuntimeError(
                f"Face-framing QA failed at frame {check_frame}: "
                f"size={face_width:.3f}x{face_height:.3f}, center={center_x:.3f},{center_y:.3f}"
            )
    print("FACE_FRAMING_QA_PASS: protagonist face remains readable in portrait composition", flush=True)
    # Keep the watcher visibly inside frame as a second readable story subject.
    watcher_meshes = [obj for obj in bpy.data.objects
                      if obj.type == "MESH" and obj.name.startswith("Watcher")]
    for check_frame in (1, max(1, end_frame // 2), end_frame):
        scene.frame_set(check_frame)
        bpy.context.view_layer.update()
        projected = [
            world_to_camera_view(scene, camera_check, obj.matrix_world @ Vector(corner))
            for obj in watcher_meshes for corner in obj.bound_box
        ]
        min_x, max_x = min(p.x for p in projected), max(p.x for p in projected)
        min_y, max_y = min(p.y for p in projected), max(p.y for p in projected)
        if min_x < 0.02 or max_x > 0.98 or min_y < 0.08 or max_y > 0.96:
            raise RuntimeError(
                f"Watcher-framing QA failed at frame {check_frame}: "
                f"full-character bounds={min_x:.3f},{min_y:.3f} to {max_x:.3f},{max_y:.3f}"
            )
        face_points = [world_to_camera_view(scene, camera_check, head_obj.matrix_world @ Vector(corner))
                       for corner in head_obj.bound_box]
        face_min_x, face_max_x = min(p.x for p in face_points), max(p.x for p in face_points)
        if not (min_x > face_max_x + 0.02 or max_x < face_min_x - 0.02):
            raise RuntimeError(
                f"Watcher separation QA failed at frame {check_frame}: "
                f"watcher x={min_x:.3f}..{max_x:.3f}, face x={face_min_x:.3f}..{face_max_x:.3f}"
            )
    print("WATCHER_FRAMING_QA_PASS: threat remains visible in portrait composition", flush=True)
    puddles = [obj for obj in bpy.data.objects if obj.name.startswith("Rain puddle ")]
    doorways = [obj for obj in bpy.data.objects if obj.name.startswith("Doorway recess")]
    if len(puddles) < 6 or len(doorways) < 3:
        raise RuntimeError(f"Environment detail QA failed: puddles={len(puddles)} doorways={len(doorways)}")
    watcher = bpy.data.objects.get("Watcher_root")
    scene.frame_set(1)
    watcher_start_x = watcher.location.x
    scene.frame_set(end_frame)
    watcher_end_x = watcher.location.x
    if max(abs(watcher_start_x), abs(watcher_end_x)) < 0.5:
        raise RuntimeError(
            f"Watcher separation QA failed: watcher too close to centre ({watcher_start_x}, {watcher_end_x})"
        )
    camera = bpy.data.objects.get("Cinematic street camera")
    # Validate the authored animation curves directly. Reading the evaluated
    # object transform after multiple frame_set calls proved unreliable in
    # background Blender; the F-curves are the source of truth for keyframes.
    action = camera.animation_data.action if camera.animation_data else None
    y_curve = next(
        (curve for curve in action.fcurves
         if curve.data_path == "location" and curve.array_index == 1),
        None,
    ) if action else None
    if y_curve is None or len(y_curve.keyframe_points) < 2:
        raise RuntimeError("Camera dolly QA failed: missing Y location keyframes")
    y_keys = sorted((point.co.x, point.co.y) for point in y_curve.keyframe_points)
    camera_start_y = y_keys[0][1]
    camera_end_y = y_keys[-1][1]
    if abs(camera_end_y - camera_start_y) < 1.0:
        raise RuntimeError(
            f"Camera dolly QA failed: authored Y travel too small ({camera_start_y} to {camera_end_y})"
        )
    print(
        f"FORWARD_WALK_QA_PASS start_y={start_y:.3f} end_y={end_y:.3f}; "
        f"CAMERA_FOLLOW_QA_PASS y_offset={start_offset:.3f} x_offset={end_x_offset:.3f}",
        flush=True,
    )
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height
    scene.eevee.taa_render_samples = max(4, min(16, args.samples))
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
