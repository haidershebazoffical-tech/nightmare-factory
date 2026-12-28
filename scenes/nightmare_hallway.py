"""Nightmare Factory cloud-renderer proof of concept.
Original procedural Roblox-like horror hallway. No external assets required.
Rendered by JANCTION Render / Blender Eevee.
"""
import math
import bpy
from mathutils import Vector

# Clean scene
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 120
scene.render.fps = 24

def mat(name, color, rough=0.75, metallic=0.0, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    if emission:
        bs.inputs["Emission Color"].default_value = (*emission, 1)
        bs.inputs["Emission Strength"].default_value = strength
    return m

def cube(name, loc, scale, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod = o.modifiers.new("Edge highlights", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        o.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    return o

def area(name, loc, target, color, power, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj

wall = mat("Cold concrete", (0.105,0.13,0.17))
floor = mat("Wet dark floor", (0.035,0.05,0.07), 0.28)
trim = mat("Painted steel", (0.18,0.22,0.25), 0.42, 0.45)
door = mat("Old doors", (0.055,0.075,0.09))
skin = mat("Warm block skin", (0.48,0.28,0.19))
hood = mat("Daniel charcoal hoodie", (0.018,0.025,0.035))
pants = mat("Black trousers", (0.012,0.016,0.022))
shoe = mat("Dark sneakers", (0.025,0.03,0.04))
white = mat("Eye whites", (0.85,0.88,0.8), 0.3)
black = mat("Pupils", (0.004,0.006,0.008), 0.2)
red = mat("Emergency red", (0.35,0.015,0.01), 0.35, 0, (0.8,0.008,0.003), 3.0)
lamp = mat("Flickering fluorescent", (0.5,0.62,0.68), 0.3, 0, (0.5,0.7,0.9), 2.5)

# Long corridor, floor and ceiling
cube("Corridor floor", (0,1,-0.18), (6.2,22,0.35), floor)
cube("Ceiling", (0,1,4.7), (6.2,22,0.3), wall)
cube("Left wall", (-3.05,1,2.25), (0.3,22,4.5), wall)
cube("Right wall", (3.05,1,2.25), (0.3,22,4.5), wall)
for y in [-7,-2,3,8]:
    for x in [-2.88,2.88]:
        cube("Door frame", (x,y,1.35), (0.12,1.45,2.75), trim, 0.035)
        cube("Apartment door", (x*0.985,y,1.34), (0.10,1.28,2.55), door, 0.025)
        cube("Door handle", (x*0.965,y-0.42,1.25), (0.07,0.08,0.12), trim, 0.018)
for y in [-6,-1,4,9]:
    cube("Ceiling light casing", (0,y,4.48), (0.8,1.7,0.08), trim, 0.04)
    cube("Ceiling light", (0,y,4.42), (0.58,1.42,0.035), lamp, 0.02)

# Blocky character: all body parts remain crisp cuboids
def character(prefix, x, y, is_shadow=False):
    root = bpy.data.objects.new(prefix + " root", None)
    scene.collection.objects.link(root)
    root.location = (x,y,0)
    bodymat = mat(prefix+" silhouette", (0.006,0.008,0.012)) if is_shadow else hood
    legmat = bodymat if is_shadow else pants
    headmat = bodymat if is_shadow else skin
    def part(name, loc, size, material, bevel=0.015):
        o = cube(prefix+" "+name, (x+loc[0],y+loc[1],loc[2]), size, material, bevel)
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        return o
    torso = part("hoodie torso", (0,0,1.45), (0.82,0.42,0.92), bodymat, 0.035)
    head = part("cuboid head", (0,-0.015,2.25), (0.68,0.62,0.66), headmat, 0.025)
    if not is_shadow:
        part("left eye",(-0.17,-0.337,2.31),(0.12,0.035,0.09),white,0.01)
        part("right eye",(0.17,-0.337,2.31),(0.12,0.035,0.09),white,0.01)
        part("left pupil",(-0.17,-0.36,2.31),(0.045,0.02,0.06),black,0.005)
        part("right pupil",(0.17,-0.36,2.31),(0.045,0.02,0.06),black,0.005)
        part("hair", (0,0.015,2.61),(0.72,0.65,0.18),black,0.01)
    # limb pivot origins are at shoulders/hips; mesh is offset from the pivot
    def limb(name, pivot, size, material, offset):
        o = cube(prefix+" "+name, (x+pivot[0],y+pivot[1],pivot[2]), size, material, 0.018)
        # Shift mesh so its origin is at the joint, allowing natural swinging
        for v in o.data.vertices:
            v.co.z += offset
        o.parent = root
        o.matrix_parent_inverse = root.matrix_world.inverted()
        return o
    armL = limb("left arm",(-0.52,0,1.82),(0.24,0.28,0.78),headmat if not is_shadow else bodymat,-0.36)
    armR = limb("right arm",(0.52,0,1.82),(0.24,0.28,0.78),headmat if not is_shadow else bodymat,-0.36)
    legL = limb("left leg",(-0.22,0,0.92),(0.29,0.34,0.82),legmat,-0.38)
    legR = limb("right leg",(0.22,0,0.92),(0.29,0.34,0.82),legmat,-0.38)
    part("left shoe",(-0.22,-0.12,0.12),(0.34,0.55,0.22),shoe,0.025) if not is_shadow else None
    part("right shoe",(0.22,-0.12,0.12),(0.34,0.55,0.22),shoe,0.025) if not is_shadow else None
    return root, head, armL, armR, legL, legR

hero, hero_head, hL, hR, lL, lR = character("Daniel",0,0,False)
shadow, sh_head, sL, sR, slL, srR = character("The Caller",0,4.6,True)
shadow.scale = (1.22,1.0,1.18)

# Daniel's walk cycle transitions into a frightened turn
for f, y, turn in [(1,0,0),(35,-0.7,0),(58,-1.0,0),(76,-1.0,0),(96,-1.0,math.radians(155)),(120,-1.0,math.radians(180))]:
    hero.location.y = y
    hero.rotation_euler.z = turn
    hero.keyframe_insert(data_path="location", frame=f)
    hero.keyframe_insert(data_path="rotation_euler", frame=f)
for f in range(1,121,6):
    phase = (f/24.0)*2*math.pi*1.6
    amp = 0.42 if f < 58 else (0.12 if f < 90 else 0.02)
    for obj, value in [(hL,math.sin(phase)*amp),(hR,-math.sin(phase)*amp),(lL,-math.sin(phase)*amp),(lR,math.sin(phase)*amp)]:
        obj.rotation_euler.x = value
        obj.keyframe_insert(data_path="rotation_euler",frame=f)
    hero.location.z = abs(math.sin(phase))*0.055
    hero.keyframe_insert(data_path="location", index=2, frame=f)
for f, y in [(1,4.6),(58,4.6),(90,3.8),(120,3.0)]:
    shadow.location.y = y
    shadow.keyframe_insert(data_path="location",frame=f)
for f, z in [(1,0),(70,0),(95,math.radians(8)),(120,math.radians(-5))]:
    shadow.rotation_euler.z = z
    shadow.keyframe_insert(data_path="rotation_euler",frame=f)

# Red exit sign and environmental lighting
cube("Exit sign", (0,9,3.55),(1.2,0.08,0.32),red,0.04)
area("Cold key",(-1.5,-3.5,3.9),(0,0,1.2),(0.48,0.65,1.0),520,4.0)
area("Red backlight",(0,5.5,3.3),(0,1.5,1.2),(1.0,0.015,0.01),850,2.0)
area("Side rim",(2.5,1.5,3.0),(0,0,1.5),(0.15,0.38,1.0),420,3.0)

# Vertical cinematic camera: slow push-in, then slight orbit as Daniel turns
target = bpy.data.objects.new("Camera target",None)
scene.collection.objects.link(target)
for f, loc, aim in [
    (1,(0,-9.8,3.05),(0,0.4,1.55)),
    (40,(0,-8.6,2.9),(0,-0.2,1.55)),
    (78,(-0.55,-6.8,2.65),(0,-0.8,1.65)),
    (120,(0.35,-5.7,2.45),(0,-0.7,1.75))
]:
    target.location = aim
    target.keyframe_insert(data_path="location",frame=f)
    # Camera position keyed for controlled cinematic motion
    cam_pos = bpy.data.objects.get("Camera")
    if cam_pos is None:
        cd = bpy.data.cameras.new("Camera")
        cam_pos = bpy.data.objects.new("Camera",cd)
        scene.collection.objects.link(cam_pos)
        scene.camera = cam_pos
        cam_pos.data.lens = 42
        track = cam_pos.constraints.new("TRACK_TO")
        track.target = target
        track.track_axis = "TRACK_NEGATIVE_Z"
        track.up_axis = "UP_Z"
    cam_pos.location = loc
    cam_pos.keyframe_insert(data_path="location",frame=f)

# Horror atmosphere
world = bpy.data.worlds.new("Night corridor world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.008,0.012,0.02,1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.22
scene.world = world
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.camera.data.lens = 42
scene.camera.data.dof.use_dof = True
scene.camera.data.dof.focus_object = hero_head
scene.camera.data.dof.aperture_fstop = 3.2
scene.render.fps = 24
scene.frame_set(1)
