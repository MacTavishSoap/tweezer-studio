"""Offline fitting of accepted artwork. Inkscape renders, ImageMagick measures."""
import argparse, math, base64, colorsys, copy, re, shutil, sys, tempfile, subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
import visibility as vis
import studio as st
import workflow as wf
import critique
import unity
import handle
from studio import BASE, check, digest, read, save, pic, run, tag
from registered import sheet, INDEX, MODELS, LINK, INK, fit_pixel_art, box_in_window
from preflight import require
from toolchain import find

# Original page coordinates. Slots are deliberately inside each existing window.
SLOTS={
 "straight":[[596,367,390,42],[490,376,82,23],[575,369,16,14]],
 "dolphin":[[552,530,435,44],[431,538,95,25],[529,555,18,16]],
 "golden-feather":[[596,687,370,34],[431,701,127,21],[568,696,20,18]]}
TEMPLATE_SURFACES=read(BASE/"templates/surfaces.json")
ROLES=("graphic","pattern","accent","secondary")

def rgb(hexcode):
    return tuple(int(hexcode[i:i+2],16)/255 for i in (1,3,5))

def palette(path):
    # Ignore hidden RGB and downweight semi-transparent pixels.
    raw=run([find("magick"),path,"-colorspace","sRGB","-colors","24","-depth","8","-format","%c","histogram:info:"])
    bins=[]
    for n,c,a in re.findall(r"^\s*(\d+):.*?#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?\b",raw,re.M):
        opacity=int(a or "FF",16)/255
        if opacity>=0.08:
            bins.append((int(n)*opacity,"#"+c.upper()))
    check(bins,"无法提取可见色，请检查透明原画")
    bins.sort(reverse=True)
    total=sum(n for n,c in bins)
    return [(c,round(n/total,5)) for n,c in bins]

def light(c):
    return sum(k*(u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4)
               for k,u in zip((.2126,.7152,.0722),rgb(c)))

def options(bins,custom):
    h=colorsys.rgb_to_hls(*rgb(bins[0][0]))[0]
    def color(h,l,s):
        return "#"+"".join(f"{round(c*255):02X}" for c in colorsys.hls_to_rgb(h%1,l,s))
    colors=custom or [color(.105,.925,.48),color(h,.83,.23),color(h+.5 if h<.19 or h>.9 else h,.17,.29)]
    check(len(colors)==3 and all(re.fullmatch("#[A-Fa-f0-9]{6}",c) for c in colors)
          and len(set(c.upper() for c in colors))==3,"指定三个不同的 #RRGGBB 底色")
    result=[]
    for code in colors:
        y=light(code)
        near=sum(w for c,w in bins if abs(light(c)-y)<.075)
        result.append(dict(color=code.upper(),similar_lightness_pct=round(near*100,1)))
    return result

def inspect(path):
    size=pic(path)
    check(size and size[2] in (4,6),"请提供有原生透明通道的独立 PNG，不可用概念对比图")
    info=run([find("magick"),path,"-alpha","extract","-threshold","8%","-format","%[fx:mean] %@","info:"])
    parts=info.split()
    check(len(parts)==2 and 0<float(parts[0])<.995,"图层全空或没有足够的透明区，先在专业软件复核")
    m=re.fullmatch(r"(\d+)x(\d+)\+\d+\+\d+",parts[1])
    check(m and int(m[1])*int(m[2])>0,"无法量取可见图案")
    return [int(m[1]),int(m[2])]

def safe_layer(ident,role,box,turn,sha):
    check(role in ROLES and re.fullmatch("[a-z][a-z0-9-]{0,39}",ident),"角色或标识无效")
    check(isinstance(box,list) and len(box)==4 and all(type(x) in (float,int) and math.isfinite(x) for x in box)
          and min(box[2:])>0 and turn in (0,90,180,270),"试排画框或旋转角度异常")
    return dict(id=ident,role=role,box=box,turn=turn,sha256=sha)

def cluster(placed,model,hero,side,clear=0):
    # Honour real ink ratios. Do not force a distant secondary into the far end of a preset box.
    a=next(l for l in placed if l["id"]==hero)
    trail=next((l for l in placed if l!=a and l["role"]=="pattern"),None)
    others=[l for l in placed if l not in (a,trail)]
    check(len(others)<=1,"自动重排支持主图、延伸纹样和一枚配角。复杂接头请用 --layout")
    b=others[0] if others else None
    mx,my,w,h={"straight":(489,365,500,43),"dolphin":(432,530,552,44),
               "golden-feather":(555,688,397,32)}[model]
    w=min(w,handle.limit(model,clear)-mx)
    check(w>h,"尾部留位后自动重排空间不足，请使用自定义画框")
    def resize(layer,height,limit):
        if layer is None:return 0,0
        r=layer["aspect"]
        length=min(height*r,limit)
        return length,length/r
    bw,bh=resize(b,h*.53,w*.21)
    tw,th=resize(trail,h*.58,w*.36)
    gap=round(h*.48) if b else 0
    aw,ah=resize(a,h,w-bw-gap-tw)
    total=aw+tw+gap+bw
    left=mx+(w-total)*(.77 if side=="right" else .23)
    for layer,dx,width,height,baseline in ((a,0,aw,ah,.5),(trail,aw,tw,th,.8),(b,aw+tw+gap,bw,bh,.76)):
        if layer is None:continue
        x=left+(total-dx-width if side=="right" else dx)
        y=my+(h-height)*baseline
        layer["box"]=[round(k,4) for k in (x,y,width,height)]
        layer["fit_px"]=[round(width,1),round(height,1)]
        check(box_in_window(layer["box"],MODELS[model]["window"]),"重排后越界，请使用自定义画框")

def prepare(args,d):
    layers=[]
    draft={"kind":"external","theme":args.theme,"production_ready":False}
    clear=getattr(args,"tail_clear_pct",None)
    if args.layout:
        check(args.model and not (args.from_job or args.use or args.demo or args.main or args.pattern or args.accent or args.box or args.turn is not None),
              "自定义排版需指定单款，与登记任务或自动分配分开")
        recipe=read(args.layout)
        draft["theme"]=recipe["theme"]
        for item in recipe["layers"]:
            filename=item["file"]
            check(Path(filename).name==filename and filename.lower().endswith(".png"),"请把独立 PNG 放在配方同一目录")
            layers.append((item["id"],item["role"],args.layout.parent/filename,item["box"],item.get("turn",0)))
    elif args.from_job:
        check(not (args.main or args.pattern or args.accent or args.demo or args.box or args.turn is not None),
              "批次入口保留原始构图，不混入外部素材")
        j=args.from_job.resolve()
        m,b,_,_=wf.plans(j)
        check(clear is None,"登记批次沿用 brief 的镊尾留位，请勿在 compare 覆盖")
        clear=b.get("tail_clear_pct")
        selected=wf.selection(j)
        variant=next(v for v in b["variants"] if v["id"]==selected["variant"])
        draft.update(kind="recorded",theme=b["theme"],key=selected["key"],variant=selected["variant"],
                     concept_sha256=selected["concept_hash"],proposal=b["product"],proposed_base=b["surface"]["color"])
        check(not args.model or args.model==m["model"],"批次沿用锁定款型")
        args.model=m["model"]
        draft["receipts"]={}
        if m.get("workflow") in unity.UNIFIED:
            draft.update(unity=b["unity"],structure=variant["structure"],proposed_tail=b["surface"].get("tail"))
        if st.guarded(m):draft["possible_misread"]=b["translation"]["misread"]
        if wf.modern(m):
            draft["review"]=read(j/"selected-review.json")
        active=set(args.use or [l["id"] for l in variant["layers"]])
        check(active<={l["id"] for l in variant["layers"]},"未识别的素材 ID")
        for l in variant["layers"]:
            if l["id"] not in active:
                continue
            t,r=wf.receipt(j,l["id"])
            check(r["asset_sha256"] not in {*m["hashes"].values(),selected["concept_hash"]},"不能将参考或概念当作独立原画")
            draft["receipts"][l["id"]]=dict(model=r["model"],version=r["version"],seed=r["seed"],
                        prompt=t["prompt_sha256"],asset=r["asset_sha256"])
            layers.append((l["id"],l["role"],j/t["output"],l["box"],l.get("turn",0)))
        draft["omitted"]=[l["id"] for l in variant["layers"] if l["id"] not in active]
    else:
        check(not args.use,"--use 只适用于登记批次")
        if args.demo:
            check(not (args.main or args.pattern or args.accent),"内置样本不能与正式稿混用")
            args.main=BASE/"vine.png"
            draft.update(kind="demo",theme="旧花枝 · 仅验证选配流程")
        check(args.main or args.pattern,"请提供 --main 或 --pattern 独立原画")
        check(not args.box or args.model,"手工画框必须指定款型")
        for ident,role,path in [("main","graphic",args.main),("pattern","pattern",args.pattern),("accent","accent",args.accent)]:
            if path:
                layers.append((ident,role,path.resolve(),args.box if not layers else None,args.turn if not layers else None))
    check(any(r in ("graphic","pattern") for _,r,_,_,_ in layers),"不能只保留点缀或辅助层")
    check(len({i for i,*_ in layers})==len(layers),"图层 ID 不得重复")
    hero=next((i for i,r,*_ in layers if r=="graphic"),next(i for i,r,*_ in layers if r in ("graphic","pattern")))
    artdir=d/"art"
    artdir.mkdir()
    known={digest(p) for p in BASE.rglob("*.png")}
    stats={}
    hashes=set()
    for i,r,p,box,turn in layers:
        safe_layer(i,r,box if box is not None else [0,0,1,1],0 if turn is None else turn,"")
        target=artdir/(i+".png")
        shutil.copyfile(p,target)
        sha=digest(target)
        check(args.demo or sha not in known,"内置图只用于 --demo，不能冒充正式原画")
        check(sha not in hashes,"不能重复置入相同原画冒充多个独立层")
        hashes.add(sha)
        if args.from_job:
            check(sha==draft["receipts"][i]["asset"],"与登记原画不符")
        stats[i]=dict(sha256=sha,visible_px=inspect(target))
    bins=palette(artdir/(hero+".png"))
    draft.update(main=hero,assets=stats,dominant_colors=bins[:6],bases=options(bins,args.colors),
                 template=INDEX["sha256"],models={})
    draft["format"]=critique.VERSION
    if clear is not None:
        draft["tail_clear_pct"]=clear
    if args.from_job and not args.colors:
        suggested=draft["proposed_base"].upper()
        if suggested not in [o["color"] for o in draft["bases"]]:
            nearest=min(range(3),key=lambda n:abs(light(draft["bases"][n]["color"])-light(suggested)))
            codes=[o["color"] for o in draft["bases"]]
            codes[nearest]=suggested
            draft["bases"]=options(bins,codes)
    tails=getattr(args,"tails",None)
    if not tails and draft.get("proposed_tail"):
        for option in draft["bases"]:
            if option["color"]==draft["proposed_base"].upper():
                option["tail"]=draft["proposed_tail"].upper()
    if tails:
        for b,t in zip(draft["bases"],tails):
            check(re.fullmatch("#[a-fA-F0-9]{6}",t),"尾色须为 #RRGGBB")
            b["tail"]=t.upper()
    reflow=getattr(args,"reflow",None)
    if reflow:
        check(not args.layout and not args.box,"自定义画框不能同时自动重排")
        draft["reflow"]=reflow
    for model in ([args.model] if args.model else MODELS):
        stop=handle.limit(model,clear if clear is not None else 0)
        placed=[]
        for index,(i,r,p,box,turn) in enumerate(layers):
            w,h=stats[i]["visible_px"]
            rot=turn if turn is not None else (90 if h>w else 0)
            if box is None:
                slot=0 if i==hero else (2 if r=="accent" else 1)
                box=SLOTS[model][slot][:]
                if len(layers)==1 and not args.box:
                    box={"straight":[480,367,502,40],"dolphin":[432,530,554,44],
                         "golden-feather":[538,691,435,29]}[model][:]
                    # Short motifs belong on the broader local shoulder.
                    ratio=(h/w if rot%180 else w/h)
                    if ratio < 8:
                        box=SLOTS[model][0][:]
                        if model=="golden-feather":
                            box=[590,685,219,43]
                if clear and not reflow:
                    box[2]=min(box[2],stop-box[0])
                    check(box[2]>0,"尾部留位与预置画框冲突，请另用 --layout")
            check(len(box)==4 and rot in (0,90,180,270) and box[2]>0 and box[3]>0 and box_in_window(box,MODELS[model]["window"]),f"试排画框越界 {model} {i}")
            l=safe_layer(i,r,box,rot,stats[i]["sha256"])
            if rot%180:w,h=h,w
            factor=min(box[2]/w,box[3]/h)
            l["aspect"]=w/h
            l["fit_px"]=[round(w*factor,1),round(h*factor,1)]
            placed.append(l)
        if reflow:cluster(placed,model,hero,reflow,clear or 0)
        if clear is not None:
            handle.check_boxes(model,clear,placed)
        window=MODELS[model]["window"]
        span=max(x for x,y in window)-min(x for x,y in window)
        capacity=sum(l["fit_px"][0] for l in placed)
        if capacity<.34*span:
            print(model,"素材宽度合计上限约",round(capacity),"px。常规整件至少还缺",
                  math.ceil(.34*span-capacity),"px 的可见延伸，先检查相同比例的长形原画。")
        draft["models"][model]=placed
    return draft

def paint(defs,option,ident):
    color=option["color"]
    if option.get("tail",color)==color:return color
    # Pure vector ground, no artwork synthesized. Direction is left (tip) to right (tail).
    g=ET.SubElement(defs,tag("linearGradient"),{"id":ident,"x1":"0%","x2":"100%","y1":"0%","y2":"0%"})
    for offset,c in (("0%",color),("100%",option["tail"])):
        ET.SubElement(g,tag("stop"),{"offset":offset,"stop-color":c})
    return "url(#"+ident+")"

def page(d,plan,model,color):
    check(plan["template"]==INDEX["sha256"]==TEMPLATE_SURFACES["source_sha256"],"模板版本不同")
    root=sheet([model])
    option=next(b for b in plan["bases"] if b["color"]==color)
    color=paint(root.find(tag("defs")),option,"ground-fade")
    ground=ET.SubElement(root,tag("g"),{"id":"td-ground",INK+"groupmode":"layer",INK+"label":"底色 · 示意"})
    ET.SubElement(ground,tag("path"),{"d":TEMPLATE_SURFACES[model],"fill":color})
    for l in plan["models"][model]:
        i=l["id"]
        safe_layer(i,l["role"],l["box"],l["turn"],l["sha256"])
        check(box_in_window(l["box"],MODELS[model]["window"]),"超出试排区域")
        p=d/"art"/(i+".png")
        check(digest(p)==l["sha256"]==plan["assets"][i]["sha256"],"原画已变，重新比色")
        layer=ET.SubElement(root,tag("g"),{"id":"td-art-"+i,INK+"groupmode":"layer",
            INK+"label":l["role"]+" · "+i,"clip-path":"url(#td-safe)"})
        attrs=fit_pixel_art(p,l["box"],l["turn"])
        attrs[LINK]="data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode("ascii")
        attrs["id"]="source-"+i
        ET.SubElement(layer,tag("image"),attrs)
    return root

def board(d,plan):
    """Use Inkscape to lay out the same registered art, varying the substrate only."""
    row=124
    height=row*3*len(plan["models"])
    root=ET.Element(tag("svg"),{"width":"1040","height":str(height),"viewBox":f"0 0 1040 {height}"})
    defs=ET.SubElement(root,tag("defs"))
    n=0
    for model in plan["models"]:
        single=page(d,plan,model,plan["bases"][0]["color"])
        x,y,u,v=MODELS[model]["bounds"]
        center=(y+v)/2
        zone=single.find(".//"+tag("clipPath"))
        zone.set("id","safe-"+model)
        defs.append(zone)
        for option in plan["bases"]:
            prefix="row"+str(n)
            clip=ET.SubElement(defs,tag("clipPath"),{"id":prefix})
            ET.SubElement(clip,tag("rect"),{"x":"0","y":str(center-row/2),"width":"1106","height":str(row)})
            group=ET.SubElement(root,tag("g"),{"transform":f"translate(-20 {n*row+row/2-center})","clip-path":"url(#"+prefix+")"})
            for original in single.findall(tag("g")):
                g=copy.deepcopy(original)
                if g.get("id")=="td-ground":g[0].set("fill",paint(defs,option,prefix+"-fade"))
                if g.get("clip-path"):g.set("clip-path","url(#safe-"+model+")")
                g.set("id",prefix+"-"+g.get("id"))
                if g[0].get("id"):g[0].set("id",prefix+"-"+g[0].get("id"))
                group.append(g)
            n+=1
    with tempfile.TemporaryDirectory() as tmp:
        svg=Path(tmp)/"board.svg"
        st.write_svg(svg,root)
        run([find("inkscape"),svg,"--export-area-page","--export-width=2080","--export-filename="+str(d/"comparison.png")])
        def readboard(name):
            st.write_svg(svg,root)
            dest=Path(tmp)/name
            run([find("inkscape"),svg,"--export-area-page","--export-dpi=96","--export-filename="+str(dest)])
            return vis.pixels(dest,1040,height)
        raw=readboard("actual.png")
        # Export a genuine layer toggle, on the same grounds and at the same scale.
        if len(plan["assets"])>1:
            for g in root.iter(tag("g")):
                if g.get("id","").endswith("-td-art-"+plan["main"]):
                    g.set("display","none")
            st.write_svg(svg,root)
            run([find("inkscape"),svg,"--export-area-page","--export-width=2080",
                 "--export-filename="+str(d/"without-main.png")])
        for g in root.iter(tag("g")):
            if "-td-art-" in g.get("id",""):g.set("display","none")
        blank=readboard("blank.png")
        measures={}
        n=0
        for key in plan["models"]:
            _,y,_,v=MODELS[key]["bounds"]
            measures[key]={}
            for b in plan["bases"]:
                metrics=vis.scan(key,raw,1040,(20,(y+v)//2-n*row-row//2),blank,tone=True)
                measures[key][b["color"]]=metrics
                print(key,b["color"],vis.summary(metrics))
                for code in metrics["issues"]:print("  "+vis.ADVICE[code])
                n+=1
    save(d/"visibility.json",measures)
    proof=d/"without-main.png"
    evidence=dict(without_main=digest(proof) if proof.is_file() else None)
    if plan["format"]==unity.VERSION:
        evidence["small_sha256"]=wf.thumbnail(d/"comparison.png",d/"comparison.small.png")
    save(d/"choice.json",dict(**evidence,visibility=digest(d/"visibility.json"),comparison=digest(d/"comparison.png"),plan=digest(d/"fit.json"),
        model="",base="",why_model="",why_base="",graphic="",pattern="",accent="",craft="flat",
        targets=[],why_craft="",observed="",review=dict(viewer="",first_read="",connection="",
        material="",accent_decision="",decision="pending",perception=critique.perception(final=True),
        unity=unity.review_form(plan["format"]==unity.VERSION)),exception=None))

def compare(args):
    j=args.job.resolve()
    check(not j.exists(),"请指定新比较目录")
    j.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=j.parent) as temp:
        d=Path(temp)/"fit"
        d.mkdir()
        plan=prepare(args,d)
        save(d/"fit.json",plan)
        if args.from_job:
            # Local pointer only. It never enters a shared bundle.
            save(d/"source-job.local.json",dict(path=str(args.from_job.resolve())))
        board(d,plan)
        d.rename(j)
    colors=[o["color"] for o in plan["bases"]]
    for key in plan["models"]:print(MODELS[key]["name"],*colors)
    print("COMPARE_ONLY · 从上到下按款式分组，每组三底色。查看后填写 choice.json",j/"comparison.png")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("compare")
    a.add_argument("job",type=Path)
    a.add_argument("--theme",default="导入原画")
    for k in ("main","accent","pattern","layout","from-job"):
        a.add_argument("--"+k,type=Path)
    a.add_argument("--use",nargs="+")
    a.add_argument("--model",choices=list(MODELS))
    a.add_argument("--turn",type=int,choices=(0,90,180,270))
    a.add_argument("--box",type=int,nargs=4)
    a.add_argument("--colors",nargs=3)
    a.add_argument("--demo",action="store_true")
    a.add_argument("--reflow",choices=["left","right"])
    a.add_argument("--tails",nargs=3)
    a.add_argument("--tail-clear-pct",type=float,help="外部原画的圆尾留底比例，占整件全长百分数")
    for cmd in ("pack","audit"):
        p=sub.add_parser(cmd)
        p.add_argument("job",type=Path)
        p.add_argument("out",type=Path)
        if cmd=="pack":p.add_argument("--from-job",type=Path)
    args=parser.parse_args()
    env=require()
    if args.cmd=="compare":
        compare(args)
    elif args.cmd=="pack":
        pack(args.job.resolve(),args.out.resolve(),env,source=args.from_job)
    else:
        wf.audit(args.job.resolve(),args.out.resolve(),env,builder=lambda j,o,e:pack(j,o,e,replay=True))

def decision(d):
    plan=read(d/"fit.json")
    c=read(d/"choice.json")
    check(c["plan"]==digest(d/"fit.json") and c["comparison"]==digest(d/"comparison.png"),
          "试排或对比图已改，请重做 compare")
    check(c["model"] in plan["models"] and c["base"] in [o["color"] for o in plan["bases"]],
          "请先实看对比图并填写入选款型和底色")
    st.required(c,"why_model why_base graphic pattern accent why_craft observed")
    layers=plan["models"][c["model"]]
    if "tail_clear_pct" in plan:
        handle.check_boxes(c["model"],plan["tail_clear_pct"],layers)
    ids={l["id"] for l in layers}
    check(len(ids)==len(layers) and ids==set(plan["assets"]) and
          any(l["role"] in ("graphic","pattern") for l in layers),"主题层缺失或重名")
    targets=c["targets"]
    check(c["craft"] in ("flat","spot-review") and isinstance(targets,list) and
          len(targets)==len(set(targets)) and set(targets)<=ids and bool(targets)==(c["craft"]=="spot-review"),
          "工艺对象须与独立层一致，平印留空")
    if plan.get("format") in ("0.5.0",*critique.GUARDED):
        check(c.get("visibility")==digest(d/"visibility.json"),"判读数据改变，重新 compare")
        m=read(d/"visibility.json")[c["model"]][c["base"]]
        vis.enforce(m,c)
        review=c["review"]
        check(review["decision"]=="accept","需先审阅整件并明确 accept，允许全部退回")
        st.required(review,"viewer first_read connection material accent_decision")
        if plan["format"] in critique.GUARDED:
            reasons=critique.blockers(review.get("perception"),final=True,misread=plan.get("possible_misread"))
            check(not reasons,"整件需退修 "+" / ".join(reasons))
        if plan["format"] in unity.UNIFIED:
            if plan["format"]==unity.VERSION:
                small=d/"comparison.small.png"
                check(small.is_file() and digest(small)==c.get("small_sha256"),"试排缩图缺失或变动，重新 compare")
            if len(layers)>1:
                proof=d/"without-main.png"
                check(proof.is_file() and digest(proof)==c.get("without_main"),"去主层对照缺失或变动，重新 compare")
            reasons=unity.blockers(review.get("unity"),plan["format"]==unity.VERSION)
            check(not reasons,"整件需退修 "+" / ".join(reasons))
    return plan,c,layers

def check_source(d,plan,source=None):
    if plan["kind"]!="recorded":
        check(source is None,"只为登记批次指定 --from-job")
        return
    if source is None:
        pointer=d/"source-job.local.json"
        check(pointer.is_file(),"原批次缺失，请用 pack F OUT --from-job J")
        source=Path(read(pointer)["path"])
    check(source.is_dir(),"原批次已移动，请用 --from-job J 指定当前目录")
    selected=wf.selection(source)
    origin_version=read(source/"input.json").get("workflow")
    if origin_version in unity.UNIFIED:
        b=read(source/"brief.json")
        intent=next(v["structure"] for v in b["variants"] if v["id"]==selected["variant"])
        check(plan.get("format") in (origin_version,unity.VERSION) and plan.get("unity")==b["unity"]
              and plan.get("structure")==intent,"画法或构图依据变动，请重新 compare")
    check(read(source/"brief.json").get("tail_clear_pct")==plan.get("tail_clear_pct"),"镊尾留位有变，请重新 compare")
    check(selected["key"]==plan["key"] and selected["variant"]==plan["variant"]
          and selected["concept_hash"]==plan["concept_sha256"],"原批次选择不同，请重新 compare")
    if "review" in plan:
        check(read(source/"selected-review.json")==plan["review"],"审阅或反馈变动，请重新 compare")
    for ident, evidence in plan["receipts"].items():
        _, rec=wf.receipt(source,ident)
        check(rec["asset_sha256"]==evidence["asset"],"原画回执已变动，请重新 compare")

def pack(d,out,env,replay=False,source=None):
    check(not out.exists(),"请指定新交付目录")
    plan,c,layers=decision(d)
    if not replay and plan.get("format") in critique.GUARDED:
        check_source(d,plan,source)
    current=plan.get("format") in ("0.5.0",*critique.GUARDED)
    check(current or replay,"旧试排仅支持 audit，重新 compare 后才能交付")
    model=c["model"]
    root=page(d,plan,model,c["base"])
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        tmp=Path(temp)
        bundle=tmp/"bundle"
        for sub in ("art","plates","process"):
            (bundle/sub).mkdir(parents=True,exist_ok=True)
        ids=["td-ground"]
        clips={}
        inputs=[]
        for layer in layers:
            i=layer["id"]
            ident="td-art-"+i
            ids.append(ident)
            clips[i]=st.compare_clip(find("inkscape"),root,ident,tmp,96)
            check(clips[i] and clips[i]["alpha_over_1pct"]==0,"试排区裁切了原画，请缩小或移动 "+i)
            shutil.copyfile(d/"art"/(i+".png"),bundle/"art"/(i+".png"))
            inputs.append(dict(id=i,sha256=layer["sha256"]))
        stats=wf.render(root,tmp,bundle,ids,model,c["targets"],c["craft"],c["why_craft"])
        if plan.get("tail_clear_pct"):
            stop=handle.limit(model,plan["tail_clear_pct"])
            width,height=INDEX["size_px"]
            for plate in (bundle/"plates").glob("*-td-art-*.png"):
                # Include faint antialiasing missed by the 8% placement estimate.
                peak=run([find("magick"),plate,"-alpha","extract","-crop",
                          f"{width-stop}x{height}+{stop}+0","+repage","-format","%[fx:maxima]","info:"])
                check(float(peak)==0,"LOGO_CLEAR · 对位层侵入尾部，请向前移 "+plate.name)
        if current:
            ground=copy.deepcopy(root)
            for g in ground.findall(tag("g")):
                if g.get("id","").startswith("td-art-"):ground.remove(g)
            x,y,u,v=MODELS[model]["bounds"]
            wf.export(ground,tmp,tmp/"base.png",area=f"{x-12}:{y-12}:{u+12}:{v+12}")
            w,h=pic(bundle/"whole.png")[:2]
            metric=vis.scan(model,vis.pixels(bundle/"whole.png",w,h),w,(x-12,y-12),vis.pixels(tmp/"base.png",w,h),
                            tone=plan["format"] in unity.UNIFIED)
            vis.enforce(metric,c)
            save(bundle/"whole-check.json",metric)
            shutil.copyfile(d/"visibility.json",bundle/"visibility.json")
        x,y,u,v=MODELS[model]["bounds"]
        left=max(x,min(l["box"][0] for l in layers)-30)
        right=min(u+8,max(l["box"][0]+l["box"][2] for l in layers)+30)
        run([find("inkscape"),bundle/"master.svg",f"--export-area={left}:{y-6}:{right}:{v+6}",
             "--export-width=2200","--export-filename="+str(bundle/"detail.png")])
        surface=dict(color=c["base"],finish=c["craft"])
        if plan.get("tail_clear_pct"):
            surface.update(tail_clear_pct=plan["tail_clear_pct"],ground_only_from_x=stop)
        selected=next(o for o in plan["bases"] if o["color"]==c["base"])
        if "tail" in selected:surface["tail"]=selected["tail"]
        save(bundle/"layout.json",dict(origin="fit",source=plan["kind"],theme=plan["theme"],model=model,
             surface=surface,variant=dict(layers=layers,finish_on=c["targets"]),
             visible_bounds=stats,clip_checks=clips,toolchain=env["stamp"]["toolchain"],inputs=inputs))
        if plan.get("format")==unity.VERSION:
            shutil.copyfile(d/"comparison.small.png",bundle/"comparison.small.png")
        for name in ("comparison.png","fit.json","choice.json"):
            shutil.copyfile(d/name,bundle/name)
        save(bundle/"manifest.json",dict(state="REVIEW_ONLY",production_ready=False,files=wf.files(bundle)))
        bundle.rename(out)
    print("REVIEW_ONLY ·",plan["kind"],"· 请审阅整件与局部，未验证实物",out)

if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,IndexError,OSError,TypeError,ET.ParseError,subprocess.SubprocessError,StopIteration,AttributeError) as e:
        sys.exit("BLOCKED · "+str(e))
