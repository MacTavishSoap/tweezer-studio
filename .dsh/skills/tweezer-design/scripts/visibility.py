"""Measure the visible ink of a flat, registered proof. Never edit the source."""
import argparse, json, subprocess, sys
from pathlib import Path
from registered import MODELS
from toolchain import find
from studio import check

def pixels(file,width,height):
    raw=subprocess.check_output([find("magick"),str(file),"-colorspace","sRGB","-depth","8","rgb:-"],timeout=60)
    check(len(raw)==width*height*3,"测量图像尺寸不符")
    return raw

def scan(model,raw,width,origin,blank,*,tone=False):
    """One screen pixel per registered unit. Ignore outer silhouette and isolated flecks."""
    poly=MODELS[model]["window"]
    ox,oy=origin
    x0,x1=min(x for x,y in poly),max(x for x,y in poly)
    active=[]
    differences=[]
    ink=area=strong=0
    for x in range(x0,x1):
        bounds=[a+(b-a)*(x+.5-u)/(v-u) for (u,a),(v,b) in zip(poly,poly[1:]+poly[:1])
                if min(u,v)<=x+.5<max(u,v)]
        count=0
        for y in range(round(min(bounds)),round(max(bounds))):
            k=((y-oy)*width+x-ox)*3
            check(0<=x-ox<width and y>=oy and k+2<len(raw),"原图未覆盖试排区，请核对左上角坐标")
            a,b,c=raw[k:k+3]
            r,g,f=blank if len(blank)==3 else blank[k:k+3]
            delta=max(abs(a-r),abs(b-g),abs(c-f))
            area+=1
            if delta>=24:
                if tone:
                    # Signed screen luma relative to the substrate at this position.
                    differences.append(round(.2126*(a-r)+.7152*(b-g)+.0722*(c-f)))
                ink+=1
                count+=1
                strong+=int(delta>=55)
        if count>=2:
            active.append(x)
    groups=[]
    for x in active:
        if not groups or x-groups[-1][1]>5:
            groups.append([x,x,1])
        else:
            groups[-1][1]=x
            groups[-1][2]+=1
    groups=[g for g in groups if g[2]>=4]
    reach=sum(g[2] for g in groups)
    longest=max((g[1]-g[0]+1 for g in groups),default=0)
    gap=max((b[0]-a[1]-1 for a,b in zip(groups,groups[1:])),default=0)
    span=x1-x0
    issues=[]
    if reach<.34*span:issues.append("TOO_SMALL")
    if gap>.18*span and gap>.65*longest:issues.append("DISCONNECTED")
    if ink<.025*area or strong<.004*area:issues.append("FAINT")
    result=dict(window_px=span,active_px=reach,active_pct=round(100*reach/span,1),
        ink_pct=round(100*ink/area,2),strong_pct=round(100*strong/area,2),
        groups=[[a,b] for a,b,_ in groups],longest_px=longest,gap_px=gap,issues=issues)
    if tone:
        differences.sort()
        result["luma_delta_srgb"]={f"p{q}":differences[round((len(differences)-1)*q/100)]
                                   for q in (10,50,90,99)} if differences else None
    return result

ADVICE={
    "TOO_SMALL":"主体太短。按可见宽高比核算等比尺寸。若高度已到上限，保留主体并沿主轴延续原有笔势，或补同向延伸层。禁止拉伸。",
    "DISCONNECTED":"两段关系断开。靠近辅图，让它顺主图收笔方向，或省去无关小图。不要用散点填空。",
    "FAINT":"图底接近或有效墨色太少。先同位置换底，比较主轮廓和亮部是否同时可见。"
}

def summary(m):
    return f"有效轴长 {m['active_pct']}%，最大内空 {m['gap_px']} px，显色面积 {m['ink_pct']}% "+(" ".join(m["issues"]) or "需实看")

def inspect_file(path,model,base,origin):
    dims=subprocess.check_output([find("magick"),"identify","-format","%w %h",str(path)],timeout=30)
    w,h=map(int,dims.split())
    check(w*h<=6000000 and len(base)==7 and base.startswith("#"),"仅支持原比例平面图与 #RRGGBB 纯底")
    return scan(model,pixels(path,w,h),w,origin,bytes.fromhex(base[1:]))

def enforce(metric,choice):
    issues=metric["issues"]
    if not issues:return
    why=choice.get("exception") or {}
    # Reserve intentional negative space only after a human has seen this exact board.
    if (metric["active_px"]>0 and metric["strong_pct"]>0 and why.get("board")==choice["comparison"]
        and why.get("base")==choice["base"] and why.get("model")==choice["model"]
        and why.get("approval","").strip() and why.get("reason","").strip()):
        return
    raise ValueError("RECOMPOSE · "+summary(metric)+" "+" ".join(ADVICE[k] for k in issues))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("proof",type=Path)
    p.add_argument("--model",choices=list(MODELS),required=True)
    p.add_argument("--base",required=True)
    p.add_argument("--origin",type=int,nargs=2,required=True)
    args=p.parse_args()
    try:
        result=inspect_file(args.proof,args.model,args.base,args.origin)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        print(summary(result))
        for code in result["issues"]:print(ADVICE[code])
    except (OSError,ValueError,subprocess.SubprocessError) as e:
        sys.exit("BLOCKED · "+str(e))
