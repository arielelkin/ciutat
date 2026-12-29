import bpy as b
from pathlib import Path
base=Path(__file__).parent
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(base/'ocean_site.glb'))
b.ops.import_scene.gltf(filepath=str(base/"site.glb"))
b.ops.object.camera_add(location=(730,90,600))
c=b.context.object
c.data.type="ORTHO"
c.data.ortho_scale=575
c.data.clip_end=1200
s=b.context.scene
s.camera=c
s.render.engine='BLENDER_WORKBENCH'
s.display.shading.color_type='MATERIAL'
s.display.shading.light='FLAT'
s.render.resolution_x=1150
s.render.resolution_y=930
s.render.resolution_percentage=100
s.render.filepath=str(base/'ocean_site_preview.png')
b.ops.render.render(write_still=True)
