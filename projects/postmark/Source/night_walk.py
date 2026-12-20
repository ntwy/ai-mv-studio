"""A near-frozen footfall into a real-time walk. One camera all the way to the brass slot."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tailoring import *
import vestibule as car
a=args()
s=setup('02 | First train. A shoe breaks the signal.',origin,stop,'180C38',False,.314)
s.cycles.max_bounces=4
if a.size>=100:s.render.image_settings.color_depth='16'
s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=3
s.cycles.sample_clamp_indirect=10
house()
hero=mount(col('01   A single traveller'),a)
rail=col('02   Tin and velvet')
car.surfaces()
car.stripLight(rail)
from station import letterDoor
hingePoint=letterDoor(rail)
car.poles(rail)
lights=car.roof(rail)
car.bench(rail)
from station import platform
platform(rail)
if a.mode in ('Quick','Draft'):
    m=Mesh();m.box((0,-.86,-.029),(3.329,12.77,.058),car.chromium());m.done('Layout floor',c=rail)
else:
    from melt import iceFloor
    iceFloor(rail,s,a)
cam=camera('01   |   From a heel to her shoulder',origin,stop,cameraPath,1)
dof=cam.data.dof;dof.use_dof=True;dof.aperture_blades=9
for f in range(origin-3,stop+3):
    n=f-origin;eye,target,bank,lens=cameraPath(f)
    toe=ankle(n,-1)[0]+V((-.028,.055,-.042))
    body=center(n)-Y*.079+Z*.188
    focus=toe.lerp(body,smooth(n,124,154))
    focus=focus.lerp(hingePoint,smooth(n,221,240))
    dof.focus_distance=max(.015,(target-eye).normalized().dot(focus-eye))
    dof.aperture_fstop=sample([(0,8.6),(61,7.65),(107,6.92),(139,4.12),(167,2.766),(211,2.25),(241,1.57)],n)
    dof.keyframe_insert('focus_distance',frame=f)
    dof.keyframe_insert('aperture_fstop',frame=f)
for j,t in enumerate(contacts):mark(origin+t,'Contact    /    '+str(j+1))
mark(1066,'Follow the ripple');mark(1193,'The addressee')
ground=obj('Camera reports',c=rail)
def track(f):
    t=f-origin
    return ['A',project(s,hero[2]),project(s,ground,hingePoint),project(s,hero[3][0]),project(s,hero[3][1])]+[project(s,ground,k)for k in lights[:10]]+[project(s,ground,step(1)+Y*.059),project(s,ground,step(1)-Y*.045),project(s,ground,step(1)+Y*.109)]
s.cycles.use_denoising=True;s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.denoiser='OPTIX' if a.device=='OPTIX' else 'OPENIMAGEDENOISE'
render(s,a,track)
