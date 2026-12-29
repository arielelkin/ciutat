"""Assemble the campus and the Oceanogràfic. Blender +X along the complex, Z up, metres."""
from pathlib import Path
import bpy as b, bmesh, json, os
from mathutils import Vector
base=Path(__file__).resolve().parent
import runpy
levels=runpy.run_path(str(base/'levels.py'))
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
stats={}
placements={'site':(0,0,0),'hemisferic':(0,0,0),'palau':(-231.32,.87,0),
            'museu':(209.94,53.72,0),'umbracle':(105.48,-107.13,levels["PODIUM"]),
            'agora':(470.47,-.69,.25),'assut':(0,0,0),'ocean_site':(0,0,0),'oceanografic':(0,0,0)}
distant=os.getenv('DISTANT')=='1'
suffix='-distant' if distant else ''
for name,loc in placements.items():
    part=suffix if name in ('palau','hemisferic','museu','umbracle','oceanografic') else ''
    b.ops.object.select_all(action='DESELECT')
    b.ops.import_scene.gltf(filepath=str(base/(name+part+'.glb')))
    objects=list(b.context.selected_objects)
    group=b.data.collections.new(name)
    s.collection.children.link(group)
    for o in objects:
        if o.parent is None:o.location+=Vector(loc)
        for c in list(o.users_collection):c.objects.unlink(o)
        group.objects.link(o)
    b.context.view_layer.update()
    # Batch by material within each landmark.
    batches={}
    for o in objects:
        if o.type=='MESH':
            assert len(o.material_slots)==1,o.name
            batches.setdefault(o.active_material,[]).append(o)
    for m,obs in batches.items():
        b.ops.object.select_all(action='DESELECT')
        for o in obs:o.select_set(True)
        o=obs[0]
        b.context.view_layer.objects.active=o
        if len(obs)>1:b.ops.object.join()
        o.name=name+'__'+m.name
        b.ops.object.transform_apply(location=False,rotation=True,scale=True,isolate_users=True)
        o.data.name=o.name
        if any(f.area<1e-9 for f in o.data.polygons):
            bm=bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-9],context='FACES')
            bm.to_mesh(o.data)
            bm.free()
        assert not o.data.validate()
    b.context.view_layer.update()
    meshes=[o for o in group.objects if o.type=='MESH']
    pts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
    stats[name]=dict(origin=loc,meshes=len(meshes),triangles=sum(len(o.data.polygons) for o in meshes),bounds=[[round(min(a),3),round(max(a),3)] for a in zip(*pts)])
# Reuse identical packed texture images across imports, without merging
# images used with different colour spaces.
import hashlib
images={}
for image in list(b.data.images):
    if not image.packed_file:continue
    key=(image.colorspace_settings.name,hashlib.sha256(image.packed_file.data).digest())
    if key in images:
        image.user_remap(images[key])
        b.data.images.remove(image)
    else:images[key]=image
print('Distinct packed textures',len(images))
print(stats)
(base/('bounds'+suffix+'.json')).write_text(json.dumps(stats,indent=2))
b.ops.export_scene.gltf(filepath=str(base/('ciutat'+suffix+'.glb')),export_format='GLB',export_copyright='Map data © OpenStreetMap contributors, ODbL 1.0. PNOA © Instituto Geográfico Nacional (Spain).')
if distant or os.getenv("ONLY_GLB")=="1":
    print("GLB export complete")
    raise SystemExit(0)
s.world=b.data.worlds.new('Daylight')
s.world.use_nodes=True
sky=s.world.node_tree.nodes['Background']
sky.inputs[0].default_value=(.42,.62,.86,1)
sky.inputs[1].default_value=.65
b.ops.object.light_add(type='SUN',rotation=(.86,-.68,.14))
b.context.object.data.energy=4
b.context.object.data.angle=.045
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv("SAMPLES",32))
s.cycles.use_denoising=True
s.render.resolution_percentage=int(os.getenv("SIZE",100))
s.view_settings.look='AgX - Medium High Contrast'
def camera(name,offset,w,h):
    b.ops.object.camera_add(location=offset)
    cam=b.context.object
    cam.name=name
    cam.rotation_euler=(0,0,0) if name=='plan' else (-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.clip_end=5000
    rot=cam.rotation_euler.to_matrix()
    inv=rot.transposed()
    pts=[inv @ (o.matrix_world@v.co) for o in s.objects if o.type=='MESH' for v in o.data.vertices]
    x,y,z=zip(*pts)
    cam.location+=rot@Vector(((min(x)+max(x))/2,(min(y)+max(y))/2,0))
    cam.data.ortho_scale=max(max(x)-min(x),(max(y)-min(y))*w/h)*1.064
    return (cam,w,h)
def view(v):
    s.camera,s.render.resolution_x,s.render.resolution_y=v
    s.render.filepath=str(base/(s.camera.name+'.png'))
views=[camera('ciutat',(-645,-1180,855),2200,1240),camera('plan',(0,0,1300),2520,980),camera('north',(815,1210,515),2100,1020)]
view(views[0])
b.ops.object.select_all(action='DESELECT')
runpy.run_path(str(base/'trencadis.py'))['lining']()
b.ops.wm.save_as_mainfile(filepath=str(base/'ciutat.blend'))
for v in views:
    view(v)
    b.ops.render.render(write_still=True)
