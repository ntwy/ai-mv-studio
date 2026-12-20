#target aftereffects
// POSTMARK | Open a shot in the full film or in its chapter.
// All times and fields are zero-based at 60 fps. No edits, network or disk I/O.
(function locatePostmark(){
    var name="POSTMARK    ／    镜头定位",p=app.project,master=null,i,layer;
    var book=[
        [0,958,"宛先",[[83,"第一行字"],[405,"低头读信"],[684,"机械翻牌"]]],
        [958,2065,"投函",[[1009,"鞋跟破水"],[1025,"前掌接触"],[1097,"第二次落脚"],[1117,"背影"],[1199,"对焦投递口"],[1246,"手环"],[1550,"信封的台阶"]]],
        [2065,2951,"子羊",[[2220,"邮票上的羊"],[2680,"黑色的满月"]]],
        [2951,3838,"旋转剧场",[[3260,"眼睛"],[3313,"竖杆"],[3349,"眨眼"],[3795,"转盘收拢"]]],
        [3838,4725,"满月",[[4451,"瞳孔里的月亮"],[4724,"坠落前一帧"]]],
        [4725,5610,"失重",[[4946,"收信人"],[5166,"指尖还在纸上"],[5167,"信脱手"],[5172,"手追上去"],[5191,"伸到最远"],[5333,"剪影"]]],
        [5610,6497,"退回",[[6108,"拒收"],[6387,"投递口"]]],
        [6497,7382,"红印",[[6758,"红印与字"],[7381,"回环前一帧"]]],
        [7382,8269,"轮回",[[7465,"三叶结开场"],[8137,"俯视轨道"]]],
        [8269,9154,"掌心",[[8403,"掌心里的羊"],[8468,"绕过投影面"],[8544,"狼"],[8712,"无影灯"],[9043,"被光刺痛"]]],
        [9154,10040,"平行",[[9181,"铜钉"],[9244,"簧片和光"],[9597,"穿过针孔"],[9799,"双螺旋"]]],
        [10040,10926,"夜间飞行",[[10162,"车头的信号"],[10521,"列车井"],[10898,"迎面驶来"]]],
        [10926,11814,"查无此人",[[10952,"纸上的地址"],[11092,"齿轮与「先」"],[11433,"退件章"],[11757,"退回手中"]]],
        [11814,12699,"薄冰",[[11935,"镜前"],[12005,"第一声钟"],[12256,"眼睑"],[12447,"破碎前一帧"],[12448,"窗碎"],[12477,"碎片散开"],[12524,"碎片落向空座"]]],
        [12699,13586,"回信",[[12723,"泪珠折射"],[12742,"接触纸面"],[12803,"写下「神」"],[12890,"谁来保护神明"],[13005,"回信"],[13141,"写下「逃」"],[13217,"落款"],[13319,"起折"],[13502,"机翼"]]],
        [13586,14471,"废线",[[13692,"夜车下方"],[13917,"飞进纸云"],[14167,"光环"],[14219,"天空只有一枚邮票大"],[14235,"飞行底片尾帧"],[14249,"午夜"],[14347,"宛先不明"]]],
        [14471,15546,"终点",[[14563,"抬眼"],[14663,"信号映入瞳孔"],[14692,"同一个座位"],[14802,"片名"],[15105,"最后一声钟前"],[15106,"光环碎裂"],[15138,"低头"],[15392,"停驶"],[15545,"最后一帧"]]]
    ];
    function two(n){return (n<10?"0":"")+n;}
    function tc(n){return two(Math.floor(n/3600))+":"+two(Math.floor(n/60)%60)+":"+two(n%60);}
    function findMaster(){
        if(!p)throw Error("请先打开 PMStudy.aep 或整片复建工程。");
        var i,v,q=null;
        for(i=1;i<=p.numItems;i++){
            v=p.item(i);
            if(!(v instanceof CompItem)||v.name.indexOf("POSTMARK")!==0||
                v.name.indexOf("夜行郵便日誌")<0||v.name.indexOf("Study mix")<0||
                Math.round(v.duration*60)!==15546||Math.abs(v.frameRate-60)>.00001)continue;
            if(p.activeItem===v)return v;
            if(q)throw Error("发现多条总合成。选中要定位的总合成再打开定位器。");
            q=v;
        }
        if(!q)throw Error("找不到 60 fps 的 17 章总合成。请打开完整的正片工程。");
        return q;
    }
    function section(f){
        if(f!==Math.floor(f)||f<0||f>=15546)throw Error("总帧号范围为 0 到 15545。");
        for(var i=0;i<book.length;i++)if(f<book[i][1])return i;
        throw Error("帧号超出了全片范围。");
    }
    function getChapter(n){
        var row=book[n],i,x,l;
        for(i=1;i<=master.numLayers;i++){
            l=master.layer(i);
            if(l.name.substr(0,2)!==two(n+1)||Math.round(l.inPoint*60)!==row[0]||
               Math.round(l.outPoint*60)!==row[1]||Math.round(l.startTime*60)!==row[0])continue;
            x=l.source;
            if(!(x instanceof CompItem)||l.timeRemapEnabled||l.stretch!==100||
                Math.round(x.duration*60)!==row[1]-row[0]||Math.abs(x.frameRate-60)>.00001)continue;
            return x;
        }
        throw Error("本章的剪辑点或图层时间已变更。请在总合成内定位。");
    }
    function resolve(f,inChapter){
        var n=section(f);
        return [inChapter?getChapter(n):master,inChapter?f-book[n][0]:f];
    }
    function seek(f,inChapter,show){
        var ref=resolve(f,inChapter),q=ref[0];
        if(show&&!q.openInViewer())throw Error("无法打开合成面板。");
        q.time=ref[1]/60;
        return ref;
    }
    function initial(){
        if(p.activeItem instanceof CompItem&&p.activeItem!==master){
            for(var j=0;j<book.length;j++){
                try{if(getChapter(j)===p.activeItem)return book[j][0]+Math.round(p.activeItem.time*60);}catch(ignore){}
            }
        }
        return Math.max(0,Math.min(15545,Math.round(master.time*60)));
    }
    function build(){
        var w=new Window("dialog",name),busy=false;
        w.orientation="column";w.alignChildren=["fill","top"];w.spacing=12;w.margins=18;
        w.add("statictext",undefined,"夜行郵便日誌     /     神様、宛先不明。                  60 fps");
        var grid=w.add("group");grid.orientation="row";grid.alignChildren=["fill","fill"];
        var ch=grid.add("listbox",undefined,[],{multiselect:false});
        ch.preferredSize=[171,365];
        for(var j=0;j<book.length;j++)ch.add("item",two(j+1)+"     "+book[j][2]);
        var lst=grid.add("listbox",undefined,[],{multiselect:false});
        lst.preferredSize=[280,365];lst.helpTip="双击打开本章合成";
        var band=w.add("group");band.add("statictext",undefined,"总帧号");
        var field=band.add("edittext",undefined,"0");field.characters=7;
        field.helpTip="在 0 到 15545 之间输入全片帧号";
        var status=band.add("statictext",undefined,"");status.preferredSize=[287,23];
        var actions=w.add("group");actions.alignment="right";
        actions.add("button",undefined,"取消",{name:"cancel"});
        var go=actions.add("button",undefined,"到总合成");
        var here=actions.add("button",undefined,"到章节合成",{name:"ok"});
        var result=null,cur=-1;
        function present(n){
            cur=n;var b=book[n],first=b[0],pts=b[3];
            lst.removeAll();
            var item=lst.add("item",tc(first)+"       章首");item._frame=first;
            for(var k=0;k<pts.length;k++){
                item=lst.add("item",tc(pts[k][0])+"       "+pts[k][1]);item._frame=pts[k][0];
            }
        }
        function set(f,typing){
            if(busy)return;
            busy=true;
            try{
                var n=section(f);
                if(!typing)field.text=String(f);
                if(cur!==n){ch.selection=n;present(n);}
                var hit=-1;
                for(var z=0;z<lst.items.length;z++)if(lst.items[z]._frame===f){hit=z;break;}
                lst.selection=hit<0?null:hit;
                status.text="总  "+tc(f)+"       本章  "+tc(f-book[n][0]);
                go.enabled=here.enabled=true;
            }finally{busy=false;}
        }
        ch.onChange=function(){if(!busy&&ch.selection)set(book[ch.selection.index][0],false);};
        lst.onChange=function(){if(!busy&&lst.selection)set(lst.selection._frame,false);};
        field.onChanging=function(){
            if(busy)return;
            if(!/^\d{1,5}$/.test(field.text)||Number(field.text)>=15546){
                status.text="请输入 0 到 15545 的整数";go.enabled=here.enabled=false;return;
            }
            set(Number(field.text),true);
        };
        function done(chap){if(!here.enabled)return;result=[Number(field.text),chap];w.close(1);}
        go.onClick=function(){done(false);};here.onClick=function(){done(true);};
        lst.onDoubleClick=function(){if(lst.selection)done(true);};
        set(initial(),false);
        return {window:w,run:function(){w.center();w.show();if(result)seek(result[0],result[1],true);},
            select:set,chapters:ch,marks:lst,manual:field,ok:here,go:go};
    }
    try{
        master=findMaster();
        build().run();
    }catch(e){alert(String(e),name);}
}());
