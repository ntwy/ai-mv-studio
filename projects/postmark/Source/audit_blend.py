"""Open saved scenes with auto-execution disabled and verify their dependencies.
Run only in Blender background mode. Writes a compact scene inventory to Review/.
"""
from pathlib import Path
import sys, json, bpy
if not bpy.app.background:raise RuntimeError('This checker opens projects. Use Blender --background --factory-startup --disable-autoexec.')
root=Path(__file__).resolve().parents[1]
report=root/'Review';report.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=[]
for path in sorted((root/'Scene').glob('*.blend')):
    if args and path.name not in args:continue
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assets=[]
    for im in list(bpy.data.images)+list(bpy.data.fonts):
        if im.filepath and im.filepath!='<builtin>':
            assets.append(dict(name=Path(im.filepath).name,packed=im.packed_file is not None))
    unlinked=[m for m in assets if not m['packed']]
    clips=[]
    for o in scene.timeline_markers:
        if o.camera:clips.append((o.frame,o.camera.name))
    valid=not unlinked and scene.camera and scene.render.fps==60 and scene.render.fps_base==1. and not bpy.data.libraries
    assert scene.frame_start<=scene.frame_end
    probes=sorted(set([scene.frame_start,(scene.frame_start+scene.frame_end)//2,scene.frame_end]+[i for i,c in clips]))
    for t in probes:
        scene.frame_set(t)
        assert scene.camera and scene.camera.type=='CAMERA' and scene.camera.data.lens>0
    entry=dict(file=path.name,start=scene.frame_start,end=scene.frame_end+1,items=len(scene.objects),
        frameRate=scene.render.fps/scene.render.fps_base,scene=scene.name,alpha=scene.render.film_transparent,clips=sorted(clips),
        assets=assets,verified=bool(valid))
    out.append(entry)
    print('SCENE',path.name,len(scene.objects),len(clips),len(assets),bool(valid),unlinked,flush=True)
assert out
dst=report/('Selected_Scenes.json' if args else 'Scene_Index.json')
dst.write_text(json.dumps(out,indent=1,ensure_ascii=False),'utf8')
print('TOTAL',len(out),'scenes',sum(r['items'] for r in out),'objects',sum(len(r['clips']) for r in out),'bindings')
if not all(r['verified']for r in out):raise RuntimeError('Unresolved dependency')
