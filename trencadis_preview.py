"""Reimport actual GLBs for oblique, near-field material checks, no overrides."""
import bpy as b
from pathlib import Path
from mathutils import Vector
base=Path(__file__).parent
for name,source,dir,view in [
    ('palau',(48,-75,28),(0,1,0),(.48,-.75,.28)),
    ('agora',(65,.9,12),(-1,0,0),(.69,.75,.22))]:
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(base/(name+'.glb')))
    sc=b.context.scene
    deps=b.context.evaluated_depsgraph_get()
    hit,p,n,_,ob,_=sc.ray_cast(deps,source,dir)
    print('Sample',name,p,n,ob.name)
    assert hit and ob.active_material.name.startswith('Trencadis')
    sc.world=b.data.worlds.new('Sky')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.72,1,1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.65
    b.ops.object.light_add(type='SUN')
    sun=b.context.object
    sun.data.energy=3
    sun.data.angle=.13
    eye=Vector(view).normalized()
    light=(n*2*eye.dot(n)-eye+Vector((.22,0,.24))).normalized()
    sun.rotation_euler=(-light).to_track_quat('-Z','Y').to_euler()
    b.ops.object.camera_add(location=p+1.6*eye)
    cam=b.context.object
    cam.rotation_euler=(-eye).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=47
    sc.camera=cam
    sc.render.engine='CYCLES'
    sc.cycles.samples=6
    sc.cycles.use_denoising=True
    sc.render.resolution_x=1100
    sc.render.resolution_y=720
    sc.render.resolution_percentage=100
    sc.render.filepath=str(base/('trencadis-'+name+'-preview.png'))
    b.ops.render.render(write_still=True)
