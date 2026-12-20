#target aftereffects
// For an existing POSTMARK project. Keep next to PMStudy, PMCoverStudy and PMInsideStudy.
// Shift to the new root only if the imported source is currently missing.
// No project save, no network. One undo group contains all replacements.
(function relinkPostmark(){
    var home=new File($.fileName).parent;
    var title="POSTMARK";
    function belongs(item){
        var p=item.parentFolder;
        while(p&&p!==app.project.rootFolder){
            if(p.name.indexOf("POSTMARK")===0&&p.name.indexOf("夜行郵便日誌")>=0)return true;
            p=p.parentFolder;
        }
        return false;
    }
    if(!app.project){alert("请先打开本片工程。",title);return;}
    var seen=0,done=0,missing=[],failed=[],list=[],i,k,it,f,rel,name;
    var pattern=/^(?:XRay0[1-7]\.mp4|P\d{2,3}_[A-Za-z0-9_]+\.png|\d\d_[A-Za-z0-9_]+\.(?:mov|mp4)|Monitor_44100\.wav)$/i;
    for(i=1;i<=app.project.numItems;i++){
        it=app.project.item(i);
        if(!(it instanceof FootageItem)||!belongs(it))continue;
        var original=it.file;
        if(!original&&it.footageMissing&&it.mainSource&&it.mainSource.missingFootagePath){
            original=new File(it.mainSource.missingFootagePath);
        }
        if(!original&&!it.footageMissing)continue;
        name=original?File.decode(original.name):it.name;
        if(!pattern.test(name))continue;
        seen++;
        if(!it.footageMissing&&original&&original.exists)continue;
        rel=(/\.png$/i.test(name)?"Art/":(/\.wav$/i.test(name)?"Audio/":"Pass/"))+name;
        f=new File(home.fsName+"/"+rel);
        if(!f.exists)missing.push(rel);
        else list.push([it,f,name]);
    }
    if(!seen){alert("没有识别到本片素材。请先打开正片、拆解或封面工程。",title);return;}
    if(list.length){
        app.beginUndoGroup("POSTMARK    重新连接丢失的本片素材");
        try{
            for(i=0;i<list.length;i++){
                k=list[i];it=k[0];name=k[2];
                try{
                    it.replace(k[1]);
                    if(/\.(mp4|mov)$/i.test(name)&&Math.abs(it.frameRate-60)>.001)it.mainSource.conformFrameRate=60;
                    if(!/\.wav$/i.test(name)&&it.mainSource.hasAlpha)it.mainSource.alphaMode=AlphaMode.STRAIGHT;
                    if(it.footageMissing)failed.push(name);
                    else done++;
                }catch(e){failed.push(name+"  "+String(e));}
            }
        }finally{app.endUndoGroup();}
    }
    var msg="识别 "+seen+" 项素材，已重新连接 "+done+" 项。";
    if(missing.length||failed.length){
        msg+="\r未找到或导入失败 "+(missing.length+failed.length)+" 项。\r"+missing.concat(failed).slice(0,12).join("\r");
    }else if(done){msg+="\r请检查主合成后另存工程。";}
    else msg+="\r当前文件都在线，无需重新连接。";
    alert(msg,title);
}());
