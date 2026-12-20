"""Optional cover project. Uses the same vector masters as the main titles."""
import argparse,sys
from pathlib import Path
import make_ae as engine
def jacket(key,manual=True):
    # Reuse the single source of composition definitions.
    return engine.save(key,[171],[],['motif','lens','type','endband','titlestill'],
          """function buildEdit(){
    var still=printStill();
    if(!MANUAL){
        try{
            var png=path(TAG+".png");
            if(!png.exists)still.saveFrameToPng(213*F,png);
        }catch(ignore){}
    }
    return still;
}""",345,manual)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('tag')
    ap.add_argument('--manual',action='store_true')
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args();engine.check=a.check;a.manual=True
    jacket(a.tag,a.manual)
