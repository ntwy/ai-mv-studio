"""Measure the silhouette of each cel for 3D die-cuts.
Only the vector contours are exported. Never changes any image.
Python 3.11 with numpy and opencv-python, separate from Blender.
"""
from pathlib import Path
import cv2, numpy as np
import json
root=Path(__file__).resolve().parents[1]
def contours(id):
    path=next((root/'Art').glob(id+'_*.png'))
    arr=cv2.imdecode(np.fromfile(path,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
    h,w,channels=arr.shape; assert channels==4
    cs=cv2.findContours((arr[:,:,3]>116).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
    out=[]
    for c in cs:
        if cv2.contourArea(c)<3840:continue
        x,y,dx,dy=cv2.boundingRect(c)
        pts=cv2.approxPolyDP(c,1.32,True)
        order=(0 if (y+dy/2)<h*.5 else 3)+int(3*(x+dx/2)/w)
        cm=cv2.moments(c)
        cent=[round(cm['m10']/cm['m00'],2),round(cm['m01']/cm['m00'],2)]
        out.append(dict(ix=order,center=cent,bounds=[x,y,dx,dy],path=pts[:,0,:].tolist()))
    return dict(size=[w,h],file=path.name,poses=sorted(out,key=lambda e:e['ix']))
if __name__=='__main__':
    groups={k:contours(k)for k in ['P61','P62']}
    for g,t in groups.items():
        assert len(t['poses'])==6 and [e['ix']for e in t['poses']]==list(range(6))
        print(g,[(p['center'],len(p['path'])) for p in t['poses']])
    (root/'Timing'/'Marionettes.json').write_text(json.dumps(groups,separators=(',',':')),'utf8')

