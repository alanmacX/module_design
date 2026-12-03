"""Build four weather icons as mesh geometry; bake transparent widget artwork.
Run: blender -b -t 6 -P scripts/render-weather-icons.py
"""
import bpy, math, os
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parents[1]/'xiaotie-studio'/'weather'/'assets'
OUT.mkdir(parents=True,exist_ok=True)
MESH_OUT=Path(os.environ['WEATHER_GLB_OUTPUT']).resolve() if 'WEATHER_GLB_OUTPUT' in os.environ else None
if MESH_OUT: MESH_OUT.mkdir(parents=True,exist_ok=True)

def rgb(code):
    srgb=[int(code[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4 for v in srgb)

def mat(name, color, roughness, coat=.24):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb(color),1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb(color),1)
    bs.inputs['Roughness'].default_value=roughness
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=.28
    return m

def surface(obj,m):
    obj.data.materials.append(m)
    for p in obj.data.polygons: p.use_smooth=True
    return obj

def ball(name, pos, scale, m, zrot=0):
    rings=24 if max(scale)>.12 else 8
    bpy.ops.mesh.primitive_uv_sphere_add(segments=rings*2,ring_count=rings,location=pos)
    o=bpy.context.object;o.name=name;o.scale=scale;o.rotation_euler[2]=zrot
    return surface(o,m)

def rod(name, a, b, r, m):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=(b-a).length,location=(a+b)/2)
    o=bpy.context.object;o.name=name;o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y')
    surface(o,m)
    for i,p in enumerate((a,b)):ball(name+f' end {i}',p,(r,r,r),m)

def cloud(m,y=0):
    o=ball('Cloud base',(0,-.17+y,0),(.96,.385,.35),m)
    parts=[o]
    for i,(x,k,z,s) in enumerate([(-.50,-.01,.035,.43),(-.16,.25,.10,.57),(.29,.15,.05,.51),(.57,-.03,.05,.38)]):
        parts.append(ball(f'Cloud lobe {i+1}',(x,k+y,z),(s,s,s*.8),m))
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:obj.select_set(True)
    bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    rem=o.modifiers.new('Unify cloud lobes','REMESH')
    rem.mode='VOXEL';rem.voxel_size=.034;rem.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=rem.name)
    mod=o.modifiers.new('Soften transitions','SMOOTH');mod.factor=1.1;mod.iterations=5
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return o

def drop(name,pos,k,m):
    o=ball(name,pos,(1,1,1),m)
    for v in o.data.vertices:
        x,y,z=v.co
        fac=.87-.38*y
        v.co=(x*.145*fac*k,y*.255*k,z*.13*fac*k)
    o.rotation_euler[2]=-.34
    return o

def frost(name, pos, radius, m):
    x,y,z=pos
    def p(r,a):return (x+r*math.cos(a),y+r*math.sin(a),z)
    for i in range(6):
        theta=math.tau*i/6+math.pi/6
        rod(name,p(0,theta),p(radius,theta),.027,m)
        joint=p(radius*.63,theta)
        for side in [-1,1]:
            a=theta+side*.83
            tip=(joint[0]+radius*.31*math.cos(a),joint[1]+radius*.31*math.sin(a),z)
            rod(name+' fork',joint,tip,.023,m)

def setup(scene):
    scene.render.engine='CYCLES'
    scene.cycles.samples=64;scene.cycles.use_denoising=False
    scene.render.resolution_x=512;scene.render.resolution_y=512;scene.render.resolution_percentage=100
    scene.render.film_transparent=True;scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    scene.world=bpy.data.worlds.new('Studio ambient');scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.72,.82,1,1)
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.32
    bpy.ops.object.camera_add(location=(1.55,-1.65,10))
    cam=bpy.context.object;cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=2.78;scene.camera=cam
    for name,pos,power,size,color in [
        ('Softbox',(-3,4,6),520,4,(1,.87,.70)),
        ('Fill',(4,-1,5),185,4,(.79,.87,1)),
        ('Rim',(1,4,-2),180,3,(.83,.89,1))]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        light=bpy.context.object;light.name=name;light.data.energy=power
        light.data.color=color;light.data.shape='DISK';light.data.size=size
        light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()

for weather in ('sunny','cloudy','rain','snow'):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;setup(scene)
    if weather=='sunny':
        core=mat('Apricot glazed ceramic','ffad23',.24,.36)
        ray=mat('Amber glazed ceramic','f7a13a',.28,.30)
        ball('Sun',(0,0,.03),(.56,.56,.39),core)
        for i in range(8):
            a=math.tau*i/8+math.pi/8
            v=(math.cos(a),math.sin(a))
            rod(f'Ray {i+1}',(.735*v[0],.735*v[1],-.015),(1.01*v[0],1.01*v[1],-.015),.089,ray)
    if weather=='cloudy':
        back=mat('Slate blue porcelain','8093ae',.40)
        ball('Distant cloud left',(.48,.25,-.34),(.59,.35,.29),back)
        ball('Distant cloud crown',(.53,.43,-.34),(.39,.4,.30),back)
        o=cloud(mat('Warm porcelain','f5f4ed',.36),-.18);o.location.x-=.12
    if weather in ('rain','snow'):
        cloud(mat('Rain cloud' if weather=='rain' else 'Snow cloud','7f90b2' if weather=='rain' else 'e8effa',.36),.26)
    if weather=='rain':
        rain=mat('Blue glaze','3386d1',.20,.40)
        for i,(pos,k) in enumerate([((-.54,-.60,.24),.91),((-.07,-.79,.27),1.09),((.44,-.59,.23),.88)]):
            drop(f'Drop {i+1}',pos,k,rain)
    if weather=='snow':
        ice=mat('Blue porcelain crystals','71aedf',.29,.29)
        frost('Small crystal',(-.47,-.52,.31),.19,ice)
        frost('Large crystal',(.10,-.73,.32),.28,ice)
        frost('Small crystal',(.57,-.48,.31),.16,ice)
    scene.render.filepath=str(OUT/f'{weather}.png')
    bpy.ops.render.render(write_still=True)
    if MESH_OUT:
        bpy.ops.object.select_all(action='DESELECT')
        for obj in scene.objects:
            if obj.type=='MESH':obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(MESH_OUT/f'{weather}.glb'),export_format='GLB',use_selection=True)
