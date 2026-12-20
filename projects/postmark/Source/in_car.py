"""02 | 103 frames. The distance between her and the red postbox."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from passenger import *
a=args()
s=setup('02 | The night train',first,last,'211442',False,.327)
s.cycles.samples=46
s.cycles.max_bounces=3;s.cycles.glossy_bounces=2
house()
girl=col('01 | To the window')
hero=assembleBody(girl)
def modelSheet(f,_):
    t=f-first;pt=pelvis(t)
    d0=pt+V((.24,-3.66,.119))
    tar=pt+V((0.,0,.0))
    return(d0,tar,0,37)
def test():
    m=Mesh();m.box((0,2,-.04),(13,17,.08),11)
    for j in range(-4,12):
        m.box((0,j*.484,-.004),(11,.008,.009),10)
    m.done('Calibration')
    camera('A | Heel',first,last,modelSheet)
if a.mode=='Model':
    test()
    render(s,a)
else:
    from vestibule import live
    track=live(s,hero,col('02 | Frost on the horizon'))
    s.cycles.use_denoising=True
    s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    s.cycles.denoiser='OPTIX' if a.device=='OPTIX' else 'OPENIMAGEDENOISE'
    render(s,a,track)
