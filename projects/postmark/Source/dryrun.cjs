// Sanity check for a generated POSTMARK file in a clean mock project.
// Checks the control flow, timing tables, footage references and outline coverage.
// Never a substitute for the Adobe composite or renderer. Use on your own scripts.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const kit=path.resolve(__dirname,'..');
const script=path.resolve(process.argv[2]);
let body=fs.readFileSync(script,'utf8').split(/\r?\n/).slice(1).join('\n');
const D=JSON.parse(body.split(' D=')[1].split(', G=D.glyph')[0]);
const lookup=Object.fromEntries(Object.entries(D.files).map(([k,v])=>[v,k]));
let list=[],media=[],warnings=[],count=0,total=0;
class Entry {
 constructor(name){this.name=name;this.matchName=name;this.keys=new Map;this.inner={};this.value=name==='ADBE Scale'?[100,100]:undefined}
 property(k){return this.inner[k]??=new Entry(k)}
 addProperty(k){return new Entry(k)}
 canAddProperty(){return true}
 setValue(v){if(v===undefined)throw Error('undefined '+this.name);this.value=v}
 setValueAtTime(t,v){if(!Number.isFinite(t)||v===undefined)throw Error('bad value '+this.name);this.keys.set(t,v);this.value=v;count++}
 setValuesAtTimes(t,v){
   if(t.length!==v.length||!t.length||!t.every(Number.isFinite))throw Error('bad keys '+this.name)
   count+=t.length;this.value=v[0]
 }
 get numKeys(){return this.keys.size}
 keyTime(n){return [...this.keys.keys()].sort((a,b)=>a-b)[n-1]}
 keyValue(n){return this.keys.get(this.keyTime(n))}
 setValueAtKey(n,x){this.keys.set(this.keyTime(n),x)}
 removeKey(n){this.keys.delete(this.keyTime(n))}
 nearestKeyIndex(t){return [...this.keys.keys()].sort((a,b)=>a-b).map(v=>Math.abs(t-v)).reduce((p,c,i)=>c<p[0]?[c,i+1]:p,[Infinity,0])[1]}
}
class Film extends Entry {
 constructor(name,width,height,duration){
   super(name);this.width=width;this.height=height;this.duration=duration;this.markerProperty=new Entry('markers');this.entries=[];
   list.push(this);this.layers={
      add:it=>new Shot(this,it),addShape:()=>new Shot(this,{},'ADBE Vector Layer'),addNull:t=>new Shot(this,{duration:t,width:100,height:100}),
      addCamera:(name,p)=>new Shot(this,{name,width,height,duration})};
   this.comment='';
 }
 layer(k){return typeof k==='number'?this.entries[k-1]:this.entries.find(f=>f.name===k)}
 openInViewer(){}
 saveFrameToPng(t,file){console.log('print request',file.name)}
}
class Shot extends Entry {
 constructor(comp,source,match='AV'){
   super(source.name);this.matchName=match;this.host=comp;this.source=source
   this.startTime=this.inPoint=0;this.outPoint=source.duration||comp.duration;this.hasAudio=!!source.hasAudio;this.width=source.width;this.height=source.height;this.enabled=true;
   comp.entries.unshift(this);total++
 }
 moveBefore(){} moveAfter(){} setParentWithJump(){} setTrackMatte(){}
 duplicate(){let n=new Shot(this.host,this.source,this.matchName);n.inPoint=this.inPoint;n.outPoint=this.outPoint;n.startTime=this.startTime;return n}
}
class File{
 constructor(s){this.fsName=path.resolve(s);this.parent={fsName:kit};this.name=path.relative(kit,s).replaceAll('\\','/');
 this.exists=Object.hasOwn(lookup,this.name)||(/^(PM[A-Za-z0-9_]+)\.(mp4|aep|png)$/i.test(this.name)?false:fs.existsSync(s))}
}
function importFile({file}){
 const id=lookup[file.name];if(!id)throw Error('Unknown footage '+file.name);
 const f={name:file.name,width:1920,height:1080,hasAudio:id==='Sound',frameRate:60,duration:id==='Sound'?259.088:D.lengths[id]?D.lengths[id]/60:0,mainSource:{}};
 if(file.name.endsWith('.png')){
  const data=fs.readFileSync(file.fsName);f.width=data.readUInt32BE(16);f.height=data.readUInt32BE(20);
 }
 media.push(f);return f
}
let saved=false,queue=[];
const project={
 file:null,numItems:0,renderQueue:{numItems:0,items:{add(c){queue.push(c);return {outputModule:()=>({templates:['H.264 40 Mbps'],applyTemplate(){}})}}}},
 items:{addFolder(name){if(name.startsWith("AE ERROR"))throw Error(name);return {name}},addComp:(n,w,h,z,d)=>new Film(n,w,h,d)},importFile,save(){saved=true}};
const env={app:{project,beginSuppressDialogs(){},endSuppressDialogs(){},beginUndoGroup(){},endUndoGroup(){}},
 $:{fileName:script},Shape:class Shape{},File,ImportOptions:class {constructor(f){this.file=f}},MarkerValue:class {constructor(s){this.name=s}},alert(s){throw Error(s)}};
for(let s of ['AlphaMode','ImportAsType','MaskMode','BlendingMode','TrackMatteType'])env[s]=new Proxy({},{get:(a,b)=>String(b)});
body=body.replace(/catch\(err\)\{\s*var diagnosis=/,"catch(err){throw err; var diagnosis=");
try{vm.runInNewContext(body,env,{filename:script,timeout:40000})}
catch(e){console.error(e.stack.split('\n').map(x=>x.slice(0,162)).join('\n'));process.exit(1)}
if(!saved||queue.length<1)throw Error('Incomplete');
for(let q of list)for(let l of q.entries)if(!(l.inPoint<l.outPoint))throw Error('duration '+q.name+' '+l.name);
if(process.argv.includes('--layers')) {
  console.log(JSON.stringify(list.map(q=>[q.name,q.entries.map(l=>l.name)]),null,2));
} else console.log('PASS',D.id,queue[0].name,D.frames,'frames',list.length,'comps',total,'layers',media.length,'media',count,'keys');
