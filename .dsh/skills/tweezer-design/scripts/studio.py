#!/usr/bin/env python3
"""Tweezer design: prepare model jobs and assemble Inkscape review documents. Python 3.10+."""
import os, argparse, base64, hashlib, json, math, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
from toolchain import find
import art
import critique
import unity
from registered import sheet, MODELS, INDEX, fit_pixel_art, box_in_window
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parents[1] / "assets"
SVG = "http://www.w3.org/2000/svg"
INK = "http://www.inkscape.org/namespaces/inkscape"
SOD = "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
XL = "http://www.w3.org/1999/xlink"
for prefix, uri in (("", SVG), ("inkscape", INK), ("sodipodi", SOD), ("xlink", XL)):
    ET.register_namespace(prefix, uri)
def tag(t):
    return "{"+SVG+"}"+t
def check(ok, why):
    if not ok:
        raise ValueError(why)
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))
def save(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
def required(o, fields):
    for k in fields.split():
        check(isinstance(o.get(k), str) and o[k].strip(), f"缺字段或内容为空 {k}")
def pic(p):
    check(p.is_file(), f"缺图 {p}")
    with p.open("rb") as f:
        h=f.read(32)
    if h.startswith(b"\x89PNG\r\n\x1a\n") and len(h)>=29 and h[12:16]==b"IHDR":
        w,hgt=struct.unpack(">II",h[16:24])
        check(0 < w*hgt <= 100000000, "图片尺寸超出可处理范围")
        return (w,hgt,h[25])
    check(h.startswith((b"\xff\xd8", b"RIFF")) and
          (h.startswith(b"\xff\xd8") or h[8:12]==b"WEBP"), f"仅接收 PNG、JPEG、WebP 图片 {p}")
    return None

def template(p,pixels=False):
    # Only accept a prepared local Inkscape SVG. Keep the original byte-for-byte.
    src=p.read_bytes().decode("utf-8-sig")
    check(not re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet|@import|javascript:",src,re.I), "请转成静态 SVG")
    root=ET.fromstring(src)
    check(root.tag==tag("svg"), "请用带 SVG 命名空间的原生文档")
    ids=set()
    for node in root.iter():
        check(node.tag.split("}")[-1] not in ("script","foreignObject","style","animate","set","animateTransform"),"请用无脚本、无外部 CSS 的静态 SVG")
        for key,val in node.attrib.items():
            attr=key.split("}")[-1]
            check(not attr.lower().startswith("on"),"请移除事件属性")
            if attr=="href":
                check(val.startswith(("#","data:image/png;base64,","data:image/jpeg;base64,")), "请在软件中嵌入外链图片")
            for u in re.findall(r"url\(([^)]*)\)", val, re.I):
                check(u.strip(" '\"").startswith("#"), "请去掉外链")
            if attr=="id":
                check(val not in ids and not val.startswith("td-art-"), "ID 重复或使用了预留的 td-art- 前缀")
                ids.add(val)
    wh=[]
    for z in ("width","height"):
        a=re.fullmatch(r"(\d+(?:\.\d+)?)"+("px" if pixels else "mm"), root.get(z,""))
        check(a and 0<float(a[1])<=(1200 if pixels else 1000), "页面宽高须为有效的毫米值，例如 12mm")
        wh.append(float(a[1]))
    vb=[float(v) for v in root.get("viewBox","").replace(","," ").split()]
    check(len(vb)==4 and vb[:2]==[0,0] and all(math.isclose(a,b,abs_tol=1e-5) for a,b in zip(vb[2:],wh)),
          "在 Inkscape 设页面原点 0,0、比例 1 用户单位 = 1 mm，并保留物理尺寸")
    clip=root.find(f"./{tag('defs')}/{tag('clipPath')}[@id='td-safe']")
    check(clip is not None and len(clip)>0 and clip.get("clipPathUnits","userSpaceOnUse")=="userSpaceOnUse","缺少根 defs 下的 td-safe 安全剪裁路径")
    check(any(n.tag==tag("path") and n.get("d","").strip() for n in clip),"td-safe 须有明确的安全区 path")
    return root,wh

STYLE="form color composition texture grammar"
PRODUCT="pattern accent base graphic craft"
def empty(theme):
    return dict(theme=theme, evidence=[], style=dict.fromkeys(STYLE.split(),""),
        transfer="", avoid="", geometry="", product=dict.fromkeys(PRODUCT.split(),""),
        variants=[dict(id=i,focus="",flow="",rest="",risk="",layers=[
            dict(id="main",role="graphic",box=[],draw="")]) for i in "ABC"])

def start(o, demo=False):
    j=o.job
    check(not j.exists(), "请选择新的项目目录，已有记录不会被覆盖")
    src=BASE/"demo/strip.svg" if demo else o.template
    model=None if demo else o.model
    check(not (src and model), "只选择一种底图来源")
    refs=[BASE/"study.jpg"] if demo else o.ref
    theme="演示" if demo else o.theme
    check(theme.strip() or refs, "请给出主题或图片")
    if model:
        root,wh=sheet([model]),INDEX["size_px"]
    elif src:
        root, wh=template(src)
        check(demo or (root.get("data-demo")!="true" and digest(src)!=digest(BASE/"demo/strip.svg")), "演示条仅限 demo 使用")
    else:
        wh=[1,1]
    for r in refs:
        pic(r)
    j.mkdir(parents=True)
    (j/"concepts").mkdir()
    (j/"art").mkdir()
    manifest=dict(mode="demo" if demo else ("template" if src else "relative"),page=wh,
        units="mm" if src else "relative",references=[],hashes={})
    def keep(p,name):
        shutil.copyfile(p,j/name)
        manifest["hashes"][name]=digest(j/name)
    if model:
        write_svg(j/"base.svg",root)
        manifest.update(mode="registered",model=model,units="px",source_sha256=INDEX["sha256"],window=MODELS[model]["window"])
        manifest["hashes"]["base.svg"]=digest(j/"base.svg")
    elif src:
        keep(src,"base.svg")
    for i,r in enumerate(refs):
        ext=r.suffix.lower()
        check(ext in (".png",".jpg",".jpeg",".webp"),"参考图扩展名无效")
        name=f"ref-{i+1:02d}{ext}"
        keep(r,name)
        manifest["references"].append(name)
    save(j/"input.json", manifest)
    save(j/"brief.json",read(BASE/"demo/brief.json") if demo else empty(theme))
    print(j, manifest["mode"], wh, manifest["units"])
    if hasattr(o,"action") and o.action=="new":
        print("在 brief.json 填本题证据与画法并运行 explore，选方向再填 unity、structure、binding，最后运行 plan。")
    else:
        print("填写 brief.json 后运行 plan。图片中的具体对象不可直接当作素材。")

def modern(m):
    return m.get("workflow") in ("0.3.0","0.4.0","0.5.0",*critique.GUARDED)

def whole(m):
    return m.get("workflow") in ("0.5.0",*critique.GUARDED)

def guarded(m):
    return m.get("workflow") in critique.GUARDED

def checked(j):
    m,b=read(j/"input.json"),read(j/"brief.json")
    for f,sha in m["hashes"].items():
        check(digest(j/f)==sha, f"锁定输入已变化 {f}。请为新底图另建版本")
    if m["mode"] in ("template","demo","registered"):
        if m["mode"]=="registered":
            check(m["source_sha256"]==INDEX["sha256"] and m["window"]==MODELS[m["model"]]["window"],"模板定义有变更，请另开项目")
        root,page=template(j/"base.svg",m["mode"]=="registered")
        check(page==m["page"],"尺寸变化")
    else:
        check(m["mode"]=="relative" and m["page"]==[1,1],"模式错误")
    required(b,"theme transfer avoid geometry")
    check(isinstance(b["evidence"],list) and all(isinstance(x,str) and x.strip() for x in b["evidence"]), "evidence 请用文本列表")
    check(b["evidence"] or not m["references"],"有参考图时须记录可见证据，无法看图时请先接入视觉工具")
    required(b["style"],STYLE)
    required(b["product"],PRODUCT)
    check([v["id"] for v in b["variants"]]==list("ABC"),"应有 A/B/C 三案并按顺序填写")
    for field in ("focus","flow"):
        check(len({v[field].strip() for v in b["variants"]})==3, "三个方案须有不同的焦点和流向")
    W,H=m["page"]
    for v in b["variants"]:
        required(v,"focus flow rest risk")
        check(v["layers"],"未规划图层")
        ids=set()
        for layer in v["layers"]:
            required(layer,"id role draw")
            ident=layer["id"]
            check(re.fullmatch("[a-z][a-z0-9-]{0,39}",ident) and ident not in ids,"图层 ID 应唯一且使用小写英文、数字和连字符")
            ids.add(ident)
            check(layer["role"] in ("graphic","secondary","pattern","accent","base"),"工艺版和预览特效不得混入画稿")
            z=layer["box"]
            check(len(z)==4 and all(type(n) in (int,float) and math.isfinite(n) for n in z), "box 应为 [x, y, w, h]")
            x,y,w,h=z
            check(0<=x<x+w<=W+1e-7 and 0<=y<y+h<=H+1e-7, f"画框越界 {v['id']}/{ident}")
            if m["mode"]=="registered":
                check(box_in_window(z,m["window"]),f"画框未进入本款试排区 {v['id']}/{ident}。查 models.json 的 window")
                check(layer.get("turn",0) in (0,90,180,270),"turn 只能为 0 / 90 / 180 / 270")
    if modern(m):
        check("art" in b,"新版需填艺术卡，旧简报不可直接覆盖新任务")
        if guarded(m):critique.validate(b)
        if m.get("workflow") in unity.UNIFIED:unity.validate(b, m["workflow"]==unity.VERSION)
        art.validate(b,m["references"],whole(m),guarded(m))
    return m,b

def direction(b):
    s=b["style"]
    extra=[]
    if "surface" in b:
        a=b["surface"]
        extra=[f"整件底色 {a['color']}，{a['balance']}。",a["silhouette"],a["detail"],a["omit"],"以下只指导构图，勿画光影或工艺版。"+b["product"]["craft"]]
    return "\n".join([f"原创主题｜{b['theme']}",b["transfer"],s["form"],s["color"],s["texture"],s["grammar"],*extra,"避开｜"+b["avoid"]])
def jobkey(j):
    return hashlib.sha256((digest(j/"input.json")+digest(j/"brief.json")).encode()).hexdigest()[:16]
def plan(j,*,write=True):
    m,b=checked(j)
    key=jobkey(j)
    tasks=[]
    for v in b["variants"]:
        if modern(m):
            tasks.append(dict(variant=v["id"],output=f"concepts/{key}-{v['id']}.png",
                 reference_candidates=m["references"] if b["profile"]["send_refs"] else [],
                 prompt=art.concept(b,v,m["model"] if whole(m) else None,
                                    critique.direction(b) if guarded(m) else None)))
            continue
        t=b["product"]
        parts=[direction(b),"绘制一张独立的平面装饰概念稿，画面只含装饰，不画镊子、排版框、标尺或文字。",
            b["style"]["composition"],v["focus"],v["flow"],v["rest"],
            "母题与底色｜"+t["graphic"]+"。"+t["base"],"纹样与点缀｜"+t["pattern"]+"。"+t["accent"],
            "利用负形为工艺留位置，不画虚假的反光和阴影。"]
        if m["mode"]=="registered":
            parts.insert(1,"只画一条横向的窄幅装饰，尖端方向为左、宽尾方向为右。高度受限，连接和停顿沿长边展开。")
        else:
            parts.insert(1,b["geometry"])
        for l in v["layers"]:
            x,y,w,h=l["box"]
            W,H=m["page"]
            if m["mode"]=="registered":
                xs,ys=zip(*m["window"])
                x-=min(xs)
                y-=min(ys)
                W,H=max(xs)-min(xs),max(ys)-min(ys)
            parts.append(f"{l['draw']} 构图参考：从左 {x/W:.0%}、上 {y/H:.0%} 附近起，占画面约 {w/W:.0%} 宽、{h/H:.0%} 高。")
        if "surface" in b:
            parts.append("先检查整条的第一视觉落点与留白。底色铺通画带，主体和辅助单元可分别重绘。")
        tasks.append(dict(variant=v["id"],output=f"concepts/{key}-{v['id']}.png",
            reference_candidates=m["references"],prompt="\n".join(parts)))
    if not write:
        return tasks
    save(j/"plans"/key/"concepts.json",dict(key=key,mode=m["mode"],target=b.get("profile",{}).get("renderer","Image 2.6"),tasks=tasks))
    save(j/"plans"/key/"brief.json",b)
    print(j/"plans"/key/"concepts.json")
    return tasks

def choose(j,i,reason,demo=False,*,write=True):
    m,b=checked(j)
    check(bool(reason.strip()),"请记录选择理由")
    key=jobkey(j)
    d=j/"plans"/key
    task=next(x for x in read(d/"concepts.json")["tasks"] if x["variant"]==i)
    concept=j/task["output"]
    if not demo:
        check(pic(concept) is not None, "概念稿请用真实 PNG")
        check(digest(concept) not in m["hashes"].values(),"不可复用参考图作为概念稿")
    v=next(x for x in b["variants"] if x["id"]==i)
    items=[]
    sha=digest(concept) if not demo else "offline"
    rev=key+"-"+i+"-"+sha[:8]
    for l in v["layers"]:
        if modern(m):
            items.append(dict(id=l["id"],output=f"art/{rev}-{l['id']}.png",
                               prompt=art.asset(v,l,whole(m),b["translation"]["mode"] if guarded(m) else None,
                                                unity.shared(b) if "unity" in b else None),reference=None))
            continue
        w,h=l["box"][2:]
        if m["mode"]=="registered" and l.get("turn",0) in (90,270):
            w,h=h,w
        shape=(f"外接框宽高比约 {w:g}:{h:g}，造型顺应长边。" if m["mode"]!="relative" else "顺应拟定的纵向窄幅形态，比例待实测。")
        prompt="\n".join([direction(b),v["focus"],v["flow"],v["rest"],
            f"只重绘一个可独立置入的连贯单元。{l['draw']}",shape,
            "轮廓完整，四周少量透明余量。透明背景，不画整件商品、底纸、文字、水印、白边、投影、金属反光或工艺高光。"])
        if l.get("turn",0):
            prompt+=f"\n以上方位指套版后效果。绘画时将它逆时针预转 {l['turn']} 度，之后软件会顺时针转回。"
        if "surface" in b:
            prompt+="\n底色仅作配色参照，交付层严格透明。"+l["join"]+"。只画本层，禁止带出相邻图层。"
        items.append(dict(id=l["id"],output=f"art/{rev}-{l['id']}.png",prompt=prompt,reference=None if demo else task["output"]))
    data=dict(key=key,variant=i,reason=reason,concept_hash=sha,rev=rev,target=b.get("profile",{}).get("renderer","Image 2.6"),tasks=items)
    if not write:
        return data
    save(d/(rev+"-layers.json"),data)
    save(j/"selection.json",data)
    print(d/(rev+"-layers.json"))
    return data

def run(args):
    proc=subprocess.run([str(x) for x in args],capture_output=True,timeout=90)
    check(proc.returncode==0,proc.stderr.decode(errors="replace")[-1000:] or f"执行失败 {args[0]}")
    return proc.stdout.decode(errors="replace").strip()
def write_svg(p,root):
    ET.ElementTree(root).write(p,encoding="utf-8",xml_declaration=True)
def inkbin():
    return find("inkscape")
def compare_clip(exe,root,layer_id,td,dpi=300):
    # Compare two Inkscape exports of a single layer. Never raster-edit the user's artwork.
    try:
        find("magick")
    except ValueError:
        return None
    sv=td/"probe.svg"
    layer=root.find(f"./{tag('g')}[@id='{layer_id}']")
    clip=layer.attrib.pop("clip-path")
    def export(name):
        write_svg(sv,root)
        run([exe,sv,"--export-id="+layer_id,"--export-id-only","--export-area-page",f"--export-dpi={dpi}","--export-filename="+str(td/name)])
    export("raw.png")
    layer.set("clip-path",clip)
    export("masked.png")
    p=subprocess.run([find("magick"),"compare","-metric","AE",str(td/"raw.png"),str(td/"masked.png"),"null:"],capture_output=True,timeout=60)
    check(p.returncode in (0,1),"ImageMagick 比较失败")
    raw=int(float(p.stderr.decode().strip().split()[0]))
    if not raw:
        return {"exact_changes":0,"alpha_over_1pct":0}
    q=subprocess.run([find("magick"),"compare","-channel","A","-metric","AE","-fuzz","1%",str(td/"raw.png"),str(td/"masked.png"),"null:"],capture_output=True,timeout=60)
    check(q.returncode in (0,1),"无法评估透明度差异")
    return {"exact_changes":raw,"alpha_over_1pct":int(float(q.stderr.decode().strip().split()[0]))}

def proof(j):
    m,b=checked(j)
    check(m["mode"]!="relative","缺真实模板，目前只可做概念方案")
    s=read(j/"selection.json")
    check(s["key"]==jobkey(j),"已修改 brief，请重新 plan 和 choose")
    exe=inkbin()
    v=next(x for x in b["variants"] if x["id"]==s["variant"])
    pixels=m["mode"]=="registered"
    root,wh=template(j/"base.svg",pixels)
    check(len(s["tasks"])==len(v["layers"]),"图层数量不符")
    for g in root.findall("./"+tag("g")):
        g.set("{"+SOD+"}insensitive","true")
    placed=[]
    avoid=set(m["hashes"].values())
    if m["mode"]!="demo":
        cp=j/f"concepts/{s['key']}-{s['variant']}.png"
        check(digest(cp)==s["concept_hash"],"概念稿已变化，需重新 choose")
        avoid.add(digest(cp))
        avoid.update(digest(p) for p in BASE.glob("*") if p.suffix in (".png",".jpg"))
    art_hashes=[]
    for l,t in zip(v["layers"],s["tasks"]):
        check(t["id"]==l["id"] and t["output"]==f"art/{s['rev']}-{l['id']}.png","图层与任务不匹配")
        p=j/t["output"]
        size=pic(p)
        check(size and size[2] in (4,6),"请提供带原生透明通道的 PNG")
        sha=digest(p)
        check(sha not in avoid, "不能将参考图、概念稿或内置样图直接作为正式素材")
        alpha=None
        if pixels or shutil.which("magick") or os.environ.get("MAGICK_BIN"):
            alpha=run([find("magick"),"identify","-format","%[opaque]",str(p)]).lower()
            check(alpha=="false","画面没有透明像素，请真正导出透明背景")
            check(float(run([find("magick"),p,"-alpha","extract","-format","%[fx:maxima]","info:"]))>0,"空白透明图层")
        art_hashes.append(sha)
        x,y,w,h=l["box"]
        ident="td-art-"+l["id"]
        g=ET.SubElement(root,tag("g"),{"id":ident,"{"+INK+"}groupmode":"layer","{"+INK+"}label":l["role"]+" · "+l["id"],"clip-path":"url(#td-safe)"})
        image=ET.SubElement(g,tag("image"),{"id":ident+"-image","x":str(x),"y":str(y),"width":str(w),"height":str(h),
            "preserveAspectRatio":"xMidYMid meet","{"+XL+"}href":"data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode("ascii")})
        placed.append(dict(id=ident,sha256=sha,source=t["output"],box_mm=l["box"],effective_ppi=round(max(size[0]/w,size[1]/h)*25.4,1),alpha_checked=alpha=="false"))
        if pixels:
            attrs=fit_pixel_art(p,l["box"],l.get("turn",0))
            image.attrib.update(attrs)
            placed[-1]["box_px"]=placed[-1].pop("box_mm")
            del placed[-1]["effective_ppi"]
        elif l.get("turn",0):
            raise ValueError("turn 只用于已登记的像素模板。毫米模板请在 Inkscape 内旋转并复核边界")
    label=s["rev"]+"-"+hashlib.sha256("".join(art_hashes).encode()).hexdigest()[:8]
    dest=j/"proofs"/label
    k=2
    while dest.exists():
        dest=j/"proofs"/(label+f"-{k}")
        k+=1
    dest.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        td=Path(tmp)
        for l in placed:
            l["mask_diff"]=compare_clip(exe,root,l["id"],td,96 if pixels else 300)
        prefix="DEMO" if m["mode"]=="demo" else "REVIEW"
        source=td/(prefix+".svg")
        write_svg(source,root)
        exts=[".svg",".png"] if pixels else [".svg",".png",".pdf"]
        for ext in exts[1:]:
            run([exe,source,"--export-area-page","--export-dpi=96" if pixels else "--export-dpi=300","--export-filename="+str(source.with_suffix(ext))])
        info=run([exe,source,"--query-all"])
        check(all(l["id"]+"," in info for l in placed),"Inkscape 复开后图层丢失")
        for ext in exts:
            f=source.with_suffix(ext)
            check(f.stat().st_size>0,f"导出失败 {f}")
        status="CLIPPED" if any(l["mask_diff"] and l["mask_diff"]["alpha_over_1pct"] for l in placed) else ("CHECK_MANUALLY" if any(l["mask_diff"] is None for l in placed) else "REVIEW_ONLY")
        dest.mkdir()
        for ext in exts:
            f=source.with_suffix(ext)
            shutil.copyfile(f,dest/f.name)
        save(dest/"report.json",dict(mode=m["mode"],status=status,production_ready=False,inkscape=run([exe,"--version"]),
            page=wh,units=m["units"],model=m.get("model"),raster_dpi=96 if pixels else 300,base_sha256=m["hashes"]["base.svg"],selection=s,layers=placed,source_sha256=m.get("source_sha256"),svg_sha256=digest(source),manual=["复核实际尺寸、禁区与空白","检查工艺参数、线宽、颜色和权利","PNG 置入层不等于可编辑矢量路径"]))
    print(status,dest)
    if status=="CLIPPED":
        raise ValueError("发生裁切，检查 report.json，回到构图或重绘")
    return dest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    for action in ("new","demo","plan","choose","proof"):
        a=sub.add_parser(action)
        a.add_argument("job",type=Path)
        if action=="new":
            a.add_argument("--theme",default="")
            a.add_argument("--template",type=Path)
            a.add_argument("--model",choices=list(MODELS))
            a.add_argument("--ref",action="append",type=Path,default=[])
        if action=="choose":
            a.add_argument("variant",choices=list("ABC"))
            a.add_argument("--reason",required=True)
    o=p.parse_args()
    j=o.job=o.job.resolve()
    if o.action=="demo":
        start(o,True)
        plan(j)
        s=choose(j,"A","离线排版演示，使用随包独立花枝测试层，未调用生图服务。",True)
        shutil.copyfile(BASE/"ink.png",j/s["tasks"][0]["output"])
        proof(j)
    elif o.action=="new": start(o)
    elif o.action=="plan": plan(j)
    elif o.action=="choose": choose(j,o.variant,o.reason)
    else: proof(j)
if __name__=="__main__":
    try:
        main()
    except (ValueError,KeyError,subprocess.CalledProcessError,IndexError,OSError,TypeError,ET.ParseError,subprocess.TimeoutExpired,StopIteration,AttributeError) as e:
        sys.exit("检查未通过 · "+str(e))
