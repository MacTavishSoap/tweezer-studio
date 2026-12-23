"""Read-only template registry. Inkscape performs the rendering, ImageMagick decodes WebP."""
from pathlib import Path
import base64, hashlib, json, shutil, subprocess, re
from xml.etree import ElementTree as ET

A=Path(__file__).resolve().parents[1]/"assets"
R=A/"templates"
INDEX=json.loads((R/"models.json").read_text(encoding="utf-8"))
MODELS={m["id"]:m for m in INDEX["models"]}
SVG="{http://www.w3.org/2000/svg}"
LINK="{http://www.w3.org/1999/xlink}href"
INK="{http://www.inkscape.org/namespaces/inkscape}"
LOCK="{http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd}insensitive"

def sheet(selected):
    src=R/INDEX["source"]
    if hashlib.sha256(src.read_bytes()).hexdigest()!=INDEX["sha256"]:
        raise ValueError("模板源图有更改，先更新实测记录")
    png=(R/"backing.png").read_bytes()
    if hashlib.sha256(png).hexdigest()!=INDEX["backing_sha256"]:
        raise ValueError("底图置入副本与登记版本不符")
    w,h=INDEX["size_px"]
    if (int.from_bytes(png[16:20],"big"),int.from_bytes(png[20:24],"big"))!=(w,h):
        raise ValueError("底图像素不符")
    root=ET.Element(SVG+"svg",{"width":f"{w}px","height":f"{h}px","viewBox":f"0 0 {w} {h}","data-units":"px","data-preview":"true"})
    ET.SubElement(root,SVG+"title").text="仅供试排 · 像素坐标 · 无生产尺寸"
    defs=ET.SubElement(root,SVG+"defs")
    for model in selected:
        zone=MODELS[model]["window"]
        clip=ET.SubElement(defs,SVG+"clipPath",{"id":"td-safe" if len(selected)==1 else "zone-"+model,"clipPathUnits":"userSpaceOnUse"})
        ET.SubElement(clip,SVG+"path",{"d":"M"+" L".join(f"{x},{y}" for x,y in zone)+" Z"})
    g=ET.SubElement(root,SVG+"g",{"id":"template",INK+"groupmode":"layer",INK+"label":"底图 · 锁定 · 原像素尺寸",LOCK:"true"})
    ET.SubElement(g,SVG+"image",{"width":str(w),"height":str(h),"x":"0","y":"0",LINK:"data:image/png;base64,"+base64.b64encode(png).decode()})
    return root

def fit_pixel_art(p,box,turn=0):
    # Fit the visible ink to the allotted rectangle without resampling its source.
    if not shutil.which("magick"):
        raise ValueError("像素套版需 ImageMagick 7 的 magick 命令")
    fields=subprocess.check_output(["magick",str(p),"-alpha","extract","-threshold","8%","-format","%w %h %@","info:"],timeout=30).decode()
    nums=re.fullmatch(r"(\d+) (\d+) (\d+)x(\d+)\+(\d+)\+(\d+)",fields)
    if not nums:
        raise ValueError("无法量取透明素材的可见范围")
    pw,ph,w,h,l,t=map(int,nums.groups())
    if not w*h or turn not in (0,90,180,270):
        raise ValueError("请检查透明图和旋转角度")
    x,y,bw,bh=box
    scale=min(bw/(h if turn%180 else w),bh/(w if turn%180 else h))
    return {"x":"0","y":"0","width":str(pw),"height":str(ph),
        "transform":f"translate({x+bw/2} {y+bh/2}) rotate({turn}) scale({scale}) translate({-l-w/2} {-t-h/2})"}

def box_in_window(box,points):
    x,y,w,h=box
    # Registered windows are x-monotone. Check both edges and every interior breakpoint.
    for u in [x,x+w]+[p[0] for p in points if x<p[0]<x+w]:
        ys=[]
        for (x0,y0),(x1,y1) in zip(points,points[1:]+points[:1]):
            if min(x0,x1)<=u<=max(x0,x1):
                if x1!=x0:
                    ys.append(y0+(y1-y0)*(u-x0)/(x1-x0))
                else:
                    ys.extend([y0,y1])
        if not ys or not (min(ys)<=y and y+h<=max(ys)):
            return False
    return True
