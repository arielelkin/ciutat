from pathlib import Path
import bpy as b
import numpy as np
root=Path(__file__).resolve().parents[2]
for name in ['normal','porcelain','white','blue','azure']:
    tex=b.data.images.load(str(root/('trencadis-'+name+'.png')))
    tex.colorspace_settings.name='Non-Color'
    arr=np.empty(1024*1024*4,dtype=np.float32)
    tex.pixels.foreach_get(arr)
    a=arr.reshape((1024,1024,4))[:,:,:3]
    for axis in (0,1):
        diff=abs(a-np.roll(a,1,axis=axis)).mean(axis=(1-axis,2))
        ratio=diff[0]/np.median(diff)
        print(name,axis,'wrapped edge / median adjacent pixel difference',round(float(ratio),3))
        assert .4<ratio<1.8
