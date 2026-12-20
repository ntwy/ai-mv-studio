"""Convert font outlines to AE cubic paths. The OFL applies to the font."""
from pathlib import Path
import sys,json,collections,math
root=Path(__file__).resolve().parents[1]
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
def pt(x,y):return (round(x,2),round(y,2))
def sub(a,b):return (round(a[0]-b[0],2),round(a[1]-b[1],2))
class Out(BasePen):
    def __init__(self,gs,advance,em):
        super().__init__(gs);self.paths=[];self.x=advance/2;self.em=em
    def cv(self,p):
        return pt((p[0]-self.x)*1000/self.em,(.375*self.em-p[1])*1000/self.em)
    def _moveTo(self,p):
        self.v=[self.cv(p)];self.t=[[0,0]];self.u=[[0,0]]
    def _lineTo(self,p):
        self.v.append(self.cv(p));self.t.append([0,0]);self.u.append([0,0])
    def _curveToOne(self,a,b,c):
        x,y,z=map(self.cv,(a,b,c))
        self.u[-1]=sub(x,self.v[-1]);self.v.append(z);self.t.append(sub(y,z));self.u.append([0,0])
    def _closePath(self):
        if self.v[-1]==self.v[0]:
            self.t[0]=self.t[-1];self.t.pop();self.v.pop();self.u.pop()
        if len(self.v)>=3:self.paths.append([self.v,self.t,self.u])
    _endPath=_closePath
def build(chars):
    fp=root/'Fonts/ShipporiMincho-Regular.ttf'
    family=TTFont(fp);gs=family.getGlyphSet();em=family['head'].unitsPerEm
    cmap=family.getBestCmap()
    out={}
    for c in sorted(set(chars)):
        if ord(c) not in cmap:continue
        glyph=gs[cmap[ord(c)]]
        g=Out(gs,glyph.width,em);glyph.draw(g)
        out[c]=[round(glyph.width*1000/em,2),g.paths]
    return out
if __name__=='__main__':
    for k,v in build('神交逃ぱ。小羊').items():
        print(k,v[0],len(v[1]), [tuple([min(z) for z in zip(*g[0])]+[max(z)for z in zip(*g[0])])for g in v[1]][:12])

