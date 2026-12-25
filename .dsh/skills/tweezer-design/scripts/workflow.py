"""DSH handoff. No network, no painting, no fallback rasterizer."""
import argparse, datetime, hashlib, json, re, shutil, sys, subprocess, tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
import studio as st
import art
import handle
import critique
import unity
from studio import modern
from studio import BASE, read, save, check, digest, required, pic, tag, run
from registered import MODELS,INDEX,INK
from toolchain import find
from preflight import require

def hash_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def start(args):
    args.template=None
    st.start(args)
    j=args.job
    manifest=read(j/"input.json")
    manifest["workflow"]=critique.VERSION
    save(j/"input.json",manifest)
    b=read(j/"brief.json")
    b["unity"]=unity.blank(unity.SHARED)
    b["tail_clear_pct"]=handle.DEFAULT_CLEAR
    b["art"]=art.empty()
    b["translation"]=critique.blank()
    b["profile"]=read(BASE/"profile.json")
    b["surface"]=dict(color="",balance="",silhouette="",detail="",omit="",finish="flat",appearance="")
    b["surface"]["tail"]=None
    for v in b["variants"]:
        v["structure"]=unity.blank(unity.LAYOUT + unity.SCALE)
        v["layers"][0]["join"]=""
        v["single_art_reason"]=""
        for l in v["layers"]:
            l.update(art.layer_fields(),binding="")
        v["finish_on"]=[]
    save(j/"brief.json",b)

def validate(j):
    m,b=st.checked(j)
    check(m["mode"]=="registered","本流程仅处理三款像素模板")
    check("surface" in b and "profile" in b,"旧版仅试排。用 workflow.py new 新建整件任务")
    s=b["surface"]
    required(s,"color balance silhouette detail omit finish")
    check(re.fullmatch(r"#[0-9a-fA-F]{6}",s["color"]),"底色需 #RRGGBB")
    check(s["finish"] in ("flat","spot-review"),"当前支持 flat 或 spot-review")
    profile=b["profile"]
    check(set(profile)==set(read(BASE/"profile.json")),"只允许 profile.json 的公开字段，密钥留在 DSH")
    required(profile,"planner renderer provider")
    for k,v in profile.items():
        if k in ("alpha_output","image_input","send_refs"):
            check(type(v)==bool or (v is None and k!="send_refs"),"能力应为布尔值或 null")
        elif k=="seed":
            check(v is None or type(v)==int,"seed 应为整数或 null")
        else:
            check(v is None or (isinstance(v,str) and len(v)<=120 and not re.search(r"https?://|sk-|bearer |[?=&]",v,re.I)), "只填公开别名和参数")
    check(not profile["send_refs"] or profile["image_input"] is True,"未确认图像输入能力，禁止附图")
    for v in b["variants"]:
        layers=v["layers"]
        check(art.valid_roles(v),"需主图或主纹样，省去辅助素材须写 single_art_reason")
        for layer in layers:
            required(layer,"join")
        spots=v["finish_on"]
        check(isinstance(spots,list) and len(spots)==len(set(spots)) and set(spots)<={l["id"] for l in layers}
              and bool(spots)==(s["finish"]=="spot-review"),"工艺对象必须匹配本案独立层，平印填 []")
    return m,b

def preview(j):
    m,b=validate(j)
    out=j/"plans"/st.jobkey(j)
    if modern(m):
        report=dict(stage="PREVIEW_ONLY",generation_calls=0,route=art.chosen(b)["id"],
                    layers=art.validate(b,m["references"],st.whole(m),st.guarded(m)))
        existing=out/"layers-preview.json"
        if existing.exists():
            check(read(existing)==report,"原始编译结果与新程序不同，另开版本")
        save(existing,report)
        save(out/"directions.json",art.explore(b,m["references"]))
        print("PREVIEW_ONLY",existing)
    tasks=st.plan(j)
    if st.guarded(m):
        for task in tasks:
            path=out/"precheck"/(task["variant"]+".json")
            scan=critique.forecast(b,task,report["layers"],out.name)
            if not path.exists():
                form=dict(inspection=scan,reviewer="",reads_as="",evidence="",why_safe="",decision="pending")
                if "unity" in scan:form["challenge"]=unity.blank(("alternative","contact"))
                if m["workflow"]==unity.VERSION:form["challenge"]["at_risk"]=""
                save(path,form)
            else:
                check(read(path).get("inspection")==scan,"预审内容与编译不符，请另开批次")
            print("PRECHECK",path,"需复核同现线索",scan["warnings"])
    print("PLAN_ONLY · 未调用生图工具")

def plans(j):
    m,b=validate(j)
    key=st.jobkey(j)
    d=j/"plans"/key
    tasks=st.plan(j,write=False)
    expected=dict(key=key,mode=m["mode"],target=b["profile"]["renderer"],tasks=tasks)
    check(read(d/"concepts.json")==expected and read(d/"brief.json")==b,"提示词或 brief 发生变化，请重新 plan")
    if modern(m):
        view=read(d/"layers-preview.json")
        check(view["layers"]==art.validate(b,m["references"],st.whole(m),st.guarded(m)),"分层预览已变动，请另开版本")
    return m,b,d,tasks

def layout_reference(j,name):
    model=MODELS[read(j/"input.json")["model"]]
    variant=next(v for v in read(j/"brief.json")["variants"] if v["id"]==name)
    return critique.axis_reference(model,variant)

def thumbnail(source,dest):
    """Review aid only. Never crop or alter the returned original."""
    dest.parent.mkdir(parents=True,exist_ok=True)
    run([find("magick"),source,"-background","white","-alpha","remove","-alpha","off",
         "-thumbnail","520x","-strip","-define","png:exclude-chunks=date,time",dest])
    check(pic(dest) and pic(dest)[0]==520,"缩图导出异常")
    return digest(dest)

def review(j,name,approve=False):
    task,rec=receipt(j,name)
    folder=j/"plans"/st.jobkey(j)/"reviews"
    path=folder/(name+".json")
    check(path.is_file(),"请填写该概念的审美评审 "+str(path))
    form=read(path)
    result=art.grade(form,task,rec)
    if st.guarded(read(j/"input.json")):
        check(form.get("layout_reference")==layout_reference(j,name),"原模板对照被改动")
        version=read(j/"input.json")["workflow"]
        if version==unity.VERSION:
            small=folder/(name+".small.png")
            check(small.is_file() and digest(small)==rec.get("small_sha256"),"概念缩图缺失或变动，核对原始审图记录")
        result=critique.verdict(result,form,critique.feedback(folder,task,rec),
                                read(j/"brief.json")["translation"]["misread"],
                                require_unity=version in unity.UNIFIED,scale=version==unity.VERSION)
    if approve:
        check(result["decision"]=="accept","审美未通过，不能选择或分层。允许全部退回 "+" / ".join(result.get("blockers",[])))
    return result

def selection(j):
    data=read(j/"selection.json")
    check(data==st.choose(j,data["variant"],data["reason"],write=False),"入选概念或任务被修改，请重新校验")
    if modern(read(j/"input.json")):
        key=review(j,data["variant"],True)
        check(key==read(j/"selected-review.json"),"已选评审发生变化，重新确认入选")
    return data

def task_info(j,name):
    m,b,d,tasks=plans(j)
    profile=b["profile"]
    check(profile["provider"]!="unverified" and profile["planner"]!="dsh-current","请核对 DSH 实际工具和规划模型，填写公开别名后重跑 plan")
    check(profile["alpha_output"] is True,"透明输出未验证，停止请求。先确认模型能力或另行安排专业蒙版处理")
    if name in "ABC" and len(name)==1:
        task=next(t for t in tasks if t["variant"]==name)
        refs=m["references"] if profile["send_refs"] else []
        stage="concept"
    else:
        data=selection(j)
        receipt(j,data["variant"])
        task=next((t for t in data["tasks"] if t["id"]==name),None)
        check(task,"请选择 selection.json 中的素材 ID")
        refs=[task["reference"]] if profile["send_refs"] and task["reference"] else []
        stage="layer"
    data=dict(id=name,stage=stage,profile=profile,output=task["output"],prompt=task["prompt"],
              prompt_sha256=hash_text(task["prompt"]),attached={r:digest(j/r) for r in refs},
              template=m["source_sha256"],brief=digest(j/"brief.json"),key=st.jobkey(j))
    if stage=="concept" and st.guarded(m):
        path=d/"precheck"/(name+".json")
        layers=read(d/"layers-preview.json")["layers"]
        critique.precheck(read(path),critique.forecast(b,task,layers,d.name))
        data["precheck_sha256"]=digest(path)
    return data,d/"requests"/(Path(task["output"]).stem+".json")

def ticket(j,name):
    data,path=task_info(j,name)
    check(not (j/data["output"]).exists(),"已存在返回文件，禁止重复计费或覆盖，请用 record 核实")
    check(not path.exists(),"已有未结请求，请先核实工具调用记录，严禁自动重发")
    save(path,data)
    print("PENDING · 只写任务，未调用模型",path)

def receipt(j,name,args=None):
    task,t=task_info(j,name)
    check(read(t)==task,"请求内容已变化")
    p=j/task["output"]
    info=pic(p)
    check(info,"模型需返回 PNG")
    if task["stage"]=="layer":
        check(info[2] in (4,6),"分层素材需原生透明通道")
    path=t.with_suffix(".receipt.json")
    if args:
        check(not path.exists(),"已登记，请另开版本")
        check(args.actual==task["profile"]["renderer"],"实用模型与请求不同，禁止静默换模型")
        check(not args.version or not re.search(r'https?://|[?=&]|sk-|bearer ',args.version,re.I),"仅填模型版本")
        configured=task["profile"]["version"]
        check(configured is None or configured==args.version,"模型版本和配置不符")
        seed=task["profile"]["seed"]
        check(seed is None or args.seed==seed,"返回 seed 未核实或发生变化，禁止声称已复现")
        extra={}
        if task["stage"]=="concept" and read(j/"input.json")["workflow"]==unity.VERSION:
            extra["small_sha256"]=thumbnail(p,t.parent.parent/"reviews"/(name+".small.png"))
        save(path,dict(**extra,model=args.actual,version=args.version,seed=args.seed,
            revised_prompt_sha256=digest(args.revised) if args.revised else None,
            requested_sha256=digest(t),asset_sha256=digest(p),
            recorded_at=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        print("RECORDED",path)
    rec=read(path)
    check(rec["requested_sha256"]==digest(t) and rec["asset_sha256"]==digest(p)
          and rec["model"]==task["profile"]["renderer"],"返回素材或请求已变化，保留原版，另开批次")
    if args and task["stage"]=="concept" and modern(read(j/"input.json")):
        target=t.parent.parent/"reviews"/(name+".json")
        form=art.form(task,rec)
        if st.guarded(read(j/"input.json")):
            form["layout_reference"]=layout_reference(j,name)
            form["perception"]=critique.perception()
            version=read(j/"input.json")["workflow"]
            if version in unity.UNIFIED:form["unity"]=unity.review_form(version==unity.VERSION)
            if version==unity.VERSION:print("SMALL_VIEW",target.with_suffix(".small.png"))
        save(target,form)
        print("REVIEW_REQUIRED",target)
    return task,rec

def export(root,tmp,out,layer=None,area=None):
    svg=tmp/"page.svg"
    st.write_svg(svg,root)
    args=[find("inkscape"),svg,"--export-filename="+str(out),"--export-dpi=96"]
    args+=["--export-area="+area] if area else ["--export-area-page"]
    if layer:
        args+=["--export-id="+layer,"--export-id-only"]
    run(args)
    check(pic(out),"Inkscape 导出失败")

def files(folder):
    return {p.relative_to(folder).as_posix():digest(p) for p in sorted(folder.rglob("*"))
            if p.is_file() and p!=folder/"manifest.json"}

def render(root,tmp,bundle,ids,model,targets,finish,note):
    st.write_svg(bundle/"master.svg",root)
    objects=run([find("inkscape"),bundle/"master.svg","--query-all"])
    check(all(i+"," in objects for i in ids),"复开缺层")
    x,y,u,v=MODELS[model]["bounds"]
    export(root,tmp,bundle/"whole.png",area=f"{x-12}:{y-12}:{u+12}:{v+12}")
    stats={}
    for index,ident in enumerate(ids):
        path=bundle/"plates"/f"{index:02d}-{ident}.png"
        export(root,tmp,path,layer=ident)
        check(list(pic(path)[:2])==INDEX["size_px"],"分层画布不齐")
        metric=run([find("magick"),path,"-alpha","extract","-threshold","8%","-format","%[fx:mean] %@","info:"])
        check(float(metric.split()[0])>0,"导出层全空 "+ident)
        stats[ident]=metric.split()[-1]
        if ident.startswith("td-art-") and ident.removeprefix("td-art-") in targets:
            shutil.copyfile(path,bundle/"process"/("target-"+ident+".png"))
    save(bundle/"process"/"intent.json",dict(note=note,finish=finish,
         targets=targets,warning="对象位置供沟通。非滴胶版、专色版或打样依据。"))
    return stats

def pack(j,out,env):
    m,b,_,_=plans(j)
    check(not st.whole(m),"新任务先用 finish.py compare F --from-job J 审整件，再用 finish.py pack F OUT")
    sel=selection(j)
    variant=next(v for v in b["variants"] if v["id"]==sel["variant"])
    inputs=[receipt(j,k) for k in [sel["variant"]]+[t["id"] for t in sel["tasks"]]]
    shas=[r["asset_sha256"] for t,r in inputs]
    check(len(set(shas))==len(shas),"重复图或概念稿冒充独立素材")
    check(not out.exists(),"请指定新交付目录")
    proof=st.proof(j)
    report=read(proof/"report.json")
    check(report["status"]=="REVIEW_ONLY","缺检测结果或存在裁切")
    surface=read(BASE/"templates/surfaces.json")
    check(surface["source_sha256"]==m["source_sha256"],"底色轮廓不匹配")
    root=ET.parse(proof/"REVIEW.svg").getroot()
    base=ET.Element(tag("g"),{"id":"td-ground",INK+"groupmode":"layer",INK+"label":"底色 · 像素示意"})
    ET.SubElement(base,tag("path"),{"d":surface[m["model"]],"fill":b["surface"]["color"]})
    root.insert(list(root).index(root.find("./"+tag("g")+"[@id='template']"))+1,base)
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        tmp=Path(temp)
        bundle=tmp/"bundle"
        for sub in ("art","plates","process"):
            (bundle/sub).mkdir(parents=True,exist_ok=True)
        ids=["td-ground"]+[x["id"] for x in report["layers"]]
        for task in sel["tasks"]:
            shutil.copyfile(j/task["output"],bundle/"art"/(task["id"]+".png"))
        stats=render(root,tmp,bundle,ids,m["model"],variant["finish_on"],b["surface"]["finish"],b["product"]["craft"])
        save(bundle/"layout.json",dict(model=m["model"],theme=b["theme"],style=b["style"],surface=b["surface"],
            roles=b["product"],variant=variant,visible_bounds=stats,toolchain=env["stamp"]["toolchain"],
            inputs=[dict(id=t["id"],sha256=r["asset_sha256"],prompt=t["prompt_sha256"],model=r["model"],
                         version=r["version"],seed=r["seed"]) for t,r in inputs]))
        if modern(m):
            save(bundle/"review-summary.json",dict(direction=art.chosen(b)["title"],
                aesthetic=read(j/"selected-review.json"),technical=report["status"]))
        save(bundle/"manifest.json",dict(state="REVIEW_ONLY",production_ready=False,files=files(bundle)))
        bundle.rename(out)
    print("REVIEW_ONLY · 请实际审阅整件及分层，未经实物验证",out)

def verify(out):
    data=read(out/"manifest.json")
    check(data.get("state")=="REVIEW_ONLY" and data.get("production_ready") is False and files(out)==data["files"],"文件缺失、增加或已修改，重新复核")
    layout=read(out/"layout.json")
    layers=layout["variant"]["layers"]
    fit=layout.get("origin")=="fit"
    offset=0 if fit else 1
    check((art.valid_roles(layout["variant"]) or (fit and len(layers)==1 and layers[0]["role"] in ("graphic","pattern"))) and (out/"whole.png").is_file() and (out/"process/intent.json").is_file(),"整件或独立素材不完整")
    check(len(layout["inputs"])==offset+len(layers),"交接记录不全")
    master=ET.parse(out/"master.svg").getroot()
    check(master.find("./"+tag("g")+"[@id='td-ground']") is not None,"底色层缺失")
    for i,(layer,record) in enumerate(zip(layers,layout["inputs"][offset:]),1):
        name=layer["id"]
        check(record["id"]==name and digest(out/"art"/(name+".png"))==record["sha256"],"源素材不一致")
        check((out/"plates"/f"{i:02d}-td-art-{name}.png").is_file(),"未找到对位层")
    check((out/"plates/00-td-ground.png").is_file(),"未找到对位底色")
    print("FILES_MATCH · 仅核对交付文件完整性")

def audit(j,out,env,builder=None):
    """Rebuild from locked replies and compare decoded pixels, not timestamps."""
    verify(out)
    with tempfile.TemporaryDirectory() as tmp:
        rebuilt=Path(tmp)/"check"
        (builder or pack)(j,rebuilt,env)
        reference=files(rebuilt)
        actual=files(out)
        check(set(actual)==set(reference),"文件集合不同，拒绝交付")
        for name,sha in reference.items():
            if actual[name]==sha:
                continue
            check(name.endswith(".png") and not name.startswith("art/"),"源文件或版式发生变化 "+name)
            check(pic(rebuilt/name)==pic(out/name),"像素尺寸或通道发生变化 "+name)
            result=subprocess.run([find("magick"),"compare","-metric","AE",str(rebuilt/name),
                                   str(out/name),"null:"],capture_output=True,timeout=90)
            check(result.returncode==0 and float(result.stderr.decode().split()[0])==0,
                  "渲染像素不一致 "+name)
    print("AUDIT_MATCH · 已从登记原画通过 Inkscape 重新排版并核对。未发起生图，不代表通过审美或印刷审核。")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    for cmd in ("new","benchmark","explore","plan","ticket","record","review","feedback","select","pack","verify","audit"):
        a=sub.add_parser(cmd)
        a.add_argument("job",type=Path)
        if cmd=="new":
            a.add_argument("--model",required=True,choices=list(MODELS))
            a.add_argument("--theme",default="")
            a.add_argument("--ref",type=Path,action="append",default=[])
        elif cmd in ("ticket","record"):
            a.add_argument("id")
            if cmd=="record":
                a.add_argument("--actual",required=True)
                a.add_argument("--version")
                a.add_argument("--seed",type=int)
                a.add_argument("--revised",type=Path)
        elif cmd=="feedback":
            a.add_argument("variant",choices=list("ABC"))
            a.add_argument("decision",choices=("keep","revise","reject"))
            a.add_argument("--evidence",required=True)
        elif cmd=="review":
            a.add_argument("variant",choices=list("ABC"))
        elif cmd=="select":
            a.add_argument("variant",choices=list("ABC"))
            a.add_argument("--reason",required=True)
        elif cmd in ("pack","audit"):
            a.add_argument("output",type=Path)
    a=p.parse_args()
    j=a.job=a.job.resolve()
    if a.action=="verify":return verify(j)
    if a.action=="benchmark":
        a.template=None
        a.model="straight"
        a.theme="神奈川 · 金线夜潮"
        a.ref=[]
        start(a)
        # Replay the original contract without modifying the approved prompt.
        save(j/"input.json",dict(read(j/"input.json"),workflow="0.6.0"))
        case=BASE/"cases/kanagawa"
        shutil.copyfile(case/"straight.json",j/"brief.json")
        preview(j)
        _,_,d,_=plans(j)
        samples=read(d/"layers-preview.json")["layers"]
        item=next(t for t in samples if t["id"]=="crest" and t["variant"]=="A")
        check(item["prompt"]==(case/"approved.txt").read_text(encoding="utf-8").strip(),"获认可提示词与当前编译结果不符")
        print("PROMPT_MATCH · 神奈川主浪原文一致。已检查",len(samples),"个图层的专属词，未调用生图。")
        return
    if a.action=="new":return start(a)
    if a.action=="explore":
        m=read(j/"input.json")
        check(modern(m),"旧批次请保留原版，另起 v0.3 任务")
        path=j/"plans"/st.jobkey(j)/"directions.json"
        save(path,art.explore(read(j/"brief.json"),m["references"]))
        print("DIRECTIONS_ONLY",path)
        return
    if a.action=="plan":return preview(j)
    if a.action=="feedback":
        check(st.guarded(read(j/"input.json")),"此命令适用于 v0.6 新任务")
        task,rec=receipt(j,a.variant)
        folder=j/"plans"/st.jobkey(j)/"reviews"
        critique.note(folder,task,rec,a.decision,a.evidence)
        print("FEEDBACK_RECORDED",critique.feedback_path(folder,a.variant),"请重新 review，旧选择失效")
        return
    if a.action=="review":
        print(json.dumps(review(j,a.variant),ensure_ascii=False))
        return
    env=require()
    if a.action=="ticket": ticket(j,a.id)
    if a.action=="record": receipt(j,a.id,a)
    if a.action=="select":
        receipt(j,a.variant)
        result=review(j,a.variant,True) if modern(read(j/"input.json")) else None
        st.choose(j,a.variant,a.reason)
        if result:
            save(j/"selected-review.json",result)
    if a.action=="pack": pack(j,a.output.resolve(),env)
    if a.action=="audit": audit(j,a.output.resolve(),env)

if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,IndexError,OSError,TypeError,ET.ParseError,subprocess.SubprocessError,StopIteration,AttributeError) as e:
        sys.exit("BLOCKED · "+str(e))
