"""Compile visual briefs offline. No painting, provider calls or automated taste claims."""
import hashlib, re, json

SECTIONS = ("opening","art_direction","drawing_language","composition","quality","avoid","output")
WEIGHTS = {"expression":25,"finish":20,"identity":15,"color":15,"appeal":15,"space":10}
TECHNICAL = re.compile(r"供应商|白墨|公差|待打样|待确认|试排窗|登记柄面|定位线|像素|工艺版|重试|"
                   r"finish\s*=|\d+\s*(?:px\b|mm\b|dpi\b)|\b(?:supplier|tolerance|white ink|bleed|registration marks)\b",re.I)

def insist(ok,msg):
    if not ok:
        raise ValueError(msg)

def words(obj,fields):
    for key in fields:
        insist(isinstance(obj.get(key),str) and obj[key].strip(),f"艺术卡缺少 {key}")

def empty():
    return dict(sources=[dict(kind="",source="",observed="",transfer="",discard="")],
        identity=[],freedom=[],routes=[dict(id=k,title="",medium="",mark="",rhythm="",palette="")
        for k in ("D1","D2","D3")],selected="",reason="")

def layer_fields():
    return dict(direction_id="",exclusive=[],illustration=dict.fromkeys(SECTIONS,""))

def research(b,refs):
    a=b["art"]
    insist(a["sources"],"填写本次主题的证据，未调研时标注 hypothesis")
    for item in a["sources"]:
        words(item,("kind","source","observed","transfer","discard"))
        kind=item["kind"]
        insist(kind in ("web","local","user","hypothesis"),"未知参考类型")
        if kind=="web":
            insist(item["source"].startswith("https://"),"网页证据须保留来源 URL")
        if kind=="local":
            insist(item["source"] in refs,"本地证据须对应已登记参考")
    for field in ("identity","freedom"):
        items=a[field]
        insist(isinstance(items,list) and items and all(isinstance(t,str) and t.strip() for t in items),
               f"填写不可丢的关系 identity 与允许改变的对象 freedom，缺 {field}")
    routes=a["routes"]
    insist([r["id"] for r in routes]==["D1","D2","D3"],"先探索 D1/D2/D3 三种艺术方向")
    for r in routes:
        words(r,("title","medium","mark","rhythm","palette"))
    for i,r in enumerate(routes):
        for other in routes[:i]:
            diff=sum(re.sub(r"\s","",r[k]).casefold()!=re.sub(r"\s","",other[k]).casefold()
                     for k in ("medium","mark","rhythm"))
            insist(diff>=2,"艺术方向过近。媒介、笔触和节奏至少改变两项，换色不算")
    return a

def explore(b,refs):
    a=research(b,refs)
    return {"theme":b["theme"],"stage":"DIRECTIONS_ONLY","generation_calls":0,
            "source_status":"hypothesis_only" if all(s["kind"]=="hypothesis" for s in a["sources"]) else "recorded",
            **{k:a[k] for k in ("sources","identity","freedom","routes")}}

def chosen(b):
    a=b["art"]
    words(a,("selected","reason"))
    route=next((r for r in a["routes"] if r["id"]==a["selected"]),None)
    insist(route,"先选定一个艺术方向")
    return route

def normalize(s):
    return " ".join(s.split()).casefold()

def clean(text):
    match=TECHNICAL.search(text)
    insist(not match,"技术字段混入绘画描述 "+(match.group() if match else ""))
    return text

def asset(v,l):
    # An asset is a standalone art order. Never inherit the entire scene or siblings.
    spec=l["illustration"]
    words(spec,SECTIONS)
    lines=[spec["opening"].strip()]
    for key in SECTIONS[1:]:
        lines.extend((key.replace("_"," ").upper(),spec[key].strip()))
    prompt=clean("\n\n".join(lines))
    insist(re.search("transparent background|transparent backdrop|透明背景|透明底",spec["output"],re.I),
           l["id"]+" 必须明确要求透明输出")
    for peer in v["layers"]:
        terms=peer["exclusive"]
        insist(isinstance(terms,list) and terms and all(isinstance(t,str) and t.strip() for t in terms),
               peer["id"]+" 请给本层专属词及同义词")
        found=[word for word in terms if normalize(word) in normalize(prompt)]
        if peer is l:
            insist(found,l["id"]+" 的主体词没有出现在绘制指令中")
        elif found:
            raise ValueError(l["id"]+" 提及其他图层的专属词 "+str(found)+"，连否定句也应移除")
    if l.get("locked_sha256"):
        insist(hashlib.sha256(prompt.encode()).hexdigest()==l["locked_sha256"],
               l["id"]+" 已认可提示词发生变化，另开批次再改")
    return prompt

def concept(b,v):
    r=chosen(b)
    # No layer exclusions, factory tolerances or revision notes belong in the whole image.
    parts=[b["theme"],"ART DIRECTION",r["medium"],*b["art"]["identity"],
           "DRAWING LANGUAGE",r["mark"],r["palette"],r["rhythm"],
           "COMPOSITION",v["focus"],v["flow"],v["rest"],*(l["draw"] for l in v["layers"]),
           "QUALITY",b["style"]["texture"],"AVOID",b["avoid"],
           "OUTPUT","One horizontal surface illustration on "+b["surface"]["color"]+
           ". No product, lettering, layout guides, frame or cast shadows."]
    return clean("\n".join(parts))

def valid_roles(v):
    layers=v["layers"]
    roles={x["role"] for x in layers}
    why=v.get("single_art_reason")
    return ("base" not in roles and bool(roles & {"graphic","pattern"}) and
            (len(layers)>1 or (isinstance(why,str) and len(why.strip())>=6)))

def validate(b,refs):
    research(b,refs)
    route=chosen(b)
    samples=[]
    for v in b["variants"]:
        layers=v["layers"]
        insist(valid_roles(v),"需主图或主纹样，省去辅助素材须写 single_art_reason")
        concept(b,v)
        for layer in layers:
            insist(layer["direction_id"]==route["id"],"素材仍指向其他艺术方向，检查画法后再编译")
            prompt=asset(v,layer)
            samples.append({"variant":v["id"],"id":layer["id"],"prompt":prompt,
                            "sha256":hashlib.sha256(prompt.encode()).hexdigest()})
    return samples

def form(task,rec):
    return {"variant":task["id"],"prompt_sha256":task["prompt_sha256"],"asset_sha256":rec["asset_sha256"],
        "viewer":"","looked_at_image":False,"scores":dict.fromkeys(WEIGHTS,None),
        "evidence":{"first_read":"","close_up":"","specificity":"","weakness":""},
        "decision":"","next_change":"","engineering_notes":""}

def grade(form_data,task,rec):
    for k in ("variant","prompt_sha256","asset_sha256"):
        insist(form_data[k]==form(task,rec)[k],"审图记录不属于当前图像或请求")
    insist(form_data["looked_at_image"] is True,"未实看图片，不能评审")
    words(form_data,("viewer","next_change"))
    words(form_data["evidence"],("first_read","close_up","specificity","weakness"))
    decision=form_data["decision"]
    insist(decision in ("accept","revise","reject"),"可选 accept / revise / reject")
    scores=form_data["scores"]
    insist(set(scores)==set(WEIGHTS) and all(type(s) is int and 0<=s<=5 for s in scores.values()),
           "审美六项独立打分 0–5，技术项另记")
    total=sum(scores[k]*w for k,w in WEIGHTS.items())/5
    return dict(variant=task["id"],decision=decision,weighted=total,production_ready=False,
        review_sha256=hashlib.sha256(json.dumps(form_data,sort_keys=True).encode()).hexdigest())
