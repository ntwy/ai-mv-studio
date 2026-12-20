"""Optional exhibition lights. Match Blender cameras to a moving drawing in Cycles.
Draws a new analytical lighting pass, leaving recorded scenes and source textures intact.
See the film on how the letter, glass, and mechanical registrations work together.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
from plates import rows
a=args()
code=a.mode
info=next(r for r in rows() if r['code']==code)
fn=ROOT/'Scene'/info['scene']
bpy.ops.wm.open_mainfile(filepath=str(fn),load_ui=False,use_scripts=False)
s=bpy.context.scene
mesh=[o for o in s.objects if o.type in ('MESH','FONT','CURVE')]
s.cycles.max_bounces=0
s.cycles.transparent_max_bounces=3
s.render.film_transparent=False
s.render.use_motion_blur=False
for o in bpy.data.cameras:o.dof.use_dof=False
world=s.world.node_tree.nodes.get('Background')
if world:
    world.inputs[0].default_value=rgb('060D23');world.inputs[1].default_value=1.
print('GROUPS',*[q.name for q in bpy.data.collections],flush=True)
print('INKS',*[m.name for m in bpy.data.materials][:24],flush=True)
colors=['6EADDB','97DAEB','A1ABCE','FFFBEA','86A9C5']
def lineShader(name,col,hi,bright,thin):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear();link=nt.links.new
    def build(what,x,y):
        n=nt.nodes.new(what);n.location=(x,y);return n
    incidence=build('ShaderNodeLayerWeight',-1000,0)
    incidence.inputs[0].default_value=.27
    wall=build('ShaderNodeMixRGB',-740,15)
    wall.inputs[1].default_value=rgb('391631' if bright else '101832')
    wall.inputs[2].default_value=rgb('C43D55' if bright else '305071')
    link(incidence.outputs['Facing'],wall.inputs[0])
    wire=build('ShaderNodeWireframe',-725,265);wire.use_pixel_size=True
    wire.inputs[0].default_value=thin
    ray=build('ShaderNodeCameraData',-720,520)
    depth=build('ShaderNodeMapRange',-462,493)
    depth.clamp=True;depth.inputs[1].default_value=1.1
    depth.inputs[2].default_value={'Anamorph':52,'Archive':27,'Clock':40,'Cylinder':52,'Knot':63,'WorksR':137,'Glass':12,'Walk':13,'FirstStep':9}.get(code,52)
    depth.inputs[3].default_value=1.;depth.inputs[4].default_value=.83 if code=='Anamorph' else .38 if code!='WorksR' else .201
    link(ray.outputs['View Distance'],depth.inputs[0])
    tex=build('ShaderNodeMixRGB',-436,13)
    link(wire.outputs[0],tex.inputs[0]);link(wall.outputs[0],tex.inputs[1])
    tex.inputs[2].default_value=rgb(hi if bright else col)
    ed=build('ShaderNodeEmission',-190,10)
    link(tex.outputs[0],ed.inputs[0]);link(depth.outputs[0],ed.inputs[1])
    if code=='FirstStep' and bright:
        # Fine topology fills an entire pixel in the long end of the dolly.
        gauge=build('ShaderNodeMapRange',-980,552)
        gauge.clamp=True
        for j,val in enumerate([.127,3.2,.612,.278]):gauge.inputs[j+1].default_value=val
        link(ray.outputs['View Distance'],gauge.inputs[0])
        link(gauge.outputs[0],wire.inputs[0])
    if name=='Surface level':
        # Show upward and downward changes of the actual displaced water surface.
        geo=build('ShaderNodeNewGeometry',-1010,-361)
        split=build('ShaderNodeSeparateXYZ',-787,-360);link(geo.outputs['Position'],split.inputs['Vector'])
        lev=build('ShaderNodeMapRange',-572,-416)
        for j,val in enumerate([-.00072,.00206,0.,1.]):lev.inputs[j+1].default_value=val
        link(split.outputs['Z'],lev.inputs[0])
        ink=build('ShaderNodeValToRGB',-283,-308);link(lev.outputs[0],ink.inputs[0])
        pal=ink.color_ramp;pal.elements[0].color=rgb('033E92');pal.elements[1].color=rgb('DDFFFF')
        for f,hue in [(.23,'135B91'),(.441,'0C1D3C'),(.56,'0C1D3C'),(.777,'22B7CF')]:
            pal.elements.new(f).color=rgb(hue)
        link(ink.outputs[0],tex.inputs[1])
        wire.inputs[0].default_value=.249
        tex.inputs[2].default_value=rgb('205376')
    out=build('ShaderNodeOutputMaterial',90,10);link(ed.outputs[0],out.inputs[0])
    return m
thin=.63 if code=='Anamorph' else .63 if code=='WorksR' else .81
pencils=[lineShader('Contour %02d'%k,t,'FF8871',False,thin)for k,t in enumerate(colors)]
red=lineShader('Subject','F48263','FFD1A8',True,1.19)
def hero(o):
    st=' '.join([o.name]+[c.name for c in o.users_collection]).lower()
    tests={'Anamorph':['none found'],'Archive':['one return'],'Clock':['the addressee'],'Cylinder':['the comb'],'Knot':['post office','courier','headlight','chief','service','signal','strips of light'],'WorksR':['her letter','one plane','pilot','the letter','our plane','hero','single letter'],'Glass':['tear','crack fronts'],'Walk':['hair'],'FirstStep':['penny','cherry leather','wool knit','contact waves','condensation','nineteen pleats','curl and lag','last circle','part and crown','sailor collar']}
    return any(label in st for label in tests.get(code,[]))
water=lineShader('Surface level','205376','8EFFFF',False,.23) if code=='FirstStep' else None
seen=set()
for i,o in enumerate(mesh):
    if code=='FirstStep' and o.name.startswith('Contact umbra'):
        o.hide_render=True
        continue
    if not o.data or o.data in seen or not hasattr(o.data,'materials'):continue
    seen.add(o.data)
    # Replace slots in place, leaving geometry-node face indices intact.
    if not o.data.materials:o.data.materials.append(pencils[i%len(colors)])
    if water and o.name.startswith('Contact waves'):
        for j in range(len(o.data.materials)):o.data.materials[j]=water
        continue
    for j,material in enumerate(o.data.materials):
        o.data.materials[j]=red if hero(o) else pencils[(j+i)%len(colors)]
    for j,slot in enumerate(o.material_slots):
        if slot.link=='OBJECT':slot.material=red if hero(o) else pencils[(i+j)%len(colors)]
# The silhouette of the paper cloud is preserved on the existing orthographic camera.
a.keep=True;a.file=''
render(s,a)
