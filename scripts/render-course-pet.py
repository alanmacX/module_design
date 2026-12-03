"""Render the existing GLB's character as transparent studio portraits (Blender 4.x)."""
import bpy
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / 'xiaotie-studio/pet3d/xiaotie_space.glb'))
scene = bpy.context.scene
char = ['Body_Orb', 'Bunny_Ear', 'Bunny_Lining']
for o in list(scene.objects):
    if o.type in {'CAMERA', 'LIGHT'} or (o.type == 'MESH' and not any(o.name.startswith(key) for key in char + ['Eye_', 'Face_Doze_', 'Face_Arch_'])):
        o.hide_render = True
bunny = bpy.data.objects.get('Hat_Bunny')
if bunny:
    bunny.scale = (1, 1, 1)
    bunny.location = (0, -.018, .47)
for mat in bpy.data.materials:
    if mat.name.startswith('Mat_PetBody'):
        p = mat.node_tree.nodes.get('Principled BSDF')
        if p:
            p.inputs['Base Color'].default_value = (0.69, 0.56, 0.40, 1)
            p.inputs['Roughness'].default_value = .36
            p.inputs['Coat Weight'].default_value = .17

def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z', 'Y').to_euler()

cam = bpy.data.cameras.new('Portrait camera')
camera = bpy.data.objects.new('Portrait camera', cam)
scene.collection.objects.link(camera)
camera.location = (.86, -5.6, 1.72)
aim(camera, (0, 0, .71))
cam.type = 'ORTHO'
cam.ortho_scale = 1.55
scene.camera = camera

def soft(name, at, energy, size, rgb):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.size, data.color = energy, size, rgb
    light = bpy.data.objects.new(name, data)
    scene.collection.objects.link(light)
    light.location = at
    aim(light, (0, 0, .7))

soft('Key', (-3, -4, 5), 420, 4, (1,.91,.82))
soft('Fill', (4, -2, 2), 110, 4, (.76,.84,1))
soft('Edge', (1, 3, 4), 300, 3, (1,.92,.80))
scene.render.engine='CYCLES'
scene.cycles.samples=128
scene.cycles.use_denoising=False
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_x=scene.render.resolution_y=420
scene.render.resolution_percentage=100
dest=root / 'xiaotie-studio/course/assets'
dest.mkdir(parents=True,exist_ok=True)
for pose, eyes in [('rest','Eye_'),('sleep','Face_Doze_'),('happy','Face_Arch_')]:
    for o in scene.objects:
        if o.type=='MESH' and o.name.startswith(('Eye_','Face_Doze_', 'Face_Arch_')):
            o.hide_render = not o.name.startswith(eyes)
            o.scale = (1, 1, 1)
    scene.render.filepath=str(dest / ('pet-'+pose+'.png'))
    bpy.ops.render.render(write_still=True)
