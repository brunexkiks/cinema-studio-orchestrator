#!/usr/bin/env python3
"""Starter Blender 4.x/5.x 3D Studio Scene Template (3-point motivated light + 3-depth staging + camera dolly)."""

import math
import bpy

# Reset scene cleanly
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 72
scene.render.fps = 24
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

# World dark studio atmosphere
world = bpy.data.worlds.new("StudioWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.015, 0.018, 0.025, 1.0)
    bg.inputs[1].default_value = 0.6

# Ground plane (Background / Midground anchor)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
ground = bpy.context.active_object
ground.name = "Stage_Floor"
mat_floor = bpy.data.materials.new("FloorMat")
mat_floor.use_nodes = True
mat_floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.055, 0.065, 1.0)
mat_floor.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35
ground.data.materials.append(mat_floor)

# Hero Subject (Midground)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.1, location=(0, 0, 1.15))
hero = bpy.context.active_object
hero.name = "Hero_Subject"
bpy.ops.object.shade_smooth()
mat_hero = bpy.data.materials.new("HeroMat")
mat_hero.use_nodes = True
mat_hero.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.82, 0.42, 0.16, 1.0)
mat_hero.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.35
mat_hero.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.28
hero.data.materials.append(mat_hero)

# 3-Point Cinematography Lighting (Agente 02: Soft warm key + negative fill + crisp cool rim)
def add_area_light(name, loc, rot_deg, energy, size, color):
    bpy.ops.object.light_add(type="AREA", location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    obj.data.energy = energy
    obj.data.size = size
    obj.data.color = color
    return obj

add_area_light("Key_Warm_3200K", (3.2, -3.0, 3.4), (52, 0, 42), 450.0, 2.5, (1.0, 0.88, 0.74))
add_area_light("Rim_Cool_6500K", (-2.8, 3.2, 2.8), (-48, 0, -135), 600.0, 1.2, (0.65, 0.82, 1.0))

# Camera with 50mm lens + Slow Push-In (Start, End, Speed, Static Subject Anchor)
bpy.ops.object.camera_add(location=(0.0, -6.2, 1.85), rotation=(math.radians(82), 0.0, 0.0))
cam = bpy.context.active_object
cam.name = "Hero_Camera_50mm"
cam.data.lens = 50.0
cam.data.dof.use_dof = True
cam.data.dof.focus_object = hero
cam.data.dof.aperture_fstop = 2.8
scene.camera = cam

cam.location = (0.0, -6.4, 1.90)
cam.keyframe_insert(data_path="location", frame=1)
cam.location = (0.0, -4.6, 1.65)
cam.keyframe_insert(data_path="location", frame=72)
